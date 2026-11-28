"""Solve equal risk budgets with correlated assets

Can four long-only sleeves each supply the same fraction of total portfolio variance?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Use cyclic positive coordinate updates for a log-barrier risk-budget objective, then verify the risk shares.

Double the first asset’s relative risk budget and renormalize all budgets. Compare its capital change.

This is a full-window risk-budget illustration. Singular covariance, unstable correlations and implementation constraints need separate handling.

Theory
------
The risk share assigned to holding i is wᵢ(Σw)ᵢ / (wᵀΣw), not its capital weight. The solver
first finds positive unscaled positions x with xᵢ(Σx)ᵢ equal to the target budget. Scaling
all positions to sum to one multiplies both numerator and denominator of each share by the
same factor squared, so normalization preserves the shares. This is why the test of success
is equal risk shares rather than equal dollars, and why changing one correlation can alter
several allocations.

The tilt doubles one unnormalized budget, not the resulting risk share. With four assets,
equal targets of 25% become 40% for the first asset and 20% for each other asset.
Both runs use the same covariance matrix. The capital change measures the solver’s
response to the altered targets, not a forecast or a trade recommendation.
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


def solve(s, budget):
    if not np.isfinite(s).all() or np.linalg.eigvalsh(s)[0] <= 0:
        raise ValueError("need a finite positive definite covariance")
    if (budget.shape != (len(s),) or not np.isfinite(budget).all()
            or np.any(budget <= 0) or not np.isclose(budget.sum(), 1)):
        raise ValueError("need positive normalized budgets for each asset")
    n = len(s)
    x = np.ones(n)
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
    return w, rc


def explore(frame):
    r = q.returns(frame)
    if len(r.columns) < 2:
        raise ValueError("the tilt comparison requires at least two assets")
    s = r.cov().to_numpy()
    budget = np.full(len(s), 1 / len(s))
    tilted_budget = np.ones(len(s))
    tilted_budget[0] = 2
    tilted_budget /= tilted_budget.sum()
    w, rc = solve(s, budget)
    tilted_w, tilted_rc = solve(s, tilted_budget)
    return pd.DataFrame(
        {
            "Asset": r.columns,
            "Capital %": 100 * w,
            "Risk share %": 100 * rc,
            "Budget %": 100 * budget,
            "Tilted budget %": 100 * tilted_budget,
            "Tilted risk share %": 100 * tilted_rc,
            "Tilted capital %": 100 * tilted_w,
            "Capital change pp": 100 * (tilted_w - w),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
