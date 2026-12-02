r"""Fade a close near the session low

Does a weak close within today’s range precede a stronger next session?

Locate the close within its own high–low range: \(\frac{C-L}{H-L}\). Zero means a close at the low, one means a close at the high. Enter in the bottom quarter, including 0.25.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a qualifying day that still closed above the previous close. Why can range position disagree with the daily return?

A very narrow range can produce an extreme ratio. A zero range is undefined and never generates an order.

Theory
------
Subtracting the low and dividing by high minus low puts the close on a scale from zero at the
session low to one at the high. A bar from $100 to $110 closing at $101 scores 0.10 whether
it opened at $100 or at $109. This rule can therefore trigger on either an up or a down
session: it tests the location of the finish, not the signed daily return. A zero-width bar
cannot identify any location within a range.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + weak range close", "SPY rule readings and trade ledger", 3)
SCORE = "Range position"


def fetch():
    return tr.bars("SPY")


def decide(b):
    width = b.High - b.Low
    position = (b.Close - b.Low) / width.where(width > 0)
    return sr.signal(position <= 0.25, **{SCORE: position})


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
