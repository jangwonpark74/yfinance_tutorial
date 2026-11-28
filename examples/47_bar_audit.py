"""Audit price bars before analysis

Which daily rows should be investigated before computing returns?

Keep the ordinary OHLC and volume fields as received, including missing rows if Yahoo supplies them.
Test each row for missing or nonfinite fields, nonpositive OHLC, negative volume, inverted high/low geometry, impossible date labels and repeated dates.
Retain rows with their flags; a clean sample should say OK rather than inventing errors.

Run explore() on a copy with High set below Low and with a repeated date. Can a row carry more than one reason?

These checks detect internal inconsistencies, not missing sessions absent from the response or prices that are plausible but incorrect.

Theory
------
These checks are necessary conditions for a usable bar, not proof of a correct price. A close
above the high contradicts the definition of the high. Two otherwise valid rows bearing the
same session date could double-count volume. But multiplying all four prices by the same
erroneous factor preserves their ordering and can pass every within-row price check. Keep
flagged rows visible and reconcile suspicious prices or dates with another record before
using them.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history(keepna=True)", "Row-level bar diagnostics", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="5d", keepna=True, auto_adjust=False)
    return lab.dated(lab.check(bars)[["Open", "High", "Low", "Close", "Volume"]])


def explore(frame):
    fields = ["Open", "High", "Low", "Close", "Volume"]
    x = frame[fields].apply(pd.to_numeric, errors="coerce")
    prices = x[["Open", "High", "Low", "Close"]]
    flags = pd.DataFrame(
        {
            "missing/nonfinite": ~((x > -float("inf")) & (x < float("inf"))).all(
                axis=1
            ),
            "nonpositive price": prices.le(0).any(axis=1),
            "negative volume": x["Volume"].lt(0),
            "invalid OHLC": (x["High"] < prices.max(axis=1))
            | (x["Low"] > prices.min(axis=1)),
            "invalid date": ~lab.valid_session_dates(frame["Date"]),
            "duplicate date": frame["Date"].duplicated(keep=False),
        }
    )
    frame["Audit"] = flags.apply(lambda row: "; ".join(row.index[row]) or "OK", axis=1)
    return frame


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
