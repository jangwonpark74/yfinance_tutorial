r"""Require two momentum horizons to agree

Does persistent strength earn enough during the day to justify repeatedly entering and exiting?

Measure 21- and 63-session adjusted returns. Submit the next opening order only when both are positive; stay in cash when either horizon is flat or negative. Consecutive signals incur fresh costs.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --horizon-case to compare the overlapping 21- and 63-session signals with the separate earlier 42-session segment.

Momentum on closing prices includes overnight moves, but this ledger earns only intraday changes.

Theory
------
Are two positive momentum readings two pieces of independent evidence? Not here. The past 63
sessions include all of the past 21. The longer growth factor equals the growth factor over the
earlier 42 sessions times the factor over the latest 21. A strong recent rally can lift both
readings above zero even if prices fell during the earlier stretch. The rule requires two positive
endpoint returns, not 63 days of uninterrupted gains. Neither past gain can be earned by the order
placed for the next open.

Writing \(R_{42,\mathrm{early}}\) for the adjusted return from session
\(t-63\) to \(t-21\), and \(R_{21}\) for the return from \(t-21\) to \(t\),
the endpoint identity is
\[
1+R_{63}=(1+R_{42,\mathrm{early}})(1+R_{21}).
\]
A 10% earlier loss and a 20% recent gain compound to +8%, so the
overlapping rule approves even though the earlier segment fell. A 20%
earlier loss and a 20% recent gain leave −4%, so the same recent gain
does not pass. A move from 100 to 80 then back to 100 leaves the long
horizon exactly flat, which is also not an entry. Read the earlier
42-session return to diagnose overlap; requiring it to be positive
would define a different strategy. These are fictional signal decisions,
not realized trade returns.
"""

import sys

import lab
import pandas as pd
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


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def horizon_case():
    """Use the same rule on invented paths with explicit endpoint prices."""
    rows = []
    for name, middle, latest in (
        ("Recent gain overcomes loss", 90, 108),
        ("Same recent gain falls short", 80, 96),
        ("Exactly flat long horizon", 80, 100),
    ):
        prices = pd.Series([100] * 42 + [middle] * 21 + [latest])
        signal = decide(pd.DataFrame({"Adj Close": prices})).iloc[-1]
        early = 100 * (middle / 100 - 1)
        rows.append(
            (
                name,
                early,
                signal[SCORE],
                signal["63-session return %"],
                signal["Rule state"],
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Earlier 42-session return %",
            SCORE,
            "63-session return %",
            "Rule state",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--horizon-case"]:
        print(
            "Original synthetic teaching data | overlapping versus disjoint horizon returns"
        )
        print(horizon_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
