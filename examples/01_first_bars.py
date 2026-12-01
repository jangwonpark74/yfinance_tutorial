"""Read your first price bars

What does one row of ETF history actually tell you?

Create a Ticker for SPY, an ETF, and request five daily bars. A bar is one exchange session, not necessarily a calendar day.
Keep Date, Open, High, Low, Close and Volume. The first four price fields describe the session; volume counts traded units.
Subtract Low from High to see the range in dollars. Leave it blank if either price is unusable or the high is below the low.

Add a column for Close minus Open. How can a large trading range coexist with a small open-to-close move?

An in-progress session can change. The range is not a return, and volume is not a dollar amount.

Theory
------
A daily bar preserves four prices, not the sequence of trades. Suppose the open and close are
both $100 and the extremes are $95 and $105. A low-then-high path and a high-then-low path
both produce a $10 range and a zero open-to-close return. A stop below $100 and a profit
target above it could have been reached in either order. Even perfect daily bars cannot
settle which order would have filled first.

If high and low are both $100, the range really is zero. If a row reports
a high of $99 and a low of $101, a negative range would be a data error.
Keep the original values visible and leave the range blank instead of
swapping the prices or taking an absolute value.
"""

import pandas as pd
import yfinance as yf
import lab


def fetch():
    bars = yf.Ticker("SPY").history(period="5d", interval="1d", auto_adjust=False)
    return lab.dated(bars[["Open", "High", "Low", "Close", "Volume"]])


def explore(frame):
    limits = frame[["High", "Low"]].apply(pd.to_numeric, errors="coerce")
    limits = lab.usable_prices(limits)
    high, low = limits["High"], limits["Low"]
    day_range = (high - low).where(high.ge(low))
    return frame.assign(**{"Range USD": day_range})


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
