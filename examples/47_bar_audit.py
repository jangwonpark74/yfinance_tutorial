"""Audit price bars before analysis

Which daily rows should be investigated before computing returns?

Keep the ordinary OHLC and volume fields as received, including missing rows if Yahoo supplies them.
Test each row for missing or nonfinite fields, nonpositive OHLC, negative or fractional share counts, inconsistent high/low prices, invalid dates and repeated dates.
Keep every flagged row. Gate the price move on both adjacent observed date labels having one valid price bar each.

Damage a price bar in the middle of a copy. Check that both adjacent moves disappear and that a volume-only error is handled differently.

By default the audit checks only dates in the response. Use an independent session calendar to find wholly missing rows. Plausible but incorrect prices can still pass.

Theory
------
A bar can pass a sanity check and still report the wrong price. A close above the high is
impossible, and two rows for one session could count its volume twice. But if every price were
accidentally doubled, their order would still look right. A flag tells you what to investigate, not
how to fix it. Keep the suspect row visible and check another record. A blank stays unknown whether
the software labels it NaN or pd.NA.

To calculate a price move, require one dated bar whose open, high, low and close are all positive
and consistent. A volume-only problem still fails the row audit but does not withhold a price move.
This SPY feed measures volume in whole shares: 100.5 is flagged, not rounded, while a reported zero
passes the volume check. Other feeds may report different units. Mark a quarantined date as missing
on the observed date grid instead of dropping it and computing a multi-observation move. This grid
does not detect an exchange session wholly absent from the tape.

Run python examples/47_bar_audit.py --calendar-case. The fictional tape
has a Monday close of 100, a Wednesday close of 110 and a Thursday close
of 112. On the observed grid, Wednesday shows 10%, a move across two
scheduled sessions. Supply the independently declared Monday–Thursday grid
and the missing Tuesday is visible. The audit withholds Tuesday and
Wednesday moves; it still reports Thursday’s move of about 1.82%. It
does not insert a price or assume Tuesday was a holiday. The supplied
calendar must already cover the relevant exchange and instrument.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("history(keepna=True)", "Row-level bar diagnostics", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="5d", keepna=True, auto_adjust=False)
    return lab.dated(lab.check(bars)[["Open", "High", "Low", "Close", "Volume"]])


def explore(frame, *, sessions=None):
    frame = frame.reset_index(drop=True).copy()
    absent = []
    if sessions is not None:
        schedule = pd.Series(sessions, dtype="object")
        if (
            schedule.empty
            or not lab.valid_session_dates(schedule).all()
            or not schedule.is_unique
        ):
            raise ValueError("need a nonempty calendar of unique valid session dates")
        valid_dates = frame.loc[lab.valid_session_dates(frame["Date"]), "Date"]
        if not valid_dates.isin(schedule).all():
            raise ValueError("a valid input date is outside the supplied calendar")
        absent = schedule.loc[~schedule.isin(valid_dates)].tolist()
        if absent:
            frame = pd.concat(
                [frame, pd.DataFrame({"Date": absent})], ignore_index=True
            )
    fields = ["Open", "High", "Low", "Close", "Volume"]
    x = frame[fields].apply(pd.to_numeric, errors="coerce")
    prices = x[["Open", "High", "Low", "Close"]]
    finite = (x.gt(-float("inf")) & x.lt(float("inf"))).fillna(False)
    volume = x["Volume"].where(finite["Volume"])
    flags = pd.DataFrame(
        {
            "missing/nonfinite": ~finite.all(axis=1),
            "nonpositive price": prices.le(0).any(axis=1),
            "negative volume": x["Volume"].lt(0).fillna(False),
            "fractional share volume": (volume.ge(0) & volume.mod(1).ne(0)).fillna(
                False
            ),
            "invalid OHLC": (
                (x["High"] < prices.max(axis=1)) | (x["Low"] > prices.min(axis=1))
            ).fillna(False),
            "invalid date": ~lab.valid_session_dates(frame["Date"]),
            "duplicate date": frame["Date"].duplicated(keep=False),
        }
    )
    frame["Audit"] = flags.apply(lambda row: "; ".join(row.index[row]) or "OK", axis=1)

    dates = frame["Date"]
    grid = pd.Index(sorted(dates.loc[~flags["invalid date"]].unique()))
    price_ok = (prices.gt(0) & finite[prices.columns]).all(axis=1) & ~flags[
        ["invalid OHLC", "invalid date", "duplicate date"]
    ].any(axis=1)
    closes = x.loc[price_ok, "Close"].set_axis(dates.loc[price_ok]).reindex(grid)
    prior = dates.map(closes.shift())
    status = pd.Series("Eligible", index=frame.index)
    status = status.mask(prior.isna(), "Previous price bar withheld")
    status = status.mask(dates.isin(grid[:1]), "No previous observed date")
    status = status.mask(~price_ok, "Current price bar withheld")
    if absent:
        missing_scheduled = dates.isin(absent)
        frame.loc[missing_scheduled, "Audit"] = "Missing scheduled bar"
        status = status.mask(missing_scheduled, "Missing scheduled bar")
    frame["Price move status"] = status
    frame["Observed close move %"] = 100 * (x["Close"].where(price_ok) / prior - 1)
    if sessions is not None:
        valid = ~flags["invalid date"]
        return pd.concat(
            [frame.loc[valid].sort_values("Date", kind="stable"), frame.loc[~valid]],
            ignore_index=True,
        )
    return frame


def calendar_case():
    """The same fictional OHLC rows against observed and scheduled grids."""
    schedule = ["2025-03-03", "2025-03-04", "2025-03-05", "2025-03-06"]
    close = [100.0, 110.0, 112.0]
    tape = pd.DataFrame(
        {
            "Date": [schedule[i] for i in (0, 2, 3)],
            "Open": close,
            "High": close,
            "Low": close,
            "Close": close,
            "Volume": 100,
        }
    )
    columns = ["Date", "Price move status", "Observed close move %"]
    return explore(tape)[columns], explore(tape, sessions=schedule)[columns]


if __name__ == "__main__":
    if sys.argv[1:] == ["--calendar-case"]:
        observed, scheduled = calendar_case()
        print("Original synthetic data: one scheduled session is absent from the bars.")
        print("Observed grid")
        print(observed.to_string(index=False, float_format="{:.4f}".format))
        print("Supplied schedule")
        print(scheduled.to_string(index=False, float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
