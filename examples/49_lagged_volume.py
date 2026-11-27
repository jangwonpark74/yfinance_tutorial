"""Build a volume baseline without looking ahead

Was today’s volume unusual compared with the preceding five observations?

Retrieve one month of SPY daily volume and sort observations chronologically.
Shift by one bar before taking the five-observation median. The day under evaluation must not affect its own baseline.
Divide current observed volume by the positive prior median. A value above one means more volume than the recent baseline.

Multiply the last day’s volume by ten. Its ratio should change but its prior median should not.

A partial session and an early close mechanically reduce volume. The final volume is not available at the start of the session.
"""

import yfinance as yf
import lab

CAPABILITY = ("history + shift + rolling", "Prior-only volume baseline", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="1mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Volume"]])


def explore(frame):
    f = frame.sort_values("Date").copy()
    v = f["Volume"]
    prior = v.shift(1).rolling(5, min_periods=5).median()
    f["Prior median"] = prior
    f["Volume multiple"] = v / prior.where(prior > 0)
    return f.tail(6)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
