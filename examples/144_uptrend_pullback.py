"""Buy a dip only above the long-term average

How does a long-term trend filter change a short-term pullback strategy?

Require SPY’s adjusted close to be above its trailing 200-session average. In that uptrend, enter only after a three-session adjusted return of −2% or worse. Both conditions must hold at the signal close.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a three-day selloff that failed the trend filter. Inspect what the unfiltered next-session trade would have earned after fees.

Long moving averages react slowly at turning points. Filtering losses can also discard profitable rebounds.

Theory
------
This rule makes a conditional reversal hypothesis: a three-session fall of at least 2% might
mean something different above the 200-session average than below it. Two identical pullbacks
can therefore produce opposite entry decisions. The slow condition compares today’s price
level with its average; it does not require the average itself to be rising. To test whether
that filter adds value, the useful comparator is the same pullback rule without the slow
condition, on the same eligible sessions and after the same costs.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + uptrend pullback", "SPY rule readings and trade ledger", 3)
SCORE = "Three-session return %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    c = b["Adj Close"]
    r = 100 * c.pct_change(3, fill_method=None)
    trend = 100 * (c / c.rolling(200).mean() - 1)
    return sr.signal((r <= -2) & (trend > 0), **{SCORE: r, "Above SMA200 %": trend})


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
