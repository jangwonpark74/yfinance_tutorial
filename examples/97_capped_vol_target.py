"""Audit a lagged, unlevered volatility target

How closely does a capped exposure rule approach a 10% annual volatility target?

Read the saved adjusted closes for SPY in date order.
Size tomorrow’s holding from a delayed trailing volatility estimate, cap exposure at one and compare realized risk.

Remove the cap in a research copy and count observations that would need leverage.

Zero cash return, no fees and no leverage in the base rule. Trailing volatility cannot guarantee future realized volatility.

Theory
------
If cash earns zero and exposure to SPY is fixed at w for an interval, that interval’s
estimated volatility scales by w. An annualized estimate of 20% calls for half exposure to
target 10%; a 5% estimate would call for double exposure, which this cash-only rule caps at
one. The estimate is delayed before application. A surprise move or a long quiet period at
the cap can therefore leave realized volatility on either side of the target.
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
    if len(w) < 2:
        raise ValueError('need two evaluated returns after volatility warm-up and execution lag')
    benchmark = r.loc[w.index]
    managed = w * benchmark
    rows = []
    for label, ret, exposure, target in [
        ("Buy and hold", benchmark, 1.0, np.nan),
        ("Capped target", managed, w.mean(), 10.0),
    ]:
        rows.append(
            {
                "Policy": label,
                "Realized vol %": 100 * ret.std() * np.sqrt(252),
                "Target %": target,
                "Evaluated returns": len(ret),
                "Mean exposure %": 100 * exposure,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
