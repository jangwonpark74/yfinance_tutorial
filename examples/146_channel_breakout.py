r"""Buy strength above a prior price channel

When does a trend-following rule buy the move that a contrarian rule might fade?

Use the highest high from the previous 20 sessions as a fixed hurdle. Enter only when today’s ordinary close is strictly above it. The comparison excludes today’s high.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --channel-case. Compare the prior-only channel with an inclusive channel on the same three closing prices.

This is a one-session breakout test, not the original multi-day Turtle system. An overnight jump before entry is not earned.

Theory
------
The channel ceiling is yesterday’s trailing maximum high, not the highest price including
today. Including today would make a strict closing breakout impossible on a valid bar because
the close cannot exceed its own high. An intraday excursion above the old ceiling with a
close back below it also fails. The test asks whether a confirmed breakout carries into the
next open-to-close interval, not whether an investor could have bought the old ceiling before
seeing the close.

For ordinary highs \(H_i\) and close \(C_t\), the intended threshold is
\(U_t=\max(H_{t-20},\ldots,H_{t-1})\). If an implementation omits the
one-bar shift, the threshold instead includes \(H_t\):
\[
C_t\le H_t\le \max(H_{t-19},\ldots,H_t).
\]
The strict close-above test then cannot pass. This is self-inclusion
at the decision close, not a forecast that uses tomorrow's prices.

In the fictional exercise, the earlier ceiling is $100 and today reaches
$105 in each branch. A $99 close fails despite the intraday excursion;
a $100 close is only a tie; and a $103 close confirms. All three fail
the unshifted comparison against $105. The table audits signals only:
it does not assume anyone bought at $100 or earned the move into $103.
"""

import sys

import pandas as pd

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


def channel_case():
    """Vary only the fictional close against the same high and prior history."""
    rows = []
    for case, close in (("Closes below", 99), ("Closes at ceiling", 100), ("Closes above", 103)):
        bars = pd.DataFrame({"High": [100] * 20 + [105], "Close": [98] * 20 + [close]})
        signal = decide(bars).iloc[-1]
        unshifted = bars.High.rolling(20).max().iloc[-1]
        rows.append((case, bars.High.iloc[-1], close, signal["Prior ceiling USD"],
                     unshifted, signal["Rule state"], close > unshifted))
    return pd.DataFrame(rows, columns=["Case", "Today's high USD", "Today's close USD",
                                      "Prior ceiling USD", "Inclusive ceiling USD",
                                      "Prior-only rule", "Inclusive strict pass"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--channel-case"]:
        print("Original synthetic teaching data | signal checks only, no modeled fills")
        print(channel_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
