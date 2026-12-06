"""Shared market and optimization conventions for Labs 80–83 and 94–109.

Daily simple returns internally; annual decimal moments in the grid. The
long-only grid includes the simplex vertices, 1/N, and the 50/30/20 policy.
It is an inspectable finite opportunity set, not a continuous optimizer.
"""

import numpy as np
import pandas as pd
import quant_input as q

ASSETS = ("SPY", "TLT", "GLD")
POLICY = np.array([0.5, 0.3, 0.2])
YEAR = 252
CASH = 0.02  # illustrative annual arithmetic rate, not a Yahoo series


def returns(frame):
    if not set(ASSETS).issubset(frame):
        raise ValueError("need adjusted closes for SPY, TLT and GLD")
    return q.returns(frame.loc[:, ["Date", *ASSETS]])


def grid(r, *, shrink=0.0):
    """Exhaust the three-asset simplex in steps of 1/30 of capital."""
    w = np.array([(i, j, 30 - i - j) for i in range(31) for j in range(31 - i)]) / 30
    mu = YEAR * r.loc[:, list(ASSETS)].mean().to_numpy()
    mu = (1 - shrink) * mu + shrink * mu.mean()
    # Each column is one candidate's daily return. Its sample variance is w'Σw;
    # measuring it directly also avoids subtracting large terms for a perfect hedge.
    daily = r.loc[:, list(ASSETS)].to_numpy() @ w.T
    variance = YEAR * daily.var(axis=0, ddof=1)
    return pd.DataFrame(w, columns=ASSETS).assign(
        mean=w @ mu, var=variance, vol=np.sqrt(variance)
    )


def report(row):
    return {
        **{f"{s} %": 100 * row[s] for s in ASSETS},
        "Mean %": 100 * row["mean"],
        "Vol %": 100 * row.vol,
    }


def efficient(g):
    """At equal risk consider the highest mean first; discard duplicate points."""
    # Identical volatility can differ in the last bit after weighting. Use
    # 12 decimal places of annual volatility for ranking, not for reporting.
    ordered = g.assign(risk_key=g.vol.round(12)).sort_values(
        ["risk_key", "mean", "vol"], ascending=[True, False, True], kind="stable"
    )
    best = -np.inf
    keep = []
    for idx, mean in ordered["mean"].items():
        if mean > best + 1e-12:
            keep.append(idx)
            best = mean
    return g.loc[keep]


def preference(g, aversion):
    utility = g["mean"] - aversion * g["var"] / 2
    return g.loc[utility.idxmax()]


def tangency(g, rate=CASH):
    """Only a positive, finite slope supports combining a risky fund with cash."""
    risk = g.vol > 1e-10  # annual decimal volatility
    excess = g["mean"] - rate
    if ((~risk) & (excess > 1e-12)).any():
        raise ValueError("positive excess at zero risk: no finite tangency slope")
    eligible = risk & (excess > 1e-12)
    if not eligible.any():
        return None
    return g.loc[(excess[eligible] / g.vol[eligible]).idxmax()]


def cash_mix(fund, share, rate=CASH):
    risky = (
        fund
        if fund is not None
        else pd.Series({**dict.fromkeys(ASSETS, 0.0), "mean": rate, "vol": 0.0})
    )
    if fund is None:
        share = 0.0
    return {
        "Risky %": 100 * share,
        "Cash %": 100 * (1 - share),
        **{f"{s} %": 100 * share * risky[s] for s in ASSETS},
        "Mean %": 100 * (rate + share * (risky["mean"] - rate)),
        "Vol %": 100 * share * risky.vol,
    }


def formation(r):
    """Reserve the final observed 2023 close for trading, not estimation."""
    prior = r.loc["2023-01-01":"2023-12-31"]
    if len(prior) < 5:
        raise ValueError("need at least five 2023 returns")
    return prior.iloc[:-1], prior.index[-1]


def split(frame):
    """Keep the first return earned from the formation close in the holdout."""
    r = returns(frame)
    train, trade = formation(r)
    later = r.loc["2024-01-01":"2024-12-31"]
    if len(later) < 2:
        raise ValueError("need at least two 2024 returns for holdout evaluation")
    return train, trade, later


def frozen_books(train):
    g = grid(train)
    equal = g[(g.SPY == 1 / 3) & (g.TLT == 1 / 3)].iloc[0]
    return {
        "Minimum variance": g.loc[g["var"].idxmin()],
        "Utility (A=4)": preference(g, 4),
        "Equal weight": equal,
    }
