r"""Attribute ETF returns with a multi-factor regression

How much of QQQ’s sample mean is associated with stock, Treasury and gold proxies?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Fit an intercept and three simultaneous return exposures, then attribute the fitted mean by term.

Replace SPY with SPY minus TLT while retaining TLT. Which attributions change even though the fitted returns do not?

ETF proxies overlap and are not independent economic risk factors. The intercept is not proof of skill or investable alpha.

Theory
------
Which market moves help account for QQQ's average daily return? Fit the historical returns against
the three ETF proxies. A factor's contribution to the average is its fitted slope (QQQ's sensitivity
to that factor with the others held fixed) times the factor's average return. A factor can explain
large daily swings but contribute little to the average if it ended up and down about equally.

With an intercept, least squares makes the fitted errors average to zero on the data used to fit it.
That is why the pieces add back: \(\bar r=\alpha+\sum_j\beta_j\bar f_j\). The intercept is what
those particular factors leave unexplained on average in this sample, not a trading profit you can
expect next year.

The alternate basis replaces SPY with SPY minus TLT and keeps TLT and GLD. This
invertible change spans exactly the same return patterns, so fitted returns and
their mean are unchanged, up to numerical rounding. The SPY slope now multiplies
the spread; the TLT slope absorbs that same SPY slope. Individual contributions
can move even when fit quality is identical. This is an accounting identity, not
an investable spread or a way to identify economic shocks. An exactly duplicated
proxy still makes individual coefficients nonunique and is rejected.

Run python examples/119_factor_attribution.py --compounding-case for eight
fictional sessions alternating between a 25% gain and a 20% loss. The fitted
contributions sum to 250 basis points per session, exactly the arithmetic mean.
Yet each two-session wealth factor is \(1.25\times0.80=1\), so the cumulative
buy-and-hold return \(\prod_t(1+r_t)-1\) is zero. The contributions do not
decompose cumulative or geometric performance. Fit on aligned return dates:
equal row counts alone cannot establish that a factor move and asset return
occurred in the same interval.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + factor attribution",
    "Attribute ETF returns with a multi-factor regression",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def fit_factors(factors, response):
    if (
        not factors.index.equals(response.index)
        or not factors.index.is_unique
        or factors.index.hasnans
        or not np.isfinite(factors).fillna(False).all().all()
        or not np.isfinite(response).fillna(False).all()
    ):
        raise ValueError(
            "need finite factor and response returns on the same unique dates"
        )
    X = np.column_stack([np.ones(len(factors)), factors])
    coef, _, rank, _ = np.linalg.lstsq(X, response, rcond=None)
    if rank < X.shape[1]:
        raise ValueError("factor design is rank deficient")
    return coef, coef * X.mean(axis=0) * 1e4, X @ coef


def explore(frame):
    r = q.returns(frame)
    factors = r[["SPY", "TLT", "GLD"]]
    alternative = factors.assign(SPY=factors.SPY - factors.TLT).rename(
        columns={"SPY": "SPY minus TLT"}
    )
    coef, parts, predicted = fit_factors(factors, r.QQQ)
    alt_coef, alt_parts, alt_predicted = fit_factors(alternative, r.QQQ)
    return pd.DataFrame(
        {
            "Term": ["Intercept", *factors.columns],
            "Coefficient": coef,
            "Mean contribution bp": parts,
            "QQQ mean bp": r.QQQ.mean() * 1e4,
            "Alternate term": ["Intercept", *alternative.columns],
            "Alternate coefficient": alt_coef,
            "Alternate contribution bp": alt_parts,
            "Max fitted difference bp": 1e4 * np.abs(predicted - alt_predicted).max(),
        }
    )


def compounding_case():
    dates = pd.bdate_range("2025-03-03", periods=8)
    factors = pd.DataFrame(
        {
            "A": np.array([1, -1] * 4) / 16 + 1 / 64,
            "B": np.array([1, 1, -1, -1] * 2) / 32,
            "C": np.array([1] * 4 + [-1] * 4) / 64,
        },
        index=dates,
    )
    response = pd.Series([0.25, -0.20] * 4, index=dates)
    coefficients, parts, _ = fit_factors(factors, response)
    attribution = pd.DataFrame(
        {
            "Term": ["Intercept", *factors.columns],
            "Coefficient": coefficients,
            "Mean contribution bp": parts,
        }
    )
    return attribution, response.mean() * 1e4, 100 * ((1 + response).prod() - 1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--compounding-case"]:
        attribution, mean_bp, cumulative_pct = compounding_case()
        print("Original synthetic teaching data: eight sessions, no trading costs.")
        print(attribution.to_string(index=False, float_format="{:.6f}".format))
        print(
            f"Arithmetic mean: {mean_bp:.2f} bp/session; cumulative return: {cumulative_pct:.2f}%"
        )
    else:
        lab.run(__file__, fetch, explore)
