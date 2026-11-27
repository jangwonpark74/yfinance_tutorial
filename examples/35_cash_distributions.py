"""Build a quarterly distribution ledger

How many cash distributions did SPY record in each calendar quarter?

Load daily dividend events across a fixed calendar year.
Group by calendar quarter and distinguish observed daily bars from rows with a positive cash dividend.
Sum cash per share only when every supplied bar has a dividend field; show missing-bar counts alongside known events.

Compare payment counts with cash per share. Must equal counts imply equal amounts?

Yahoo’s historical dividend event date is generally the ex-date, not the cash payment date. Missing trading bars can hide events.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history(actions=True)", "Quarterly distributions per share", 2)


def fetch():
    bars = yf.Ticker("SPY").history(
        start="2025-01-01", end="2026-01-01", actions=True, auto_adjust=False
    )
    return lab.dated(lab.check(bars)[["Dividends"]])


def explore(frame):
    quarter = (
        pd.to_datetime(frame["Date"]).dt.to_period("Q").astype(str).rename("Quarter")
    )
    values = frame["Dividends"].groupby(quarter)
    missing = values.size() - values.count()
    return pd.DataFrame(
        {
            "Bars with data": values.count(),
            "Missing bars": missing,
            "Positive events": values.apply(lambda x: x.gt(0).sum()),
            "Cash / share USD": values.sum(min_count=1).where(missing.eq(0)),
        }
    ).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
