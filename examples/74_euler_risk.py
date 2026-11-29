r"""Decompose portfolio volatility by asset

Which equal-dollar sleeves account for the most portfolio risk?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Reconcile volatility contributions. Then shift one percentage point to each sleeve in turn, funded by proportional cuts to the other sleeves.

Compare the first-order and exact changes from an extra percentage point of weight. Do they answer the same question as the current risk share?

Risk shares depend on the estimated covariance and may change sharply in a crisis.

Theory
------
Let \(\Sigma\) be the covariance matrix and \(w\) the weights. Portfolio volatility is \(\sigma=\sqrt{w^{\mathsf T}\Sigma w}\); \((\Sigma w)_i\)
is holding i’s covariance with the whole portfolio. Its marginal effect on volatility is
\(\frac{(\Sigma w)_i}{\sigma}\). Multiplying by its weight gives its component, and summing the components recovers
\(\frac{w^{\mathsf T}\Sigma w}{\sigma}=\sigma\). The percentage-point contributions therefore sum to volatility, while their
shares sum to 100%. A holding that moves against the portfolio can have a negative
contribution despite positive standalone volatility.
A contribution measures existing exposure. A funded weight shift is different:
a one-percentage-point increase in one sleeve requires reducing all others by
one percentage point in total. Use the marginal volatility of the growing
sleeve minus the weight-averaged marginal volatility of the funding sleeves
for a first-order estimate. Recompute portfolio volatility at the new weights
for the exact change at the same covariance. Neither calculation predicts
future covariance, transaction costs or trading outcomes.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = ("yf.download + euler risk", "Decompose portfolio volatility by asset", 3)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def decompose(cov, w):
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


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
