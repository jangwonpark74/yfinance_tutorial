"""Estimate uncertainty in mean returns with HAC

How does allowing short-lag dependence change the standard error of the daily mean?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Combine sample autocovariances with Bartlett weights before taking the standard error.

Set L to zero, then ten. Explain the units of the resulting error bars.

Bandwidth five is illustrative. HAC addresses certain dependence, not regime change or selection bias.

Theory
------
For an average of n independent daily returns, variance of the average is daily variance
divided by n. Dependence adds cross-day covariance terms. Here the five-lag estimate adds
twice each lag covariance, with a larger weight for nearby pairs, before dividing by n and
taking the square root. Positive persistence can widen the standard error; alternation can
narrow it. Both columns attach uncertainty to the same mean, not to the return on the next
trade.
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


def explore(frame):
    r = q.returns(frame)
    x = r - r.mean()
    n = len(x)
    L = 5
    long_run = x.pow(2).sum() / n
    for k in range(1, L + 1):
        gamma = (x * x.shift(k)).sum() / n
        long_run = long_run + 2 * (1 - k / (L + 1)) * gamma
    return q.by_asset(
        {
            "IID SE bp": 1e4 * r.std(ddof=0) / np.sqrt(n),
            "HAC SE bp": 1e4 * np.sqrt(long_run.clip(lower=0) / n),
            "Mean bp": 1e4 * r.mean(),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
