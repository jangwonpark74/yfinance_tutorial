r"""Allocate by inverse standalone volatility

How does inverse volatility redistribute a fixed capital budget?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Invert and normalize each standalone volatility. Compare both capital weights and covariance-based risk shares with an equal-dollar mix.

Make two equal-volatility sleeves move together and a third uncorrelated with them. Check whether one-third capital still gives one-third risk.

Full-window calibration is retrospective. The weights are not an out-of-sample performance result.

Theory
------
If one fund swings twice as much as another, holding half as many dollars of it offsets that
difference when each is viewed alone. With annual volatilities of 10% and 20%, inverse-volatility
weights put two thirds of the money in the quieter fund and one third in the other. Each weight
times its own volatility is then the same. Using daily instead of annual volatility changes neither
weight if both use the same conversion.

That rule ignores which holdings swing together. In a larger portfolio two nearly identical funds
can dominate the risk even when every position has the same weight-times-volatility. To see what
each contributed, use the portfolio relationships, not just the separate volatilities.

For either mix, the share of portfolio variance assigned to asset i is \(\frac{w_i(\Sigma
w)_i}{w^{\mathsf T}\Sigma w}\). These are also the shares of Euler volatility contributions. With
three equal-volatility sleeves, two of which move identically while the third is uncorrelated, equal
capital gives 40%, 40% and 20% of portfolio risk. If variance is zero, risk shares are undefined
even though the capital weights still exist.

Run python examples/73_inverse_vol_weights.py --duplicate-case. Start with
uncorrelated fictional exposures A and B, each at 10% annual volatility.
Then add a ticker that exactly copies A without changing either exposure.
Recomputing inverse volatility by ticker raises the A group's capital share
from 50% to 66.67%, its variance share from 50% to 80%, and portfolio
volatility from 7.071% to 7.454%.

For an A-group weight \(p=w_A+w_{\mathrm{copy}}\), portfolio return is
\(p\,r_A+(1-p)r_B\). Keeping \(p=0.5\) by splitting A's original weight
25/25 across the copies preserves the original return in every period and
restores the original risk. This is a control for a known exact copy, not
a rule for grouping funds on sample correlation alone.
"""

import sys

import lab
import numpy as np
import pandas as pd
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


def duplicate_case():
    """Change ticker representation without adding an economic exposure."""
    names = ["A", "A copy", "B"]
    full = pd.DataFrame(
        0.01 * np.array([[1, 1, 0], [1, 1, 0], [0, 0, 1]]),
        index=names,
        columns=names,
    )
    original = full.loc[["A", "B"], ["A", "B"]]

    def inv_vol(cov):
        return compare(cov).set_index("Asset")["Inverse vol %"] / 100

    rows = []
    for label, cov, weights in (
        ("Original inverse vol", original, inv_vol(original)),
        ("Copy added, inverse vol", full, inv_vol(full)),
        ("Copy added, fixed A group", full, pd.Series([0.25, 0.25, 0.50], index=names)),
    ):
        group = [name for name in ("A", "A copy") if name in weights.index]
        rows.append(
            (
                label,
                len(weights),
                100 * weights.loc[group].sum(),
                risk_share(cov, weights).loc[group].sum(),
                100 * np.sqrt(weights @ cov @ weights),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Tickers",
            "A group capital %",
            "A group variance share %",
            "Portfolio vol %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--duplicate-case"]:
        print(
            "Original synthetic data: B is uncorrelated with A, and A copy exactly duplicates A."
        )
        print(duplicate_case().to_string(index=False, float_format="{:.6f}".format))
    else:
        lab.run(__file__, fetch, explore)
