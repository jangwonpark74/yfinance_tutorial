r"""Read a return autocorrelation profile

Do the direction and size of past SPY moves show the same serial pattern?

Read the saved adjusted closes for SPY in date order.
Correlate lagged signed returns and lagged absolute returns on exactly the same pairs.

Compare the profile for returns and absolute returns. Which pattern survives?

Scanning many lags increases the chance of finding an apparently interesting coefficient.

Theory
------
Does a return resemble an earlier one? At lag one, pair today's return with yesterday's. At lag two,
look two observations back. Larger lags leave fewer pairs because the early dates have no partner.
Positive correlation means returns above their average tend to be paired with earlier returns above
their average, and likewise for below-average returns. It doesn't count how often the market rose
twice in a row. Looking at many lags makes a striking result by chance more likely.

Taking absolute values ignores direction. Positive magnitude correlation means large
moves tend to be paired with large moves and small with small at that lag. The signs
can alternate even while magnitudes cluster. Blank a correlation with fewer than
three pairs or a constant side: with just two nonconstant pairs Pearson correlation
is always +1 or −1. Three pairs is a display rule, not enough evidence for a signal.

**Worked case: same magnitude clustering, opposite signed correlation.** Run `--sign-case` to
compare 16 synthetic sessions. Absolute returns are 1%, 4%, 1%, then 4%, in four-session
blocks. One path has eight gains followed by eight losses; the other alternates gains
and losses. Both contain four of each signed return: +1%, −1%, +4%, and −4%. Only
the ordering changes.

\[
\rho_1(r)=\operatorname{Corr}(r_2,\ldots,r_n\,;\,r_1,\ldots,r_{n-1}),
\qquad
\rho_1(\lvert r\rvert)=\operatorname{Corr}(\lvert r_2\rvert,\ldots,\lvert r_n\rvert\,;\,
                                           \lvert r_1\rvert,\ldots,\lvert r_{n-1}\rvert).
\]

Using the same 15 session pairs, magnitude correlation is +0.607 in both paths,
while signed correlation flips from +0.839 to −0.898. A risk model can learn from
clustering in move size without learning whether to buy or sell. These patterns
were constructed, not estimated as evidence of a tradable signal.
"""

import sys

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + serial dependence",
    "Read a return autocorrelation profile",
    3,
)


def fetch():
    return q.adjusted("SPY")


def paired_correlation(left, right):
    if len(left) < 3 or left.nunique() < 2 or right.nunique() < 2:
        return float("nan")
    return left.corr(right)


def correlation_profile(r, lags):
    rows = []
    for lag in lags:
        pairs = pd.concat({"Current": r, "Prior": r.shift(lag)}, axis=1).dropna()
        current, prior = pairs["Current"], pairs["Prior"]
        rows.append(
            {
                "Lag": lag,
                "Pairs": len(pairs),
                "Correlation": paired_correlation(current, prior),
                "Absolute return correlation": paired_correlation(
                    current.abs(), prior.abs()
                ),
            }
        )
    return pd.DataFrame(rows)


def explore(frame):
    return correlation_profile(q.returns(frame)["SPY"], (1, 2, 5, 10))


def sign_case():
    magnitude = pd.Series([0.01] * 4 + [0.04] * 4 + [0.01] * 4 + [0.04] * 4)
    paths = {
        "Signs in blocks": magnitude * ([1] * 8 + [-1] * 8),
        "Signs alternate": magnitude * ([1, -1] * 8),
    }
    return pd.concat(
        [correlation_profile(r, (1,)).assign(Path=name) for name, r in paths.items()],
        ignore_index=True,
    )[["Path", "Lag", "Pairs", "Correlation", "Absolute return correlation"]]


if __name__ == "__main__":
    if sys.argv[1:] == ["--sign-case"]:
        print(
            "Original synthetic data: same absolute returns and signed distribution, different sign order."
        )
        print(
            sign_case().to_string(
                index=False, float_format=lambda value: f"{value:+.3f}"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
