"""Audit a lagged, unlevered volatility target

How closely does a capped exposure rule approach a 10% annual volatility target?

Read the saved adjusted closes for SPY in date order.
Size tomorrow’s holding from a delayed trailing volatility estimate, cap exposure at one and compare realized risk.

Remove the cap in a research copy and count observations that would need leverage.

Zero cash return, no fees and no leverage in the base rule. Trailing volatility cannot guarantee future realized volatility.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + capped vol target",
    "Audit a lagged, unlevered volatility target",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    r = q.returns(frame)["SPY"]
    vol = r.rolling(21).std() * np.sqrt(252)
    risk = vol.shift(2)
    w = (0.10 / risk.where(risk > 0)).clip(upper=1)
    w = w.loc[risk.notna()].fillna(1.0)
    benchmark = r.loc[w.index]
    managed = w * benchmark
    rows = []
    for label, ret, exposure in [
        ("Buy and hold", benchmark, 1.0),
        ("Capped target", managed, w.mean()),
    ]:
        rows.append(
            {
                "Policy": label,
                "Realized vol %": 100 * ret.std() * np.sqrt(252),
                "Target %": 10.0,
                "Mean exposure %": 100 * exposure,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
