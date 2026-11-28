"""Estimate sensitivity to a benchmark

How large was QQQ’s historical response to a one-unit move in SPY?

Align adjusted-close returns for QQQ and SPY and remove incomplete pairs only after differencing.
Divide sample covariance by SPY sample variance using the same paired observations.
Report the slope beside pair count and sample dates. A beta is a sensitivity, not a return percentage.

Swap QQQ and SPY in numerator and denominator roles. Why need the two slopes not be reciprocals?

This is a short-window regression slope of raw returns, not a CAPM estimate with a risk-free rate, and not guaranteed future exposure.

Theory
------
Beta is a slope: covariance of QQQ with SPY divided by SPY’s variance. Equivalently, it is
their correlation times the ratio of QQQ volatility to SPY volatility on the same dates. If
every QQQ return were exactly twice the corresponding varying SPY return, correlation would
be one but beta would be two. That describes sensitivity to benchmark moves; a high beta
alone says nothing about average outperformance.
"""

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


def explore(frame):
    prices = lab.usable_prices(lab.daily_panel(frame)[["QQQ", "SPY"]])
    r = prices.pct_change(fill_method=None).dropna()
    if len(r) < 3:
        raise ValueError("need at least three paired returns")
    v = r["SPY"].var()
    beta = r["QQQ"].cov(r["SPY"]) / v if v > 0 else None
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


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
