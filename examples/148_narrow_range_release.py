"""Trade a breakout after a narrow-range day

Does a quiet session followed by a confirmed upside break give a useful entry signal?

Yesterday must have the smallest high-minus-low range of the seven sessions ending yesterday (ties count). Today must close strictly above yesterday’s high. Only then may the next-session opening order be submitted.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Mark the compression day, confirmation day and trade day on the ledger. What return would be counted too early if you entered on the confirmation close?

This tests an end-of-day confirmation rule. A daily high crossing the level without a closing confirmation is not a signal.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + narrow range release",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Break above prior high %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    width = b.High - b.Low
    prior_width = width.shift()
    minimum = prior_width.rolling(7).min()
    margin = 100 * (b.Close / b.High.shift() - 1)
    return sr.signal(
        (prior_width == minimum) & (margin > 0),
        **{SCORE: margin, "Prior range USD": prior_width, "7d min range USD": minimum},
    )


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
