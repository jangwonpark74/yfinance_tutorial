"""Build a volume baseline without looking ahead

Was today’s volume unusual compared with the preceding five comparable observations?

Retrieve one month of SPY daily volume and sort observations chronologically.
Shift by one bar before taking the five-observation median. The day under evaluation must not affect its own baseline.
Divide current observed volume by the positive prior median. A value above one means more volume than the recent baseline.

Multiply the last regular day’s volume by ten. Its ratio should change but its prior median should not.

A partial session and an early close mechanically reduce volume. The final volume is not available at the start of the session.

Theory
------
Relative volume compares today with a reference that was knowable before today’s trading
began. A volume of 300 against a prior five-session median of 100 gives a multiple of three,
whatever the share price. The median depends on the middle observation rather than the size
of the largest one; one enormous prior day has less influence than it would on a mean.
Several unusually busy days can still move the baseline, so a falling multiple need not mean
volume fell.

If the input supplies an authoritative Session type, only regular completed sessions enter
the benchmark. Keep early closes and incomplete snapshots visible, but give neither a daily
multiple. A missing volume in a regular row invalidates the affected five-row baseline.
The default price-provider replay has no session labels and remains an observed-bar benchmark.
Fully absent dates require an external calendar to detect and an intraday ratio needs
historical cumulative volume measured at the same elapsed session time.
"""

import yfinance as yf
import lab

CAPABILITY = ("history + shift + rolling", "Prior-only volume baseline", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="1mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Volume"]])


def explore(frame):
    f = lab.daily_panel(frame).reset_index()
    v = f["Volume"].where(f["Volume"].ge(0) & f["Volume"].lt(float("inf")))
    if "Session type" in f:
        if not f["Session type"].isin(["regular", "early close", "partial"]).all():
            raise ValueError("need an explicit recognized session type for every labeled row")
        regular = f["Session type"].eq("regular")
        prior = v.loc[regular].shift(1).rolling(5, min_periods=5).median()
        f["Comparison basis"] = f["Session type"].map({
            "regular": "Regular sessions only",
            "early close": "Excluded: early close",
            "partial": "Excluded: incomplete snapshot",
        })
    else:
        prior = v.shift(1).rolling(5, min_periods=5).median()
        f["Comparison basis"] = "Observed bars; session length unverified"
    f["Prior median"] = prior
    f["Volume multiple"] = v / prior.where(prior > 0)
    return f.tail(6)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
