"""Buy after a downside gap is partly reclaimed

Does an overnight selloff followed by a partial same-day recovery carry into the next session?

Require the signal-day open to be at least 1% below the preceding ordinary close. Require the signal-day close to reclaim at least half that gap, measured against the midpoint of those two prices.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a qualifying day and mark the prior close, gap open, midpoint and actual close. Which overnight move is not earned by the replay?

A price-only gap may reflect a dividend. This rule buys the next session, not the gap open that armed the signal.

Theory
------
First require an opening gap down of at least 1% from the prior close; then ask how much of
the lost dollar distance the session recovered. From a $100 prior close and a $96 open, $98
is the halfway point. A close there qualifies despite being below yesterday’s close. That $2
recovery is information for the signal, not profit for the order it generates: the simulated
buyer does not enter until the following session.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + gap recovery", "SPY rule readings and trade ledger", 3)
SCORE = "Opening gap %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    prev = b.Close.shift()
    gap = 100 * (b.Open / prev - 1)
    reclaim = b.Close - (prev + b.Open) / 2
    return sr.signal(
        (gap <= -1) & (reclaim >= 0), **{SCORE: gap, "Above midpoint USD": reclaim}
    )


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
