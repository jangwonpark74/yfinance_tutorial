r"""Decompose portfolio volatility by asset

Which equal-dollar sleeves account for the most portfolio risk?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Reconcile volatility contributions. Then shift one percentage point to each sleeve in turn, funded by proportional cuts to the other sleeves.

Compare the first-order and exact changes from an extra percentage point of weight. Do they answer the same question as the current risk share?

Risk shares depend on the estimated covariance and may change sharply in a crisis.

Theory
------
Which holding accounts for the portfolio's ups and downs? A holding that swings widely on its own
can reduce total risk if it tends to rise when the rest falls. To allocate today's volatility, look
at each holding's size and how it moves with the whole account.

Write \(w\) for the capital weights and \(\Sigma\) for the table of covariances, which measures how
pairs of returns move together. Portfolio volatility is \(\sigma=\sqrt{w^{\mathsf T}\Sigma w}\). For
positive portfolio volatility, \(\frac{(\Sigma w)_i}{\sigma}\) is the sensitivity to a small
increase in holding i before deciding how to fund it. Multiply by the holding's weight to get its
contribution. The contributions add to \(\frac{w^{\mathsf T}\Sigma w}{\sigma}=\sigma\); dividing
each by volatility gives shares that add to 100%.

A contribution measures existing exposure. A funded weight shift is different: a
one-percentage-point increase in one sleeve requires reducing all others by one percentage point in
total. Use the marginal volatility of the growing sleeve minus the weight-averaged marginal
volatility of the funding sleeves for a first-order estimate. Recompute portfolio volatility at the
new weights for the exact change at the same covariance. Neither calculation predicts future
covariance, transaction costs or trading outcomes. Check that the covariance matrix is symmetric and
cannot imply negative variance for any portfolio. Two different values for the same asset pair can
leave the risk shares summing neatly while giving the wrong sign for a funded shift.

Run python examples/87_euler_risk.py --funded-case for two fictional sleeves.
Each has 20% annual volatility and their correlation is −0.99. From 49.7% A
and 50.3% B, A has a negative risk share (−9.57%). Buying one percentage
point of A, funded by B, has a first-order estimate of −0.03365 volatility
points but an exact change of +0.02226 points at the same covariance.

The first 0.3 points of buying takes A to 50%, the minimum-risk weight.
At a 0.6-point purchase, risk is back where it started. The full one-point
purchase goes beyond both. For a funded weight change \(d\), the exact
variance change is \(2d^{\mathsf T}\Sigma w+d^{\mathsf T}\Sigma d\).
Here the positive quadratic term outweighs the negative linear term. Check
the actual order size by recomputing volatility, even if the current risk
contribution is negative.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download + euler risk", "Decompose portfolio volatility by asset", 3)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def decompose(cov, w):
    if (
        w.empty
        or not w.index.is_unique
        or not cov.index.is_unique
        or not cov.columns.is_unique
        or set(cov.index) != set(w.index)
        or set(cov.columns) != set(w.index)
    ):
        raise ValueError("need matching unique covariance and weight labels")
    cov = cov.loc[w.index, w.index]
    matrix = cov.to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(matrix).all():
        raise ValueError("need a finite covariance matrix")
    scale = np.abs(matrix).max()
    if scale > 0:
        scaled = matrix / scale
        tolerance = 16 * np.finfo(float).eps
        if not np.allclose(scaled, scaled.T, atol=tolerance, rtol=0):
            raise ValueError("need a symmetric covariance matrix")
        if np.linalg.eigvalsh((scaled + scaled.T) / 2)[0] < -tolerance:
            raise ValueError("need a positive semidefinite covariance matrix")
        if not np.array_equal(matrix, matrix.T):
            cov = (cov / 2) + (
                cov.T / 2
            )  # Reconcile roundoff before computing marginals.
    variance = w @ cov @ w
    if not np.isfinite(variance) or variance <= 0:
        raise ValueError("portfolio volatility must be positive and finite")
    sigma = np.sqrt(variance)
    marginal = (cov @ w) / sigma
    component = w * marginal
    approximation = pd.Series(np.nan, index=w.index)
    exact = approximation.copy()
    shift = 0.01
    for asset in w.index:
        others = w.drop(asset)
        if others.sum() < shift:
            continue
        change = -shift * w / others.sum()
        change.loc[asset] = shift
        shifted = w + change
        approximation.loc[asset] = 100 * (marginal @ change)
        exact.loc[asset] = 100 * (np.sqrt(shifted @ cov @ shifted) - sigma)
    return q.by_asset(
        {
            "Capital %": 100 * w,
            "Risk share %": 100 * component / sigma,
            "Vol contribution pp": 100 * component,
            "Portfolio vol %": 100 * sigma,
            "Funded shift estimate pp": approximation,
            "Funded shift exact pp": exact,
        }
    )


def explore(frame):
    r = q.returns(frame)
    cov = 252 * r.cov()
    w = pd.Series(1 / len(cov), index=cov.index)
    return decompose(cov, w)


def funded_case():
    """Same fictional annual covariance for every point along the funded trade."""
    w = pd.Series({"A": 0.497, "B": 0.503})
    cov = pd.DataFrame(
        [[0.04, -0.0396], [-0.0396, 0.04]], index=w.index, columns=w.index
    )
    rows = []
    for step_pp in (0.0, 0.3, 0.6, 1.0):
        weights = w + pd.Series({"A": step_pp / 100, "B": -step_pp / 100})
        rows.append(
            (step_pp, 100 * weights["A"], 100 * np.sqrt(weights @ cov @ weights))
        )
    path = pd.DataFrame(
        rows, columns=["A purchase pp", "A capital %", "Portfolio vol %"]
    )
    return decompose(cov, w), path


if __name__ == "__main__":
    if sys.argv[1:] == ["--funded-case"]:
        exposure, path = funded_case()
        print(
            "Original synthetic data: annual covariance kept fixed; no transaction costs."
        )
        print(exposure.to_string(index=False, float_format="{:.6f}".format))
        print()
        print(path.to_string(index=False, float_format="{:.6f}".format))
    else:
        lab.run(__file__, fetch, explore)
