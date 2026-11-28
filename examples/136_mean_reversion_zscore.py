"""Buy a dip below the recent mean

How far below its recent average must SPY close before this rule takes the other side?

Compute the mean and sample standard deviation of the preceding 20 adjusted closes, excluding today. Express today’s distance in those units. Enter at a z-score of −1.5 or lower.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find the first qualifying close. Reconcile its z-score to the previous 20 observations, then check whether the following open was below the limit.

A low z-score describes an unusual price, not a probability that it will bounce. A persistent selloff can keep generating losing signals.

Theory
------
The z-score standardizes a price level against the previous 20 adjusted closes, not a one-day
return against previous returns. If the prior mean is $100 and the prior standard deviation
$2, a $97 close is 1.5 standard deviations below the mean and qualifies. The same $3
shortfall in a more volatile window may not. This tests whether a relative price displacement
precedes a rebound after the next open; the rolling mean is neither intrinsic value nor a
price the strategy is entitled to receive.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + mean reversion zscore",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Price z"


def fetch():
    return tr.bars("SPY")


def decide(b):
    c = b["Adj Close"]
    prior = c.shift().rolling(20)
    mean, sd = prior.mean(), prior.std()
    z = (c - mean) / sd.where(sd > 0)
    return sr.signal(z <= -1.5, **{SCORE: z, 'Adjusted close': c, 'Prior mean': mean, 'Prior SD': sd})


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
