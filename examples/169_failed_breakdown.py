r"""Buy a failed breakdown below prior support

Can a new low and a recovery above support be separated from a genuine closing breakdown?

Freeze support at the lowest low of the previous ten sessions. Today must trade strictly below that floor but close back at or above it. Use daily bars, not an assumed intraday entry at support.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --reclaim-case to compare a touch, a closing breakdown, a close exactly at support and a next-open order that expires.

The daily bar does not reveal a feasible fill at the floor or the time spent below it.

Theory
------
Mark the lowest low from the ten sessions before today. That is the floor the rule already knew. To
count as a failed breakdown, today's low must go below it, then today's close must be back at or
above it. Just touching the old low doesn't qualify. The two dollar distances in the output tell you
how far below the floor trading went and where it finished relative to the floor. Daily bars don't
tell you how long it stayed below or whether an order at the floor would have filled.

For today’s low \(L_t\), close \(C_t\), and prior floor
\(F_t=\min(L_{t-10},\ldots,L_{t-1})\), the rule requires both
\[
F_t-L_t>0,\qquad C_t-F_t\ge 0.
\]
The equalities behave differently: a low at the floor does not qualify, but
a close at the floor qualifies after a genuine breach.

In four independent fictional replays, the prior floor is $100. A $100 low
and $101 close is only a touch. A $98 low followed by a $99 close breaks
the floor but does not reclaim it. A $98 low and $100 close does qualify,
with the opening limit fixed at $102. An opening price of $101 fills
in the assumed model; $103 expires the same requested order. Thus a valid
signal can exist without a fill. No policy buys at the intraday low or
makes use of the following open to decide whether the prior close qualified.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + failed breakdown", "SPY rule readings and trade ledger", 3)
SCORE = "Floor breach USD"


def fetch():
    return tr.bars("SPY")


def decide(b):
    floor = b.Low.shift().rolling(10).min()
    breach = floor - b.Low
    reclaim = b.Close - floor
    return sr.signal(
        (breach > 0) & (reclaim >= 0),
        **{SCORE: breach, "Reclaim USD": reclaim, "Prior floor USD": floor},
    )


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def reclaim_case():
    """Hold the prior floor fixed across independent fictional sessions."""
    dates = pd.bdate_range("2025-01-06", periods=12).strftime("%Y-%m-%d")
    rows = []
    for case, low, close, opening in (
        ("Touch only", 100, 101, 101),
        ("Closes below", 98, 99, 101),
        ("Reclaims, fills", 98, 100, 101),
        ("Reclaims, gaps above", 98, 100, 103),
    ):
        bars = pd.DataFrame(
            {
                "Date": dates,
                "Ticker": "DEMO",
                "Open": [101] * 11 + [opening],
                "High": [104] * 12,
                "Low": [100] * 10 + [low, 100],
                "Close": [101] * 10 + [close, 102],
                "Adj Close": [101] * 10 + [close, 102],
                "Volume": 1000,
            }
        )
        ticket = explore(bars).iloc[-1]
        rows.append(
            {
                "Case": case,
                **ticket[
                    [
                        "Prior floor USD",
                        SCORE,
                        "Reclaim USD",
                        "Rule state",
                        "Limit USD",
                        "Open USD",
                        "Requested",
                        "Shares",
                    ]
                ].to_dict(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--reclaim-case"]:
        print(
            "Original synthetic teaching data | prior floor fixed; independent accounts"
        )
        print(reclaim_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
