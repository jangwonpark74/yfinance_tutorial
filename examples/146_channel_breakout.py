"""Buy strength above a prior price channel

When does a trend-following rule buy the move that a contrarian rule might fade?

Use the highest high from the previous 20 sessions as a fixed hurdle. Enter only when today’s ordinary close is strictly above it. The comparison excludes today’s high.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Replace the prior channel with one including today. Explain why a close above that maximum is impossible on a valid bar.

This is a one-session breakout test, not the original multi-day Turtle system. An overnight jump before entry is not earned.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + channel breakout", "SPY rule readings and trade ledger", 3)
SCORE = "Breakout margin %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    ceiling = b.High.shift().rolling(20).max()
    margin = 100 * (b.Close / ceiling - 1)
    return sr.signal(margin > 0, **{SCORE: margin, "Prior ceiling USD": ceiling})


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
