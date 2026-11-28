"""Measure concentration in principal components

How many independent directions explain most standardized ETF movement?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Diagonalize the return correlation matrix and read the descending explained-variance shares.

Switch to covariance PCA. Which input now has the most influence and why?

Principal components are statistical directions, not identified economic factors or executable portfolios.

Theory
------
Using correlations gives each asset unit variance before looking for common directions. The
eigenvalues divide that total standardized variance among the components. With four identical
varying series the first direction would explain 100%; with four mutually uncorrelated series
each direction would explain 25% and there would be no unique dominant direction. This
measures concentration in the data, not the weight any investor has allocated to the first
component.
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


def explore(frame):
    r = q.returns(frame)
    c = r.corr().to_numpy()
    if not np.isfinite(c).all():
        raise ValueError("PCA requires nonconstant series")
    eig = np.linalg.eigvalsh(c)[::-1].clip(min=0)
    shares = 100 * eig / eig.sum()
    return pd.DataFrame(
        {
            "Component": [f"PC{i + 1}" for i in range(len(eig))],
            "Explained %": shares,
            "Cumulative %": np.cumsum(shares),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
