"""Measure concentration in principal components

How many independent directions explain most standardized ETF movement?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare explained-variance shares from the correlation and covariance matrices on the same returns.

Which asset has the largest absolute coefficient in the first component under each method?

Principal components are statistical directions, not identified economic factors or executable portfolios.

Theory
------
Using correlations gives each asset unit variance before looking for common directions. The
eigenvalues divide that total standardized variance among the components. With four identical
varying series the first direction would explain 100%; with four mutually uncorrelated series
each direction would explain 25% and there would be no unique dominant direction. This
measures concentration in the data, not the weight any investor has allocated to the first
component. Covariance PCA skips standardization, so more volatile assets can exert more
influence. Each method divides by its own total variance; the two scales are different.
Report the largest absolute PC1 coefficient because the direction can flip sign without
changing variance. It is not a portfolio weight or an asset share of variance. An
eigenvalue tie at the top means there is no unique PC1 direction to interpret.
"""

import numpy as np
import pandas as pd
import lab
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
    lab.run(__file__, fetch, explore)
