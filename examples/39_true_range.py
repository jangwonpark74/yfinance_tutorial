"""Measure range including overnight gaps

What does true range capture that high minus low misses?

Fetch ordinary high, low and close for SPY. Shift close by one row to obtain the previous observed session close.
Compute three distances: high minus low, high to prior close, and low to prior close. Retain the largest of the three.
Average 14 complete true ranges. Leave the first range and incomplete windows missing under this strict definition.

Construct a day whose low exceeds yesterday’s close. Which of the three components drives true range?

This is a simple 14-session average in price units, not Wilder’s smoothed ATR. Price jumps around corporate actions need investigation.

Theory
------
True range is the width of the smallest price interval containing yesterday’s close and
today’s high and low. If the prior close was $100 and every trade today took place between
$105 and $108, the day range is $3 but the true range is $8. The extra $5 was a gap, not a
price at which a buyer could necessarily trade. Averaging these widths keeps the units in
dollars per share; it does not estimate a percentage return.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history + lagged close", "Gap-aware range & average", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["High", "Low", "Close"]])


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    prices = lab.usable_prices(frame[["High", "Low", "Close"]])
    previous = prices["Close"].shift()
    frame["Day range"] = (prices["High"] - prices["Low"]).where(prices["High"] >= prices["Low"])
    parts = pd.concat(
        [
            frame["Day range"],
            (prices["High"] - previous).abs(),
            (prices["Low"] - previous).abs(),
        ],
        axis=1,
    )
    frame["True range"] = parts.max(axis=1, skipna=False)
    frame["14-bar mean"] = frame["True range"].rolling(14).mean()
    return frame.tail(6)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
