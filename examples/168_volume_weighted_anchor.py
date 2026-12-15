"""Fade a discount to a volume-weighted close

Is price unusually low relative to where recent high-volume sessions closed?

Compute a 20-session volume-weighted mean of closing prices, including today. Enter when the ordinary close is at least 2% below that anchor.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Replace the volume weights with equal weights. Find a decision where the two averages disagree and identify the high-volume day responsible.

This daily-bar anchor weights entire days at their closing price. It is not intraday VWAP or a known executable price.

Theory
------
**Weight the last 20 closes by volume.** Multiply each close by its session’s share volume.
Add those products and divide by the total shares traded. Today counts too, so a heavy selloff
can pull the reference down and shrink the apparent discount.

The ordinary close must fall at least 2% below that reference. Daily bars cannot tell you how
many shares actually traded at each closing price.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + volume weighted anchor",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Discount %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    anchor = (b.Volume * b.Close).rolling(20).sum() / b.Volume.rolling(20).sum()
    discount = 100 * (b.Close / anchor - 1)
    return sr.signal(discount <= -2, **{SCORE: discount, "Anchor USD": anchor})


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
