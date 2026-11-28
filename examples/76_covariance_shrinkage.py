"""Stabilize a covariance matrix by shrinkage

How does shrinking correlations toward zero affect numerical conditioning?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Blend the sample covariance with its diagonal and inspect the ratio of largest to smallest eigenvalue.

Duplicate an asset column and compare the smallest eigenvalue before and after shrinkage.

A better condition number is numerical evidence, not proof of better future allocations.

Theory
------
Blending a sample covariance matrix S with its own diagonal leaves each asset’s variance
unchanged. At 75% shrinkage an off-diagonal covariance retains only a quarter of its sample
value. This can stop two nearly identical historical return series from making a small error
loom large when a matrix is inverted. The condition number compares largest to smallest
eigenvalue; a more stable matrix is not proof that the assumed smaller correlations will
forecast the next crisis better.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + covariance shrinkage",
    "Stabilize a covariance matrix by shrinkage",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    s = q.returns(frame).cov().to_numpy()
    diagonal = np.diag(np.diag(s))
    rows = []
    for a in (0, 0.25, 0.5, 0.75, 1):
        shrunk = (1 - a) * s + a * diagonal
        eig = np.linalg.eigvalsh(shrunk)
        rows.append(
            {
                "Shrinkage %": 100 * a,
                "Condition number": eig[-1] / eig[0] if eig[0] > 0 else np.nan,
                "Smallest daily variance": eig[0],
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
