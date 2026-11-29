"""Estimate sensitivity to a benchmark

How large was QQQ’s historical response to a one-unit move in SPY?

Align adjusted-close returns for QQQ and SPY and remove incomplete pairs only after differencing.
Divide sample covariance by SPY sample variance using the same paired observations.
Report the slope beside pair count and sample dates. A beta is a sensitivity, not a return percentage.

Run the optional --case and swap the response and benchmark. Why do the two slopes multiply to one only in the perfectly correlated example?

This is a short-window regression slope of raw returns, not a CAPM estimate with a risk-free rate, and not guaranteed future exposure.

Theory
------
Beta is a slope: covariance of QQQ with SPY divided by SPY’s variance. Equivalently, it is
their correlation times the ratio of QQQ volatility to SPY volatility on the same dates. If
every QQQ return were exactly twice the corresponding varying SPY return, correlation would
be one but beta would be two. That describes sensitivity to benchmark moves; a high beta
alone says nothing about average outperformance.

The reverse regression divides the same covariance by the asset's variance. When both
variances are positive and the return pairs are identical, multiplying the two slopes gives
the squared correlation, not generally one. In the fictional case, adding a component
uncorrelated with the benchmark leaves the forward slope at 2 but lowers the reverse slope
from 0.50 to 0.25. Inverting the forward slope would wrongly give 0.50 in both cases.
If the benchmark is constant, the forward slope and correlation are undefined; the
reverse slope of that constant response is still zero if its predictor varies.
"""

import sys

import pandas as pd
import yfinance as yf
import lab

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
    variance = predictor.var()
    return response.cov(predictor) / variance if variance > 0 else None


def explore(frame):
    prices = lab.usable_prices(lab.daily_panel(frame)[["QQQ", "SPY"]])
    r = prices.pct_change(fill_method=None).dropna()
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
        product = forward * reverse if forward is not None and reverse is not None else None
        squared_corr = x.corr(y)**2 if x.var() > 0 and y.var() > 0 else None
        rows.append((label, len(x), forward, reverse, product, squared_corr))
    return pd.DataFrame(rows, columns=[
        "Case", "Pairs", "Asset on benchmark", "Benchmark on asset", "Slope product",
        "Correlation squared",
    ])


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(direction_case().to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
