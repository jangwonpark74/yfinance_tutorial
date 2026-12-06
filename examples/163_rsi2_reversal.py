r"""Buy a two-session RSI washout

How does a two-day oscillator distinguish a sharp loss from a small gain after a down day?

Use simple two-session sums of upward and downward adjusted-close changes. RSI is 100 times gains divided by total absolute movement; enter at 10 or lower. This is simple-window RSI, not Wilder smoothing.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a zero-RSI day and calculate both changes. Then find a day when the RSI is low despite one positive close.

A flat two-day window has no defined ratio. The replay marks it unavailable rather than reading zero as oversold.

Theory
------
Look at the last two changes in adjusted closing price. Of all the dollars moved, how much was
upward? A $9 fall followed by a $1 rise gives \(100\times\frac{1}{9+1}=10\). That meets the rule's
cutoff of 10 or less, even though the latest close rose. With two flat changes there's no movement
to divide by, so there is no reading. This version of the relative strength index (RSI) uses just
those two changes: an old move drops out entirely, unlike a smoothed RSI.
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
