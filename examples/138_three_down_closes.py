"""Fade three consecutive down closes

Does a sequence of small losses tell a different story from one large loss?

Count negative adjusted-close changes within the last three sessions. Require all three to be negative; a flat close breaks the sequence. A fourth consecutive down close qualifies again.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Pick a run of four losses. Which sessions can generate orders and why do they not constitute one multi-day position?

The count ignores the size of each loss. A persistent decline can produce a string of fresh entries.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + three down closes",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Down closes of 3"


def fetch():
    return tr.bars("SPY")


def decide(b):
    d = b["Adj Close"].diff()
    count = d.lt(0).where(d.notna()).astype(float).rolling(3).sum()
    return sr.signal(count == 3, **{SCORE: count})


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
