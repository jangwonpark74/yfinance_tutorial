"""Wait for price to return inside the lower band

What changes if a dip buyer waits for evidence of recovery instead of buying the first extreme close?

Build a 20-session lower band at the rolling mean minus two sample standard deviations, including each day’s close. Trigger only when yesterday closed below its own band and today closes back at or above today’s band.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Compare the first re-entry with the earlier below-band session. Which part of the rebound has already happened before an order can be submitted?

A moving band can fall toward price. A re-entry does not necessarily mean the price rose.

Theory
------
Each day’s lower band equals its own rolling mean minus two rolling standard deviations,
including that day’s close. Re-entry means yesterday’s close was below yesterday’s band and
today’s close is at or above today’s band. Even an unchanged price can re-enter if the band
drops far enough. The two-standard-deviation construction is a moving reference for this
rule, not a claim that exactly 95% of future stock prices lie between the bands.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + lower band reentry",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Band distance %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    c = b["Adj Close"]
    w = c.rolling(20)
    lower = w.mean() - 2 * w.std()
    dist = 100 * (c / lower.where(lower > 0) - 1)
    prev = dist.shift()
    return sr.signal(
        (prev < 0) & (dist >= 0), **{SCORE: dist, "Prior distance %": prev}
    )


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
