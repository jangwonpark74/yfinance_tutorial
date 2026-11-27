"""Trade the first day of a bullish EMA crossover

Is crossing into an uptrend the same signal as remaining in one?

Compute 10- and 30-session exponential moving averages of adjusted close with pandas adjust=False. Enter only when the fast-minus-slow spread turns positive from zero or below. No new order is submitted merely because the fast EMA remains higher.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Count the days with a positive spread, then count crossings. Why should the crossing count be much smaller?

A sideways market can cause repeated crossings with little price movement. This is not a hold-until-bearish crossover portfolio.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + ema cross event", "SPY rule readings and trade ledger", 3)
SCORE = "EMA spread"


def fetch():
    return tr.bars("SPY")


def decide(b):
    c = b["Adj Close"]
    fast = c.ewm(span=10, adjust=False, min_periods=10).mean()
    slow = c.ewm(span=30, adjust=False, min_periods=30).mean()
    gap = fast - slow
    prior = gap.shift()
    return sr.signal(
        (gap > 0) & (prior <= 0), **{SCORE: gap, "Prior EMA spread": prior}
    )


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
