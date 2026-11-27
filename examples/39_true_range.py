"""Measure range including overnight gaps

What does true range capture that high minus low misses?

Fetch ordinary high, low and close for SPY. Shift close by one row to obtain the previous observed session close.
Compute three distances: high minus low, high to prior close, and low to prior close. Retain the largest of the three.
Average 14 complete true ranges. Leave the first range and incomplete windows missing under this strict definition.

Construct a day whose low exceeds yesterday’s close. Which of the three components drives true range?

This is a simple 14-session average in price units, not Wilder’s smoothed ATR. Price jumps around corporate actions need investigation.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history + lagged close", "Gap-aware range & average", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["High", "Low", "Close"]])


def explore(frame):
    previous = frame["Close"].shift()
    frame["Day range"] = frame["High"] - frame["Low"]
    parts = pd.concat(
        [
            frame["Day range"],
            (frame["High"] - previous).abs(),
            (frame["Low"] - previous).abs(),
        ],
        axis=1,
    )
    frame["True range"] = parts.max(axis=1, skipna=False)
    frame["14-bar mean"] = frame["True range"].rolling(14).mean()
    return frame.tail(6)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
