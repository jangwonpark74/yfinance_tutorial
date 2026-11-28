"""Buy a failed breakdown below prior support

Can a new low and a recovery above support be separated from a genuine closing breakdown?

Freeze support at the lowest low of the previous ten sessions. Today must trade strictly below that floor but close back at or above it. Use daily bars, not an assumed intraday entry at support.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a session that pierced the floor but closed below it. What would be wrong with counting the low alone as a reversal?

The daily bar does not reveal a feasible fill at the floor or the time spent below it.

Theory
------
The reference floor is the lowest low of the previous ten sessions, excluding today. The low
must go strictly below that known level and the close must finish back at or above it.
Touching the floor without breaking it is not a failed breakdown. The two recorded dollar
distances distinguish how deep the breach was from how far the close recovered. They do not
tell you how long the price stayed below the floor or what an intraday order there would have
earned.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + failed breakdown", "SPY rule readings and trade ledger", 3)
SCORE = "Floor breach USD"


def fetch():
    return tr.bars("SPY")


def decide(b):
    floor = b.Low.shift().rolling(10).min()
    breach = floor - b.Low
    reclaim = b.Close - floor
    return sr.signal(
        (breach > 0) & (reclaim >= 0),
        **{SCORE: breach, "Reclaim USD": reclaim, "Prior floor USD": floor},
    )


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
