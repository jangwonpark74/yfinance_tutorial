r"""Measure concentration in principal components

How many independent directions explain most standardized ETF movement?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare explained-variance shares from the correlation and covariance matrices on the same returns.

Which asset has the largest absolute coefficient in the first component under each method? Run --near-tie-case to test whether the names are stable when two components explain almost the same amount.

Principal components are statistical directions, not identified economic factors or executable portfolios.

Theory
------
Are four funds really showing four different patterns? Principal component analysis (PCA) looks for
combinations of returns that capture common movement. Here the correlation version first puts each
fund on the same volatility scale. If all four move identically, one pattern accounts for 100% of
their variation. If all four are uncorrelated, each direction accounts for 25% and there is no
unique leading pattern. The share explained describes the return data, not how much money anyone
invested.

Covariance PCA skips standardization, so more volatile assets can exert more influence. Each method
divides by its own total variance; the two scales are different. Report the largest absolute PC1
coefficient because the direction can flip sign without changing variance. It is not a portfolio
weight or an asset share of variance. An eigenvalue tie at the top means there is no unique PC1
direction to interpret.

In the synthetic near-tie case, four unit-variance sleeves form two independent
pairs. Each pair has a sum and a difference direction with eigenvalues
\(1+\rho\) and \(1-\rho\), where \(\rho\) is that pair's correlation.
Giving pair A/B a correlation of 0.601 and C/D 0.600 puts A and B at
the top. Swap the two correlations and C and D lead instead. At either
endpoint, PC1 explains 40.025% and the first two together explain 80.025%.
At the exact tie both pairs have correlation 0.600. PC1 has no unique
direction, but the first two collectively still explain 80%.

The gap \(\lambda_1-\lambda_2\) is just 0.001 at the endpoints, while
\(\lambda_2-\lambda_3\) stays at 1.2 in all three cases. If \(U_2\) contains
the first two orthonormal axes, \(P_2=U_2U_2^{\mathsf T}\) projects onto
their combined span. The projector stays identical even when the reported
PC1 switches pairs. For a risk report, compare the gap and stability across
plausible inputs before naming a dominant sleeve. This example has no
universal gap threshold and does not guarantee a stable subspace in live data.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + pca concentration",
    "Measure concentration in principal components",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def spectrum(matrix, assets):
    eig, axes = np.linalg.eigh(matrix)
    eig = eig[::-1].clip(min=0)  # Remove tiny negative roundoff for PSD matrices.
    shares = 100 * (eig / eig.sum())
    lead = None
    if not np.isclose(eig[1], eig[0], rtol=1e-8, atol=0):
        magnitude = np.abs(axes[:, -1])
        tied = np.isclose(magnitude, magnitude.max(), rtol=1e-8, atol=0)
        lead = ", ".join(str(asset) for asset, include in zip(assets, tied) if include)
    return shares, lead


def near_tie_case():
    """Compare individual names with the span of two leading axes."""
    assets = ("A", "B", "C", "D")
    baseline = None
    rows = []
    for label, ab, cd in (
        ("A/B slightly ahead", 0.601, 0.600),
        ("Exact tie", 0.600, 0.600),
        ("C/D slightly ahead", 0.600, 0.601),
    ):
        matrix = np.array(
            [
                [1, ab, 0, 0],
                [ab, 1, 0, 0],
                [0, 0, 1, cd],
                [0, 0, cd, 1],
            ]
        )
        shares, leader = spectrum(matrix, assets)
        eig, axes = np.linalg.eigh(matrix)
        top_two = axes[:, -2:]
        projector = top_two @ top_two.T
        if baseline is None:
            baseline = projector
        rows.append(
            (
                label,
                ab,
                cd,
                leader,
                shares[0],
                shares[:2].sum(),
                eig[-1] - eig[-2],
                eig[-2] - eig[-3],
                np.linalg.norm(projector - baseline, ord="fro"),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "A/B correlation",
            "C/D correlation",
            "PC1 leads",
            "PC1 explained %",
            "Top two explained %",
            "PC1–PC2 gap",
            "PC2–PC3 gap",
            "Projector distance",
        ],
    )


def explore(frame):
    r = q.returns(frame)
    if len(r.columns) < 2:
        raise ValueError("PCA comparison requires at least two assets")
    c = r.corr().to_numpy()
    v = r.cov().to_numpy()
    if not (np.isfinite(c).all() and np.isfinite(v).all()) or np.any(v.diagonal() <= 0):
        raise ValueError("PCA comparison requires finite, nonconstant returns")
    corr, corr_lead = spectrum(c, r.columns)
    cov, cov_lead = spectrum(v, r.columns)
    return pd.DataFrame(
        {
            "Component": [f"PC{i + 1}" for i in range(len(corr))],
            "Explained %": corr,
            "Cumulative %": np.cumsum(corr),
            "Covariance explained %": cov,
            "Covariance cumulative %": np.cumsum(cov),
            "Correlation PC1 leads": [corr_lead] + [None] * (len(corr) - 1),
            "Covariance PC1 leads": [cov_lead] + [None] * (len(cov) - 1),
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--near-tie-case"]:
        print("Original synthetic teaching data | unit variance and independent pairs")
        print(
            near_tie_case()
            .fillna("No unique PC1")
            .to_string(index=False, float_format="{:.6f}".format)
        )
    else:
        lab.run(__file__, fetch, explore)
