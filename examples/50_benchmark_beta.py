r"""Estimate sensitivity to a benchmark

How large was QQQ’s historical response to a one-unit move in SPY?

Align adjusted-close returns for QQQ and SPY and remove incomplete pairs only after differencing.
Divide sample covariance by SPY sample variance using the same paired observations.
Report the slope beside pair count and sample dates. A beta is a sensitivity, not a return percentage.

Run the optional --case and swap the response and benchmark. Why do the two slopes multiply to one only in the perfectly correlated example?

This is a short-window regression slope of raw returns, not a CAPM estimate with a risk-free rate, and not guaranteed future exposure.

Theory
------
Correlation asks whether QQQ and SPY move together. Beta asks how big QQQ's move tends to be for a
given change in SPY's return. If QQQ's returns were always twice SPY's varying returns, correlation
would be one, but beta would be two. That is sensitivity, not evidence that QQQ earns more on
average.

The fitted slope is
\(\beta=\operatorname{Cov}(r_{\mathrm{QQQ}},r_{\mathrm{SPY}})/\operatorname{Var}(r_{\mathrm{SPY}})\).
The top measures how the returns vary together; the bottom measures variation in the benchmark.
Equivalently, multiply their correlation by QQQ's volatility divided by SPY's volatility, using the
same paired dates throughout.

The reverse regression divides the same covariance by the asset's variance. When both
variances are positive and the return pairs are identical, multiplying the two slopes gives
the squared correlation, not generally one. In the fictional case, adding a component
uncorrelated with the benchmark leaves the forward slope at 2 but lowers the reverse slope
from 0.50 to 0.25. Inverting the forward slope would wrongly give 0.50 in both cases.
If the benchmark is constant, the forward slope and correlation are undefined; the
reverse slope of that constant response is still zero if its predictor varies.
This also holds for constant nonzero returns: a tiny positive variance
from floating-point centering is not evidence of variation. Check for
distinct observed predictor values before taking the ratio.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("yf.download + covariance", "Sample benchmark beta", 3)


def fetch():
    symbols = ["QQQ", "SPY"]
    raw = yf.download(
        symbols,
        period="3mo",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Adj Close"].reindex(columns=symbols))


def paired_slope(response, predictor):
    """Slope with an intercept on the supplied common return pairs."""
    if (
        not response.index.equals(predictor.index)
        or not response.index.is_unique
        or not all(np.isfinite(x).fillna(False).all() for x in (response, predictor))
    ):
        raise ValueError("beta requires finite, aligned return pairs with unique dates")
    if predictor.nunique() < 2:
        return None
    variance = predictor.var()
    if not np.isfinite(variance) or variance <= 0:
        return None
    return 0.0 if response.nunique() == 1 else response.cov(predictor) / variance


def explore(frame):
    prices = lab.usable_prices(lab.daily_panel(frame)[["QQQ", "SPY"]])
    r = prices.pct_change(fill_method=None)
    r = r.where(np.isfinite(r)).dropna()
    if len(r) < 3:
        raise ValueError("need at least three paired returns")
    beta = paired_slope(r["QQQ"], r["SPY"])
    return pd.DataFrame(
        [
            {
                "First return": r.index[0],
                "Last return": r.index[-1],
                "Paired returns": len(r),
                "QQQ beta vs SPY": beta,
            }
        ]
    )


def direction_case():
    """Use four fictional paired returns to isolate the noise and zero-variance effects."""
    benchmark = pd.Series([-1, 1, -1, 1]) / 16
    orthogonal_component = pd.Series([1, 1, -1, -1]) / 8
    asset = 2 * benchmark
    rows = []
    for label, x, y in (
        ("Exact fit", benchmark, asset),
        ("Noisy fit", benchmark, asset + orthogonal_component),
        ("Constant benchmark", benchmark * 0, asset),
    ):
        forward = paired_slope(y, x)
        reverse = paired_slope(x, y)
        product = (
            forward * reverse if forward is not None and reverse is not None else None
        )
        squared_corr = x.corr(y) ** 2 if x.var() > 0 and y.var() > 0 else None
        rows.append((label, len(x), forward, reverse, product, squared_corr))
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Pairs",
            "Asset on benchmark",
            "Benchmark on asset",
            "Slope product",
            "Correlation squared",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(direction_case().to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
