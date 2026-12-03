r"""Test a fitted hedge ratio out of sample

Does a hedge fitted in an earlier period still reduce day-to-day dispersion?

Read the saved adjusted closes for SPY, QQQ in date order.
Fit QQQ beta to SPY on the first half, freeze it, and compare volatility and remaining benchmark exposure on the remainder.

In the synthetic reversal, why does the fixed hedge amplify volatility? Change only the last test price and check that the hedge ratio stays fixed.

The diagnostic omits financing, borrowing constraints, trading costs and basis risk.

Theory
------
Imagine owning $1 of QQQ and selling short b dollars of SPY to offset some market swings. For a
single interval the combined return per dollar of QQQ is \(r_{\mathrm{QQQ}}-b\,r_{\mathrm{SPY}}\),
before costs. From the earlier data, divide the funds' covariance by SPY's variance to find the
hedge size that made those past combined returns least variable.

Now freeze that size and try it on later dates. A hedge can have fit the past very well and still
leave substantial risk later. Fitting it again on the later dates would tell you which hedge you
wish you'd held; it would not test the one you actually chose.

Observed beta and residual beta are retrospective diagnostics. Residual beta
is observed beta minus the frozen beta, provided the benchmark actually
varied in that period. Variance removed is \(100\left(1-\frac{\operatorname{Var}(r_{\mathrm{res}})}{\operatorname{Var}(r_{\mathrm{QQQ}})}\right)\). Negative means the hedge increased variance; it is
not a negative volatility. When raw variance is zero, the ratio is undefined.
An identical return on every date provides no variation even if the price
changes every day. For example, \(27\to18\to12\to8\) gives three identical
returns of \(-\tfrac13\). Floating-point rounding can leave a tiny reported variance
for those identical values. Check that returns actually differ before
estimating beta or dividing by raw variance.
In the student example, beta moves from +1 to −1, so the frozen +1 hedge
leaves −2 residual beta and doubles volatility on the holdout.
"""

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + hedge validation",
    "Test a fitted hedge ratio out of sample",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ")


def sample_variance(series):
    """Avoid spurious nonzero variance from centering a constant series."""
    return series.var(ddof=1) if series.nunique() > 1 else 0.0


def explore(frame):
    r = q.returns(frame)
    split = len(r) // 2
    train = r.iloc[:split]
    test = r.iloc[split:]
    if min(len(train), len(test)) < 2:
        raise ValueError("need at least two returns in both calibration and holdout")
    v = sample_variance(train.SPY)
    if v <= 0:
        raise ValueError("benchmark must vary in training")
    beta = train.QQQ.cov(train.SPY) / v
    rows = []
    for label, d in [("Calibration", train), ("Holdout", test)]:
        residual = d.QQQ - beta * d.SPY
        benchmark_var = sample_variance(d.SPY)
        raw_var, residual_var = sample_variance(d.QQQ), sample_variance(residual)
        observed_beta = (
            d.QQQ.cov(d.SPY) / benchmark_var if benchmark_var > 0 else np.nan
        )
        rows.append(
            {
                "Period": label,
                "Beta used": beta,
                "Raw vol %": 100 * np.sqrt(252) * np.sqrt(raw_var),
                "Residual vol %": 100 * np.sqrt(252) * np.sqrt(residual_var),
                "Observed beta": observed_beta,
                "Residual beta": observed_beta - beta,
                "Variance removed %": (
                    100 * (1 - residual_var / raw_var) if raw_var > 0 else np.nan
                ),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
