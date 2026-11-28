"""Solve equal risk budgets with correlated assets

Can four long-only sleeves each supply the same fraction of total portfolio variance?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Use cyclic positive coordinate updates for a log-barrier risk-budget objective, then verify the risk shares.

Double one risk budget and renormalize all budgets. Does that double the requested capital weight?

This is a full-window risk-budget illustration. Singular covariance, unstable correlations and implementation constraints need separate handling.

Theory
------
The risk share assigned to holding i is wᵢ(Σw)ᵢ / (wᵀΣw), not its capital weight. The solver
first finds positive unscaled positions x with xᵢ(Σx)ᵢ equal to the target budget. Scaling
all positions to sum to one multiplies both numerator and denominator of each share by the
same factor squared, so normalization preserves the shares. This is why the test of success
is equal risk shares rather than equal dollars, and why changing one correlation can alter
several allocations.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + equal risk budget",
    "Solve equal risk budgets with correlated assets",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    s = r.cov().to_numpy()
    n = len(s)
    budget = np.full(n, 1 / n)
    x = np.ones(n)
    if np.linalg.eigvalsh(s)[0] <= 0:
        raise ValueError("need a positive definite covariance")
    for _ in range(1000):
        for i in range(n):
            cross = s[i] @ x - s[i, i] * x[i]
            x[i] = (-cross + np.sqrt(cross**2 + 4 * s[i, i] * budget[i])) / (
                2 * s[i, i]
            )
        if np.max(np.abs(x * (s @ x) - budget)) < 1e-9:
            break
    else:
        raise ValueError("risk budget iteration did not converge")
    w = x / x.sum()
    rc = w * (s @ w) / (w @ s @ w)
    return pd.DataFrame(
        {
            "Asset": r.columns,
            "Capital %": 100 * w,
            "Risk share %": 100 * rc,
            "Budget %": 100 * budget,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
