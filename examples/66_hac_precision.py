r"""Estimate uncertainty in mean returns with HAC

How does allowing short-lag dependence change the standard error of the daily mean?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Combine sample autocovariances with Bartlett weights before taking the standard error.

Compare zero, five and ten lags on the same returns. Can adding lags narrow the error bar?

Both nonzero bandwidths are illustrative. HAC addresses certain dependence, not regime change or selection bias.

Theory
------
For an average of n independent daily returns, variance of the average is daily variance
divided by n. Dependence adds cross-day covariance terms. Here the five-lag estimate adds
twice each lag covariance, with a larger weight for nearby pairs, before dividing by n and
taking the square root. Positive persistence can widen the standard error; alternation can
narrow it. All columns attach uncertainty to the same mean, not to the return on the next
trade. Compare \(L\in\{0,5,10\}\) without choosing a bandwidth based on the preferred
error bar. \(L=0\) is the zero-autocovariance benchmark. At lag k there are \(n-k\)
pairs, but each autocovariance is divided by n under this Bartlett convention.
A bandwidth is omitted if its highest lag has no pairs. Having a single pair at
that lag makes the calculation possible, not the inference reliable.
"""

import numpy as np
import lab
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


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
