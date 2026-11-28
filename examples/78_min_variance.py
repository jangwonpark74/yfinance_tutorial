"""Solve a two-asset minimum-variance allocation

When does a long-only minimum-variance solution land on a boundary?

Read the saved adjusted closes for SPY, TLT in date order.
Solve the quadratic variance objective analytically, then project the stock weight onto the feasible interval.

Use two identical series. Why should the code report no unique solution rather than invent weights?

The unconstrained solution can short or lever; it is a comparison, not a suggested allocation.

Theory
------
If w is the stock weight, portfolio variance is w²a + (1 − w)²b + 2w(1 − w)c, where a and b
are stock and bond variances and c is their covariance. Setting the slope to zero gives w =
(b − c) / (a + b − 2c). The denominator is the variance of the return difference: if the two
returns move identically there is no curvature to identify a unique optimum. On a curved
two-asset problem the long-only solution is the nearest feasible weight to that unconstrained
minimum.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + min variance",
    "Solve a two-asset minimum-variance allocation",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    r = q.returns(frame)[["SPY", "TLT"]]
    s = r.cov()
    a, b, c = s.loc["SPY", "SPY"], s.loc["TLT", "TLT"], s.loc["SPY", "TLT"]
    denom = a + b - 2 * c
    if denom <= 1e-15:
        raise ValueError("no identifiable variance curvature")
    w = (b - c) / denom
    rows = []
    for label, x in [
        ("Equal", 0.5),
        ("Unconstrained", w),
        ("Long only", np.clip(w, 0, 1)),
    ]:
        v = np.array([x, 1 - x])
        rows.append(
            {
                "Model": label,
                "SPY %": 100 * x,
                "TLT %": 100 * (1 - x),
                "Vol %": 100 * np.sqrt(252 * (v @ s.to_numpy() @ v)),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
