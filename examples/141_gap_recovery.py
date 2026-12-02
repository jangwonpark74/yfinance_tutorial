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

The cutoffs include exact ties. A $10.89 open after $11 is exactly
1% lower in quoted cents, and $9.03 is exactly halfway between $10
and $8.06. Binary arithmetic can put either tie just on the wrong
side of the comparison. Treat only machine-rounding-sized differences
as equal; a one-cent miss stays a miss. The ledger keeps the calculated
gap and recovery rather than rounding them to pass the rule.
"""

import numpy as np

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + gap recovery", "SPY rule readings and trade ledger", 3)
SCORE = "Opening gap %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    prev = b.Close.shift()
    ratio = b.Open / prev
    midpoint = (prev + b.Open) / 2
    gap = 100 * (ratio - 1)
    reclaim = b.Close - midpoint
    # Honor exact decimal-price ties lost to a few binary rounding steps.
    tolerance = 4 * np.finfo(float).eps
    gap_ok = (ratio <= 0.99) | np.isclose(ratio, 0.99, rtol=tolerance, atol=0)
    reclaim_ok = (b.Close >= midpoint) | np.isclose(b.Close, midpoint, rtol=tolerance, atol=0)
    return sr.signal(gap_ok & reclaim_ok, **{SCORE: gap, "Above midpoint USD": reclaim})


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
