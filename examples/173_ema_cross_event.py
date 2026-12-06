r"""Trade the session after a bullish EMA crossover

If the fast EMA crosses above the slow EMA at today’s close, which session can you actually trade?

Compute the 10- and 30-session exponential moving averages (EMAs) of adjusted close. At each signal close, compare the unrounded fast-minus-slow spread with its value one session earlier. A change from zero or below to strictly positive is one bullish crossover.
After a crossover, submit a buy limit for the next observed opening auction if cash covers at least one whole share at the limit plus the entry fee. If filled, sell at that session’s close. The trade earns neither the move into the signal close nor the overnight return before entry.

Count the positive spreads and the new bullish crossovers in this replay. When do several positive days produce only one signal? Could the two counts be equal if the spread alternated sign every session?

A crossover is not a fill. If the next open exceeds the buy limit, the order expires. A sideways market can produce repeated trades and fees; this rule does not hold until a bearish crossover.

Theory
------
A moving average is a slower-moving reference for price. An exponential moving average (EMA) starts
here at the first adjusted close. With span N, move the old average by \(\frac{2}{N+1}\) of the gap
from it to the new close. A span of 10 follows prices more quickly than a span of 30.

The signal is the moment the fast line crosses above the slow line, not every day it stays above.
Yesterday's lines may have been equal, but today's fast line must be strictly higher. Each line is
shown only after its own span of closes. You need both yesterday's comparison and today's, so the
first possible crossover reading is at close 31.

Separate the signal clock from the trade clock. The chart marks the close where the spread turned positive. The ticket uses the next session’s ordinary open and close, not the adjusted EMA levels. The 2025 window is defined by trade date: the previous year’s last close can supply the first signal, but the last close of 2025 has no next trade in this window.

Ten positive closes in a row after a change of sign do not generate ten entries. Conversely, if every positive close follows a nonpositive one with both spreads observable, every positive close is a new event.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + Series.ewm",
    "SPY crossover signals and next-session fills",
    3,
)
SCORE = "EMA spread"


def fetch():
    return tr.bars("SPY")


def decide(b):
    c = b["Adj Close"]
    fast = c.ewm(span=10, adjust=False, min_periods=10).mean()
    slow = c.ewm(span=30, adjust=False, min_periods=30).mean()
    gap = fast - slow
    prior = gap.shift()
    return sr.signal(
        (gap > 0) & (prior <= 0),
        **{SCORE: gap, "Prior EMA spread": prior, "EMA 10": fast, "EMA 30": slow},
    )


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore, event_report=sr.crossover_evidence)
