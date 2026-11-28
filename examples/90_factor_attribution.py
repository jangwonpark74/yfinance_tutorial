"""Attribute ETF returns with a multi-factor regression

How much of QQQ’s sample mean is associated with stock, Treasury and gold proxies?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Fit an intercept and three simultaneous return exposures, then attribute the fitted mean by term.

Add a duplicate SPY column. Why should rank deficiency prevent coefficient attribution?

ETF proxies overlap and are not independent economic risk factors. The intercept is not proof of skill or investable alpha.

Theory
------
With an intercept, ordinary least squares makes the average fitted residual zero on the
estimation sample. That is why the intercept plus each factor slope times its mean return
adds back to mean QQQ return. A large slope times a near-zero factor mean can contribute
little to this return accounting even if that factor explains substantial day-to-day
variation. The intercept absorbs what these three ETF proxies do not explain on average; it
does not establish tradable alpha.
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


def explore(frame):
    r = q.returns(frame)
    factors = r[["SPY", "TLT", "GLD"]]
    X = np.column_stack([np.ones(len(r)), factors])
    coef, _, rank, _ = np.linalg.lstsq(X, r.QQQ, rcond=None)
    if rank < X.shape[1]:
        raise ValueError("factor design is rank deficient")
    parts = coef * X.mean(axis=0) * 1e4
    return pd.DataFrame(
        {
            "Term": ["Intercept", *factors.columns],
            "Coefficient": coef,
            "Mean contribution bp": parts,
            "QQQ mean bp": r.QQQ.mean() * 1e4,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
