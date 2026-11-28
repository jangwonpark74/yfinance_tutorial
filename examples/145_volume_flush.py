"""Fade a high-volume selloff

Does a down day with exceptional participation look different from an ordinary red day?

Divide today’s volume by the median of the preceding 20 volumes, excluding today. Require at least 1.5 times that median and an adjusted-close loss of at least 1.5%.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Locate a large loss on ordinary volume and a smaller loss on high volume. Explain why neither alone qualifies.

High volume is not proof of seller exhaustion; important news can attract volume and start a longer decline.

Theory
------
The two thresholds measure different things: price change supplies direction, while volume
relative to the previous 20-session median supplies unusual activity. High volume alone
cannot identify forced selling because every executed share has both a buyer and a seller. An
equally large decline can fail the rule on normal volume. A next-session rebound would be
consistent with temporary selling pressure, but would not establish it as the cause without
evidence about who traded and why.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + volume flush", "SPY rule readings and trade ledger", 3)
SCORE = "Volume multiple"


def fetch():
    return tr.bars("SPY")


def decide(b):
    ratio = b.Volume / b.Volume.shift().rolling(20).median()
    r = 100 * b["Adj Close"].pct_change(fill_method=None)
    return sr.signal((ratio >= 1.5) & (r <= -1.5), **{SCORE: ratio, "Day return %": r})


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
