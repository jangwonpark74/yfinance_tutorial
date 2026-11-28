"""Decompose portfolio volatility by asset

Which equal-dollar sleeves account for the most portfolio risk?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Multiply each allocation by its marginal volatility and reconcile contributions to total volatility.

Check that risk shares sum to 100%. Can an asset with positive capital have a negative contribution?

Risk shares depend on the estimated covariance and may change sharply in a crisis.

Theory
------
Let Σ be the covariance matrix and w the weights. Portfolio volatility is σ = √(wᵀΣw); (Σw)ᵢ
is holding i’s covariance with the whole portfolio. Its marginal effect on volatility is
(Σw)ᵢ / σ. Multiplying by its weight gives its component, and summing the components recovers
wᵀΣw / σ = σ. The percentage-point contributions therefore sum to volatility, while their
shares sum to 100%. A holding that moves against the portfolio can have a negative
contribution despite positive standalone volatility.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = ("yf.download + euler risk", "Decompose portfolio volatility by asset", 3)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    cov = 252 * r.cov()
    w = pd.Series(1 / len(cov), index=cov.index)
    sigma = np.sqrt(w @ cov @ w)
    if sigma <= 0:
        raise ValueError("portfolio volatility must be positive")
    component = w * (cov @ w) / sigma
    return q.by_asset(
        {
            "Capital %": 100 * w,
            "Risk share %": 100 * component / sigma,
            "Vol contribution pp": 100 * component,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
