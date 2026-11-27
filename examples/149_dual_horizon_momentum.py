"""Require two momentum horizons to agree

Does persistent strength earn enough during the day to justify repeatedly entering and exiting?

Measure 21- and 63-session adjusted returns. Submit the next opening order only when both are positive; stay in cash when either horizon is flat or negative. Consecutive signals incur fresh costs.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Find a stretch of consecutive entries. Sum the fees and compare them with gross P/L; why is this not a buy-and-hold momentum trade?

Momentum on closing prices includes overnight moves, but this ledger earns only intraday changes.
"""

import lab
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + dual horizon momentum",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "21-session return %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    c = b["Adj Close"]
    short = c.pct_change(21, fill_method=None) * 100
    long = c.pct_change(63, fill_method=None) * 100
    return sr.signal(
        (short > 0) & (long > 0), **{SCORE: short, "63-session return %": long}
    )


def explore(frame):
    return sr.replay(frame, decide)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
