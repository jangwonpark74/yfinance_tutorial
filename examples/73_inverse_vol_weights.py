r"""Allocate by inverse standalone volatility

How does inverse volatility redistribute a fixed capital budget?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Invert and normalize each standalone volatility. Compare both capital weights and covariance-based risk shares with an equal-dollar mix.

Make two equal-volatility sleeves move together and a third uncorrelated with them. Check whether one-third capital still gives one-third risk.

Full-window calibration is retrospective. The weights are not an out-of-sample performance result.

Theory
------
Set each weight proportional to one divided by the asset’s volatility, then normalize so the
weights sum to one. In a two-asset example with annual volatilities of 10% and 20%, this
gives two thirds to the first and one third to the second: each weight times its own
volatility is the same. With several assets that does not generally equalize contributions to
total portfolio risk, because those also depend on correlations. Annualizing every input by
the same factor does not change the weights.
For either mix, the share of portfolio variance assigned to asset i is
\(\frac{w_i(\Sigma w)_i}{w^{\mathsf T}\Sigma w}\). These are also the shares of
Euler volatility contributions. With three equal-volatility sleeves, two of
which move identically while the third is uncorrelated, equal capital gives
40%, 40% and 20% of portfolio risk. If variance is zero, risk shares are
undefined even though the capital weights still exist.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + inverse vol weights",
    "Allocate by inverse standalone volatility",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def risk_share(covariance, weights):
    component = weights * (covariance @ weights)
    total = component.sum()
    return 100 * component / total if total > 0 else component * np.nan


def compare(covariance):
    vol = pd.Series(np.sqrt(np.diag(covariance)), index=covariance.index)
    if not (vol.gt(0) & np.isfinite(vol)).all():
        raise ValueError("inverse volatility needs positive finite standalone risk")
    inv = 1 / vol
    w = inv / inv.sum()
    equal = pd.Series(1 / len(w), index=w.index)
    return q.by_asset(
        {
            "Equal weight %": 100 * equal,
            "Inverse vol %": 100 * w,
            "Annual vol %": 100 * vol,
            "Equal-dollar risk share %": risk_share(covariance, equal),
            "Inverse-vol risk share %": risk_share(covariance, w),
        }
    )


def explore(frame):
    return compare(252 * q.returns(frame).cov())


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
