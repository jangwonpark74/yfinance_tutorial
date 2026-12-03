r"""Build a volume baseline without looking ahead

Was today’s volume unusual compared with the preceding five comparable observations?

Retrieve one month of SPY daily volume and sort observations chronologically.
Shift by one bar before taking the five-observation median. The day under evaluation must not affect its own baseline.
Divide current observed volume by the positive prior median. A value above one means more volume than the recent baseline.

Multiply the last regular day’s volume by ten. Its ratio should change but its prior median should not. Run the optional --case to see how a split can make equal activity look like a volume surge.

A partial session and an early close mechanically reduce volume. The final volume is not available at the start of the session.

Theory
------
Was today busy compared with a normal session for this stock? If 300 shares traded today and the
middle volume among the preceding five sessions was 100, relative volume is three times normal on
that measure. The reference excludes today so a busy session can't raise its own hurdle. A median is
less affected than an average by one huge day, but several busy days can lift it. A lower multiple
need not mean fewer shares traded today.

If the input supplies an authoritative Session type, only regular completed sessions enter
the benchmark. Keep early closes and incomplete snapshots visible, but give neither a daily
multiple. Keep only whole, nonnegative share counts for this feed. A reported zero is
valid, but a blank or a fractional count is not. For example, a preceding
100.5-share row invalidates the five-session baseline even when today's 200
shares are valid. Leave the bad row in place: skipping it would silently
reach back to a sixth session. The baseline recovers after five valid sessions.
The default price-provider replay has no session labels and remains an observed-bar benchmark.
Fully absent dates require an external calendar to detect and an intraday ratio needs
historical cumulative volume measured at the same elapsed session time.

The optional case evaluates the first completed session after a fictional 2-for-1 split.
A prior median of 100 old shares is 200 in the new share unit. Comparing today’s 200 new
shares directly with 100 old shares reports 2×; comparing in the same units reports 1×.
The same displayed 100-to-200 comparison could mean a real doubling if the prior 100
is already in the new unit. Doubling that already-restated baseline would hide the real
increase. Confirm the volume basis from the data source before adjusting it. The default
Yahoo replay uses reported volume and does not assume or infer its split basis.

The optional synthetic pace case compares the first 30 minutes of the
current regular session with the first 30 minutes of five earlier regular
sessions. All counts use the same share units and each snapshot is already
available when evaluated. Today's 750 shares divided by the prior median
of 600 gives 1.25 times the usual pace. Dividing by the prior median
full-day total of 1,000 instead gives 0.75:
\[
\frac{750}{600}=1.25,\qquad \frac{750}{1000}=0.75.
\]
The latter is a fraction of a typical full day, not evidence that trading
is slower than normal by this time. The earlier full-day counts are known
at the decision, but the current session's final count is not. Neither
ratio predicts that final count; volume need not accrue evenly. In a real replay
compare matching elapsed intervals and delivery timestamps, and withhold
the comparison if the required snapshots are missing. Daily bars alone
cannot recover their partial-day histories.

Run `uv run --offline --no-sync python examples/49_lagged_volume.py --pace-case`
to check the two denominators.

"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("history + shift + rolling", "Prior-only volume baseline", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="1mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Volume"]])


def explore(frame):
    f = lab.daily_panel(frame).reset_index()
    v = lab.whole_counts(f["Volume"])
    if "Session type" in f:
        if not f["Session type"].isin(["regular", "early close", "partial"]).all():
            raise ValueError(
                "need an explicit recognized session type for every labeled row"
            )
        regular = f["Session type"].eq("regular")
        prior = v.loc[regular].shift(1).rolling(5, min_periods=5).median()
        f["Comparison basis"] = f["Session type"].map(
            {
                "regular": "Regular sessions only",
                "early close": "Excluded: early close",
                "partial": "Excluded: incomplete snapshot",
            }
        )
    else:
        prior = v.shift(1).rolling(5, min_periods=5).median()
        f["Comparison basis"] = "Observed bars; session length unverified"
    f["Prior median"] = prior
    f["Volume multiple"] = v / prior.where(prior > 0)
    return f.tail(6)


def split_volume_case():
    """Compare two fictional volume tapes at a known 2-for-1 event."""
    dates = pd.bdate_range("2025-03-03", periods=6).strftime("%Y-%m-%d")
    split_ratio, displayed_prior, current = 2, 100, 200

    def event_multiple(prior):
        tape = pd.DataFrame(
            {
                "Date": dates,
                "Volume": [prior] * 5 + [current],
                "Session type": "regular",
            }
        )
        return explore(tape)["Volume multiple"].iloc[-1]

    converted_prior = displayed_prior * split_ratio
    unconverted = event_multiple(displayed_prior)
    converted = event_multiple(converted_prior)
    return pd.DataFrame(
        [
            (
                "Prior volume in old shares",
                displayed_prior,
                current,
                converted_prior,
                converted,
                unconverted,
            ),
            (
                "Prior volume already in new shares",
                displayed_prior,
                current,
                displayed_prior,
                unconverted,
                converted,
            ),
        ],
        columns=[
            "Declared prior basis",
            "Displayed prior median",
            "Current new shares",
            "Prior median in new shares",
            "Comparable multiple",
            "Wrong-basis multiple",
        ],
    )


def pace_case():
    """Contrast a matched-period volume baseline with a mismatched daily total."""
    history = pd.DataFrame(
        {
            "Prior session": pd.bdate_range("2025-03-03", periods=5).strftime(
                "%Y-%m-%d"
            ),
            "First 30 minutes shares": [400, 550, 600, 650, 800],
            "Completed session shares": [850, 950, 1000, 1100, 1300],
        }
    )
    now = 750
    baselines = [
        ("Matched first 30 minutes", history["First 30 minutes shares"].median()),
        (
            "Full day (not a pace baseline)",
            history["Completed session shares"].median(),
        ),
    ]
    comparison = pd.DataFrame(
        [(label, now, median, now / median) for label, median in baselines],
        columns=[
            "Comparison",
            "Current first 30 minutes shares",
            "Prior median shares",
            "Multiple",
        ],
    )
    return history, comparison


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(split_volume_case().to_string(index=False))
    elif sys.argv[1:] == ["--pace-case"]:
        history, comparison = pace_case()
        print(
            "Original synthetic data: five prior regular sessions and a 30-minute snapshot on 2025-03-10."
        )
        print(history.to_string(index=False))
        print()
        print(comparison.to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
