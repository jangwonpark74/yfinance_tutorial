r"""Stabilize a covariance matrix by shrinkage

How does shrinking correlations toward zero affect numerical conditioning?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Blend the sample covariance with its diagonal and inspect the ratio of largest to smallest eigenvalue.

Run --rank-case to compare a duplicated asset with an asset that never moves.
Compare the two illustrative holdouts. Which estimate gives lower subsequent volatility in each?

A better condition number is numerical evidence, not proof of better future allocations.

Theory
------
Historical relationships between assets are estimates. Suppose two funds moved almost identically in
a short sample. A calculation that tries to distinguish them by inverting their covariance matrix
may magnify a small measurement error. Shrinkage here keeps the estimated variance of each fund but
pulls the estimated relationships between funds toward zero. At 75% shrinkage a pair retains only a
quarter of its original covariance.

The condition number compares the largest and smallest directions of variance (the largest and
smallest eigenvalues). A better-conditioned matrix is less sensitive to numerical error. That
doesn't mean the weaker correlations it assumes will be correct in the next crisis.

The first two numeric result columns describe the original price replay. The synthetic
columns use a separate four-return training sample and compare two preselected fits:
raw covariance and 50% diagonal shrinkage. Fit long-only, fully invested two-asset
minimum-variance weights in training. Then apply the same fixed weights to each of two
fictional later paths, as if rebalanced daily without costs, and score sample standard
deviation in daily %. The four-observation paths illustrate a counterexample, not
confidence in a model. Selecting shrinkage from either later path would reuse test data.

The optional rank case separates two reasons for singularity. Two identical,
varying assets have an original covariance with unit variances and unit
covariance. Cutting the off-diagonal entries in half gives eigenvalues \(0.5\)
and \(1.5\), hence a condition number of 3. This regularizes the matrix, not
the underlying evidence: the second series still contains no independent
observations. An asset that never moves instead has a zero diagonal and zero
covariances. Blending with its own diagonal leaves it that way, so the
matrix remains singular even at full shrinkage. Before forming a ratio,
count eigenvalues above \(n\epsilon\lambda_{\max}\), for matrix dimension n
and machine epsilon \(\epsilon\). A numerically rank-deficient matrix has a
blank condition number, not a large finite value driven by roundoff. This is
a numerical floor, not a recommended threshold for investment decisions.
"""

import sys

import lab
import numpy as np
import pandas as pd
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


def condition_audit(covariance):
    """Eigenvalue diagnostics for a finite symmetric PSD covariance matrix."""
    eig = np.linalg.eigvalsh(covariance)
    cutoff = np.finfo(eig.dtype).eps * len(eig) * eig[-1]
    rank = int(np.count_nonzero(eig > cutoff))
    condition = eig[-1] / eig[0] if rank == len(eig) else np.nan
    return condition, float(eig[0]), rank


def rank_case():
    """Contrast two synthetic two-asset matrices with distinct sources of singularity."""
    rows = []
    for name, source in (
        ("Duplicated series", np.ones((2, 2))),
        ("Constant series", np.diag([1.0, 0.0])),
    ):
        for intensity in (0.0, 0.5, 1.0):
            matrix = shrink_to_diagonal(source, intensity)
            condition, minimum, rank = condition_audit(matrix)
            rows.append((name, 100 * intensity, minimum, rank, condition))
    return pd.DataFrame(
        rows,
        columns=[
            "Matrix",
            "Shrinkage %",
            "Smallest eigenvalue",
            "Numerical rank",
            "Condition number",
        ],
    )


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
                "Synthetic train condition": condition_audit(model)[0],
                "Synthetic A weight %": 100 * weight_a,
                "Later path 1 daily vol %": np.std(later_a @ weights, ddof=1),
                "Later path 2 daily vol %": np.std(later_b @ weights, ddof=1),
            }
        )
    return pd.DataFrame(rows)


def explore(frame):
    returns = q.returns(frame)
    s = returns.cov().to_numpy(copy=True)
    constant = returns.nunique().to_numpy() == 1
    s[constant, :] = s[:, constant] = 0.0  # Exact zero for constant returns.
    rows = []
    for a in (0, 0.25, 0.5, 0.75, 1):
        shrunk = shrink_to_diagonal(s, a)
        condition, minimum, _ = condition_audit(shrunk)
        rows.append(
            {
                "Shrinkage %": 100 * a,
                "Condition number": condition,
                "Smallest daily variance": minimum,
            }
        )
    worked = frozen_weight_check(*synthetic_returns())
    return pd.DataFrame(rows).merge(worked, on="Shrinkage %", how="left")


if __name__ == "__main__":
    if sys.argv[1:] == ["--rank-case"]:
        print("Original synthetic teaching data | two-asset covariance matrices")
        print(rank_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
