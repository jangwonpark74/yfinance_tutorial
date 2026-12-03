r"""Buy a dip below the recent mean

How far below its recent average must SPY close before this rule takes the other side?

Compute the mean and sample standard deviation of the preceding 20 adjusted closes, excluding today. Express today’s distance in those units. Enter at a z-score of −1.5 or lower.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --window-case to see the same close qualify with a prior window but not with a window that includes it. Then find the first qualifying close in the replay and check the next open.

A low z-score describes an unusual price, not a probability that it will bounce. A persistent selloff can keep generating losing signals.

Theory
------
Is a $3 fall a big discount or an ordinary fluctuation? That depends on the recent level and spread
of prices. If the previous 20 adjusted closes averaged $100 with a standard deviation of $2, today's
$97 close sits 1.5 standard deviations below that mean and qualifies. This z-score measures a price
level, not a one-day return. The same $3 gap can fail the rule in a noisier period.

Think of the average as a ruler for recent prices, not a claim about fair value. The test is whether
a rebound is still available after the next open, not whether price will eventually revisit the
average.

In the fictional tape, the previous 20 closes alternate between $98 and $102.
Today's $96.90 close scores about −1.511 against that earlier window and
qualifies. Put today's close into the window and drop the oldest $98 close:
the mean falls from $100 to $99.945, the sample standard deviation rises, and
the same close scores about −1.435. That does not qualify.

The rule uses \(z_t=(C_t-\bar C_{t-20:t-1})/s_{t-20:t-1}\), with a
sample standard deviation on those 20 closes. Both comparisons are possible
at today's close, so the inclusive window isn't look-ahead. It asks a different
question because today's observation helps set its own reference. The case
shows a signal decision, not an order or fill.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + mean reversion zscore",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Price z"


def fetch():
    return tr.bars("SPY")


ENTRY_Z = -1.5


def standardize(close, reference):
    mean, sd = reference.mean(), reference.std()
    return (close - mean) / sd.where(sd > 0), mean, sd


def decide(b):
    c = b["Adj Close"]
    z, mean, sd = standardize(c, c.shift().rolling(20))
    return sr.signal(
        z <= ENTRY_Z,
        **{SCORE: z, "Adjusted close": c, "Prior mean": mean, "Prior SD": sd},
    )


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def window_case():
    """Score one original fictional close against both 20-row references."""
    close = pd.Series([98.0, 102.0] * 10 + [96.9])
    prior = decide(pd.DataFrame({"Adj Close": close})).iloc[-1]
    z, mean, sd = standardize(close, close.rolling(20))
    return pd.DataFrame(
        [
            (
                "Prior 20 closes",
                prior["Prior mean"],
                prior["Prior SD"],
                prior[SCORE],
                prior["Rule state"],
            ),
            (
                "Include today's close",
                mean.iloc[-1],
                sd.iloc[-1],
                z.iloc[-1],
                "Enter" if z.iloc[-1] <= ENTRY_Z else "Cash",
            ),
        ],
        columns=["Reference", "Mean USD", "Sample SD USD", SCORE, "Signal"],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--window-case"]:
        print(
            "Original synthetic teaching data | same $96.90 close | entry at z <= -1.5"
        )
        print(window_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
