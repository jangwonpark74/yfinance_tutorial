"""Audit price bars before analysis

Which daily rows should be investigated before computing returns?

Keep the ordinary OHLC and volume fields as received, including missing rows if Yahoo supplies them.
Test each row for missing or nonfinite fields, nonpositive OHLC, negative volume, inverted high/low geometry, impossible date labels and repeated dates.
Keep every flagged row. Gate the price move on both adjacent observed date labels having one valid price bar each.

Damage a price bar in the middle of a copy. Check that both adjacent moves disappear and that a volume-only error is handled differently.

These checks detect internal inconsistencies, not missing sessions absent from the response or prices that are plausible but incorrect.

Theory
------
These checks are necessary conditions for a usable bar, not proof of a correct price. A close
above the high contradicts the definition of the high. Two otherwise valid rows bearing the
same session date could double-count volume. But multiplying all four prices by the same
erroneous factor preserves their ordering and can pass every within-row price check. Keep
flagged rows visible and reconcile suspicious prices or dates with another record before
using them. A missing value must stay missing whether pandas represents it as
NaN or as the nullable value pd.NA.
For this price-only diagnostic a session needs one dated bar with complete,
positive and consistent OHLC. A volume-only problem still fails the row audit
but does not withhold a price move. Mark a quarantined date as missing on the
observed date grid instead of dropping it and computing a multi-observation
move. This grid does not detect an exchange session wholly absent from the tape.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history(keepna=True)", "Row-level bar diagnostics", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="5d", keepna=True, auto_adjust=False)
    return lab.dated(lab.check(bars)[["Open", "High", "Low", "Close", "Volume"]])


def explore(frame):
    frame = frame.reset_index(drop=True).copy()
    fields = ["Open", "High", "Low", "Close", "Volume"]
    x = frame[fields].apply(pd.to_numeric, errors="coerce")
    prices = x[["Open", "High", "Low", "Close"]]
    finite = (x.gt(-float("inf")) & x.lt(float("inf"))).fillna(False)
    flags = pd.DataFrame(
        {
            "missing/nonfinite": ~finite.all(axis=1),
            "nonpositive price": prices.le(0).any(axis=1),
            "negative volume": x["Volume"].lt(0).fillna(False),
            "invalid OHLC": ((x["High"] < prices.max(axis=1))
                             | (x["Low"] > prices.min(axis=1))).fillna(False),
            "invalid date": ~lab.valid_session_dates(frame["Date"]),
            "duplicate date": frame["Date"].duplicated(keep=False),
        }
    )
    frame["Audit"] = flags.apply(lambda row: "; ".join(row.index[row]) or "OK", axis=1)

    dates = frame["Date"]
    grid = pd.Index(sorted(dates.loc[~flags["invalid date"]].unique()))
    price_ok = (
        (prices.gt(0) & finite[prices.columns]).all(axis=1)
        & ~flags[["invalid OHLC", "invalid date", "duplicate date"]].any(axis=1)
    )
    closes = x.loc[price_ok, "Close"].set_axis(dates.loc[price_ok]).reindex(grid)
    prior = dates.map(closes.shift())
    status = pd.Series("Eligible", index=frame.index)
    status = status.mask(prior.isna(), "Previous price bar withheld")
    status = status.mask(dates.isin(grid[:1]), "No previous observed date")
    status = status.mask(~price_ok, "Current price bar withheld")
    frame["Price move status"] = status
    frame["Observed close move %"] = 100 * (x["Close"].where(price_ok) / prior - 1)
    return frame


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
