r"""Buy a two-session RSI washout

How does a two-day oscillator distinguish a sharp loss from a small gain after a down day?

Use simple two-session sums of upward and downward adjusted-close changes. RSI is 100 times gains divided by total absolute movement; enter at 10 or lower. This is simple-window RSI, not Wilder smoothing.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a zero-RSI day and calculate both changes. Then find a day when the RSI is low despite one positive close.

A flat two-day window has no defined ratio. The replay marks it unavailable rather than reading zero as oversold.

Theory
------
This two-session RSI is the share of total absolute price movement that was upward. A $9 fall
followed by a $1 rise gives \(100\times\frac{1}{9+1}=10\), so the rule can qualify even on an up
close. Two flat changes leave the denominator zero: that is no reading, not the strongest buy
signal. Unlike a smoothed long-window RSI, one old move drops out completely as soon as the
two-change window rolls forward.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + rsi2 reversal", "SPY rule readings and trade ledger", 3)
SCORE = "Simple RSI 2"


def fetch():
    return tr.bars("SPY")


def decide(b):
    change = b["Adj Close"].diff()
    gains = change.clip(lower=0).rolling(2).sum()
    moves = change.abs().rolling(2).sum()
    rsi = 100 * gains / moves.where(moves > 0)
    return sr.signal(rsi <= 10, **{SCORE: rsi})


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
