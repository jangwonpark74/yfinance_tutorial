r"""Estimate uncertainty in mean returns with HAC

How does allowing short-lag dependence change the standard error of the daily mean?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Combine sample autocovariances with Bartlett weights before taking the standard error.

Run --ordering-case: can two sets of the same daily gains and losses give different error bars? Then compare zero, five and ten lags in the saved sample.

Both nonzero bandwidths are illustrative. HAC addresses certain dependence, not regime change or selection bias.

Theory
------
An average based on a streak of similar days can be less precise than one based on independent days.
The standard error measures uncertainty about that average, not the likely size of tomorrow's move.
For independent returns with common variance, divide daily variance by the number of days and take
the square root.

The five-lag calculation also counts how returns move together up to five observations apart, giving
nearer pairs more weight. Positive persistence can widen the error bar; alternation can narrow it.
The average itself stays the same in each column.

Compare \(L\in\{0,5,10\}\) without choosing a bandwidth based on the preferred error bar. \(L=0\) is
the zero-autocovariance benchmark. At lag k there are \(n-k\) pairs, but each autocovariance is
divided by n under this Bartlett convention. A bandwidth is omitted if its highest lag has no pairs.
Having a single pair at that lag makes the calculation possible, not the inference reliable.

**Worked case: same returns, different order.** Each path has six +1% days
and six −1% days, so both have a zero mean and the same zero-lag standard
error of 28.87 basis points. Put all gains before all losses and the
one-lag HAC estimate rises to 38.19 basis points. Alternate gains and losses
and it drops to 8.33. What changed is the order of the returns, not the
average or the spread of the individual days. These short synthetic paths
demonstrate the calculation, not reliable confidence intervals.

For \(x_t=r_t-\bar r\), the code uses the same denominator \(n\) at every lag:
\[
\widehat\gamma_k=\frac{1}{n}\sum_{t=k+1}^{n}x_t x_{t-k},\qquad
\widehat{\operatorname{SE}}_L(\bar r)=
\sqrt{\frac{\widehat\gamma_0+
  2\sum_{k=1}^{L}(1-k/(L+1))\widehat\gamma_k}{n}}.
\]
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + hac precision",
    "Estimate uncertainty in mean returns with HAC",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def mean_se(centered, max_lag):
    n = len(centered)
    long_run = centered.pow(2).sum() / n
    if max_lag >= n:
        return long_run * np.nan
    for k in range(1, max_lag + 1):
        gamma = (centered * centered.shift(k)).sum() / n
        long_run = long_run + 2 * (1 - k / (max_lag + 1)) * gamma
    return 1e4 * np.sqrt(long_run.clip(lower=0) / n)


def explore(frame):
    r = q.returns(frame)
    mean = r.mean()
    x = r - mean
    return q.by_asset(
        {
            "IID SE bp": mean_se(x, 0),
            "HAC SE bp": mean_se(x, 5),
            "Mean bp": 1e4 * mean,
            "HAC 10-lag SE bp": mean_se(x, 10),
            "Lag 5 pairs": max(len(r) - 5, 0),
            "Lag 10 pairs": max(len(r) - 10, 0),
        }
    )


def ordering_case():
    """Hold the distribution and sample length fixed; change the order."""
    moves = pd.DataFrame(
        {
            "Gains then losses": [0.01] * 6 + [-0.01] * 6,
            "Alternating signs": [0.01, -0.01] * 6,
        }
    )
    mean = moves.mean()
    centered = moves - mean
    return (
        pd.DataFrame(
            {
                "Mean bp": 1e4 * mean,
                "IID SE bp": mean_se(centered, 0),
                "HAC 1-lag SE bp": mean_se(centered, 1),
            }
        )
        .rename_axis("Synthetic path")
        .reset_index()
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--ordering-case"]:
        print("Original synthetic returns: change the order, not the gains and losses.")
        print(ordering_case().to_string(index=False, float_format="{:z.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
