"""Wait for price to return inside the lower band

What changes if a dip buyer waits for evidence of recovery instead of buying the first extreme close?

Build a 20-session lower band at the rolling mean minus two sample standard deviations, including each day’s close. Trigger only when yesterday closed below its own band and today closes back at or above today’s band.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --flat-case. Can four identical $97 closes trigger a re-entry even though the price never rebounds?

A moving band can fall toward price. A re-entry does not necessarily mean the price rose.

Theory
------
**Recalculate the band on each date.** Subtract two rolling standard deviations from the
20-session mean, including that day’s close. Yesterday’s close must lie below yesterday’s
band. Today’s close must reach or exceed today’s band.

A falling band can produce reentry even at an unchanged price. The two-standard-deviation rule
gives no guaranteed coverage for future prices.

Start with 20 fictional closes at $100, then four closes at $97. By the
third $97 close the band is about $97.352, so price is still below it.
On the fourth day the close is unchanged, but the band falls to $96.938.
The rule now signals entry. A rule that also required a higher close would
stay in cash. Run --flat-case to compare both on the same closes.

This separates crossing a moving reference from a price rebound. It says
nothing about whether the next opening order fills or makes money.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + lower band reentry",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Band distance %"


def fetch():
    return tr.bars("SPY")


def lower_band(close):
    window = close.rolling(20)
    return window.mean() - 2 * window.std()


def decide(b):
    c = b["Adj Close"]
    lower = lower_band(c)
    dist = 100 * (c / lower.where(lower > 0) - 1)
    prev = dist.shift()
    return sr.signal(
        (prev < 0) & (dist >= 0), **{SCORE: dist, "Prior distance %": prev}
    )


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def flat_case():
    """Show the band crossing an unchanged close on original teaching data."""
    close = pd.Series([100.0] * 20 + [97.0] * 4)
    state = decide(pd.DataFrame({"Adj Close": close}))["Rule state"]
    change = close.diff()
    return pd.DataFrame(
        {
            "Day at USD 97": range(1, 5),
            "Close USD": close.tail(4).to_numpy(),
            "Close change USD": change.tail(4).to_numpy(),
            "Lower band USD": lower_band(close).tail(4).to_numpy(),
            "Band rule": state.tail(4).to_numpy(),
            "Band and higher close": state.eq("Enter")
            .where(change.gt(0), False)
            .tail(4)
            .to_numpy(),
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--flat-case"]:
        print("Original synthetic teaching data | signal checks only, no execution")
        print(flat_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
