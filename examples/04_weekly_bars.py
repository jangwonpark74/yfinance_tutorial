"""Build weekly OHLCV from daily bars

How would you summarize several trading sessions without losing the high or low?

Fetch daily MSFT bars over a fixed month. Convert the exchange-local date labels into a pandas DatetimeIndex.
Group days into weeks ending Friday. Take first open, maximum high, minimum low, last close and summed volume.
Count observed sessions in each group. Leave an aggregate field unknown if any of its daily values is missing.

Replace the closing aggregation with a mean and compare. Why would that not be a weekly closing price?

Week ending is a bucket label, not necessarily a trading date. Boundary weeks and holiday weeks may have fewer than five observations.

Theory
------
Aggregation depends on what the field measures. Volume is a flow: add the shares traded. High
and low are extremes: keep the maximum and minimum, even if they happened midweek. Open and
close are endpoints, so averaging the daily closes would answer a different question. In a
four-session holiday week, 100 shares each day means 400 shares, not weaker daily activity
than a five-session week at the same pace. The Friday label names a bucket; it need not be a
trading date.
"""

import pandas as pd
import yfinance as yf
import lab


def fetch():
    bars = yf.Ticker("MSFT").history(
        start="2025-01-01", end="2025-02-01", auto_adjust=False
    )
    return lab.dated(bars[["Open", "High", "Low", "Close", "Volume"]])


def explore(frame):
    daily = lab.daily_panel(frame)
    daily.index = pd.to_datetime(daily.index)
    weeks = daily.resample("W-FRI")
    result = weeks.agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}
    )
    for field in result.columns:
        result[field] = result[field].where(weeks[field].count().eq(weeks.size()))
    result["Sessions"] = weeks.size()
    result = result.loc[result["Sessions"] > 0]
    result.index = result.index.strftime("%Y-%m-%d")
    return result.rename_axis("Week ending").reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
