"""Stabilize a covariance matrix by shrinkage

How does shrinking correlations toward zero affect numerical conditioning?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Blend the sample covariance with its diagonal and inspect the ratio of largest to smallest eigenvalue.

Duplicate an asset column and compare the smallest eigenvalue before and after shrinkage.
Compare the two illustrative holdouts. Which estimate gives lower subsequent volatility in each?

A better condition number is numerical evidence, not proof of better future allocations.

Theory
------
Blending a sample covariance matrix S with its own diagonal leaves each asset’s variance
unchanged. At 75% shrinkage an off-diagonal covariance retains only a quarter of its sample
value. This can stop two nearly identical historical return series from making a small error
loom large when a matrix is inverted. The condition number compares largest to smallest
eigenvalue; a more stable matrix is not proof that the assumed smaller correlations will
forecast the next crisis better.

The first two numeric result columns describe the original price replay. The synthetic
columns use a separate four-return training sample and compare two preselected fits:
raw covariance and 50% diagonal shrinkage. Fit long-only, fully invested two-asset
minimum-variance weights in training. Then apply the same fixed weights to each of two
fictional later paths, as if rebalanced daily without costs, and score sample standard
deviation in daily %. The four-observation paths illustrate a counterexample, not
confidence in a model. Selecting shrinkage from either later path would reuse test data.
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


def shrink_to_diagonal(s, intensity):
    return (1 - intensity) * s + intensity * np.diag(np.diag(s))


def synthetic_returns():
    """Use daily percentage-point returns with exact sample covariance by construction."""
    u = np.array([-1, -1, 1, 1]) * np.sqrt(3) / 2
    v = np.array([-1, 1, -1, 1]) * np.sqrt(3) / 2
    training = np.column_stack((u, 0.95 * u + np.sqrt(1.21 - 0.95**2) * v))
    return training, np.column_stack((u, 2 * v)), np.column_stack((2 * u, v))


def frozen_weight_check(training, later_a, later_b):
    """Later returns only score the two allocations; they never set the weights."""
    s = np.cov(training, rowvar=False, ddof=1)
    rows = []
    for intensity in (0.0, 0.5):
        model = shrink_to_diagonal(s, intensity)
        var_a, var_b, cov = model[0, 0], model[1, 1], model[0, 1]
        weight_a = np.clip((var_b - cov) / (var_a + var_b - 2 * cov), 0, 1)
        weights = np.array([weight_a, 1 - weight_a])
        rows.append(
            {
                "Shrinkage %": 100 * intensity,
                "Synthetic train condition": np.linalg.cond(model),
                "Synthetic A weight %": 100 * weight_a,
                "Later path 1 daily vol %": np.std(later_a @ weights, ddof=1),
                "Later path 2 daily vol %": np.std(later_b @ weights, ddof=1),
            }
        )
    return pd.DataFrame(rows)


def explore(frame):
    s = q.returns(frame).cov().to_numpy()
    rows = []
    for a in (0, 0.25, 0.5, 0.75, 1):
        shrunk = shrink_to_diagonal(s, a)
        eig = np.linalg.eigvalsh(shrunk)
        rows.append(
            {
                "Shrinkage %": 100 * a,
                "Condition number": eig[-1] / eig[0] if eig[0] > 0 else np.nan,
                "Smallest daily variance": eig[0],
            }
        )
    worked = frozen_weight_check(*synthetic_returns())
    return pd.DataFrame(rows).merge(worked, on="Shrinkage %", how="left")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
