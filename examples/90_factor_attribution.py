"""Attribute ETF returns with a multi-factor regression

How much of QQQ’s sample mean is associated with stock, Treasury and gold proxies?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Fit an intercept and three simultaneous return exposures, then attribute the fitted mean by term.

Replace SPY with SPY minus TLT while retaining TLT. Which attributions change even though the fitted returns do not?

ETF proxies overlap and are not independent economic risk factors. The intercept is not proof of skill or investable alpha.

Theory
------
With an intercept, ordinary least squares makes the average fitted residual zero on the
estimation sample. That is why the intercept plus each factor slope times its mean return
adds back to mean QQQ return. A large slope times a near-zero factor mean can contribute
little to this return accounting even if that factor explains substantial day-to-day
variation. The intercept absorbs what these three ETF proxies do not explain on average; it
does not establish tradable alpha.

The alternate basis replaces SPY with SPY minus TLT and keeps TLT and GLD. This
invertible change spans exactly the same return patterns, so fitted returns and
their mean are unchanged, up to numerical rounding. The SPY slope now multiplies
the spread; the TLT slope absorbs that same SPY slope. Individual contributions
can move even when fit quality is identical. This is an accounting identity, not
an investable spread or a way to identify economic shocks. An exactly duplicated
proxy still makes individual coefficients nonunique and is rejected.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + factor attribution",
    "Attribute ETF returns with a multi-factor regression",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def fit_factors(factors, response):
    X = np.column_stack([np.ones(len(factors)), factors])
    coef, _, rank, _ = np.linalg.lstsq(X, response, rcond=None)
    if rank < X.shape[1]:
        raise ValueError("factor design is rank deficient")
    return coef, coef * X.mean(axis=0) * 1e4, X @ coef


def explore(frame):
    r = q.returns(frame)
    factors = r[["SPY", "TLT", "GLD"]]
    alternative = factors.assign(SPY=factors.SPY - factors.TLT).rename(columns={"SPY": "SPY minus TLT"})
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


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
