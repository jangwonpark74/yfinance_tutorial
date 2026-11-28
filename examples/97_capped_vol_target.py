"""Audit a lagged, unlevered volatility target

How closely does a capped exposure rule approach a 10% annual volatility target?

Read the saved adjusted closes for SPY in date order.
Size each holding from a delayed trailing volatility estimate. Compare the risk estimated at sizing time with risk actually realized.

Drive the price path nearly flat. Which periods would need leverage, and how does a zero-volatility estimate differ?

Zero cash return, no fees and no leverage in the base rule. Trailing volatility cannot guarantee future realized volatility.

Theory
------
If cash earns zero and exposure to SPY is fixed at w for an interval, that interval’s
estimated volatility scales by w. An annualized estimate of 20% calls for half exposure to
target 10%; a 5% estimate would call for double exposure, which this cash-only rule caps at
one. The estimate is delayed before application. A surprise move or a long quiet period at
the cap can therefore leave realized volatility on either side of the target.
Estimated post-sizing volatility is exposure times the delayed asset estimate,
not the standard deviation of the realized strategy returns. Count strictly
positive estimates below target as leverage-needed days. A zero estimate is
reported separately: no finite exposure reaches a positive target in that model;
this classroom policy holds 100% SPY as its explicit fallback, not a risk guarantee.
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


TARGET = 0.10


def sizing(returns):
    """Map each earned return to a risk estimate ending two observed closes earlier."""
    risk = (returns.rolling(21).std() * np.sqrt(252)).shift(2).dropna()
    weight = (TARGET / risk.where(risk > 0)).clip(upper=1).fillna(1.0)
    return pd.DataFrame({
        "Asset estimate": risk,
        "Exposure": weight,
        "Managed estimate": risk * weight,
        "Leverage needed": risk.gt(0) & risk.lt(TARGET),
        "Zero estimate": risk.eq(0),
    })


def explore(frame):
    r = q.returns(frame)["SPY"]
    audit = sizing(r)
    w = audit["Exposure"]
    if len(w) < 2:
        raise ValueError('need two evaluated returns after volatility warm-up and execution lag')
    benchmark = r.loc[w.index]
    managed = w * benchmark
    rows = []
    for label, ret, exposure, target in [
        ("Buy and hold", benchmark, 1.0, np.nan),
        ("Capped target", managed, w.mean(), 100 * TARGET),
    ]:
        rows.append(
            {
                "Policy": label,
                "Realized vol %": 100 * ret.std() * np.sqrt(252),
                "Target %": target,
                "Evaluated returns": len(ret),
                "Mean exposure %": 100 * exposure,
                "Mean sizing estimate %": 100 * (
                    audit["Asset estimate"] if label == "Buy and hold" else audit["Managed estimate"]
                ).mean(),
                "Leverage-needed days": pd.NA if label == "Buy and hold" else int(audit["Leverage needed"].sum()),
                "Zero-estimate days": pd.NA if label == "Buy and hold" else int(audit["Zero estimate"].sum()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
