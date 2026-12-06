"""Audit a lagged, unlevered volatility target

How closely does a capped exposure rule approach a 10% annual volatility target?

Read the saved adjusted closes for SPY in date order.
Size each holding from a delayed trailing volatility estimate. Compare the risk estimated at sizing time with risk actually realized.

Drive the price path nearly flat. Which periods would need leverage, and how does a zero-volatility estimate differ? Run --zero-case to compare two fallback policies on the same surprise loss.

Zero cash return, no fees and no leverage in the base rule. Trailing volatility cannot guarantee future realized volatility.

Theory
------
If half your account is in SPY and the other half is in cash earning zero, a given SPY move has half
the effect on the account. At an estimated 20% annual volatility, half exposure targets 10%. At an
estimated 5%, reaching 10% would require borrowing to buy twice the account value. This rule won't
borrow: it stops at 100% invested.

The rule sizes from an earlier volatility estimate, not from future returns. A sudden jump or a long
quiet stretch can therefore leave actual risk above or below target.

Estimated post-sizing volatility is exposure times the delayed asset estimate, not the standard
deviation of the realized strategy returns. Count strictly positive estimates below target as
leverage-needed days. A zero estimate is reported separately: no finite exposure reaches a positive
target in that model; this classroom policy holds 100% SPY as its explicit fallback, not a risk
guarantee. If all returns in the estimation window are identical, treat the scale as zero even when
that common return is nonzero. Do not call it a leverage-needed day.

A missing session is not a zero return. If an adjusted close jumps from $100 to $120
and back to $100, removing the $120 row hides both moves. In the synthetic regression
the complete tape calls for about 10.83% exposure before a later 10% loss; the gapped
tape instead triggers the 100% fallback. Pass an independent trading calendar as
`expected_sessions` to `explore` to reject missing or unexpected dates before building
returns and lagging positions. Without it, the calculation uses observed rows.

In the optional synthetic case, 21 identical positive returns lead to a zero
estimate. After the execution lag, the next scored return is a 12% loss. A
full-exposure fallback takes the loss; an alternative cash fallback has zero
return for that interval. Both policies use the same earlier information and
both estimate zero managed volatility; neither can hit a positive target by
scaling zero. The loss is not used to choose the policy. Cash would also forgo
a gain on the same interval if the surprise had gone the other way.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + capped vol target",
    "Audit a lagged, unlevered volatility target",
    3,
)


def fetch():
    return q.adjusted("SPY")


TARGET = 0.10


def sizing(returns):
    """Map each earned return to a risk estimate ending two observed closes earlier."""
    window = returns.rolling(21)
    daily = window.std().mask(window.max().eq(window.min()), 0.0)
    risk = (daily * np.sqrt(252)).shift(2).dropna()
    weight = (TARGET / risk.where(risk > 0)).clip(upper=1).fillna(1.0)
    return pd.DataFrame(
        {
            "Asset estimate": risk,
            "Exposure": weight,
            "Managed estimate": risk * weight,
            "Leverage needed": risk.gt(0) & risk.lt(TARGET),
            "Zero estimate": risk.eq(0),
        }
    )


def explore(frame, *, expected_sessions=None):
    if expected_sessions is not None:
        lab.require_session_schedule(frame, expected_sessions)
    r = q.returns(frame)["SPY"]
    audit = sizing(r)
    w = audit["Exposure"]
    if len(w) < 2:
        raise ValueError(
            "need two evaluated returns after volatility warm-up and execution lag"
        )
    benchmark = r.loc[w.index]
    managed = w * benchmark
    rows = []
    for label, ret, exposure, target in [
        ("Buy and hold", benchmark, 1.0, np.nan),
        ("Capped target", managed, w.mean(), 100 * TARGET),
    ]:
        rows.append(
            {
                "Policy": label,
                "Realized vol %": 100 * ret.std() * np.sqrt(252),
                "Target %": target,
                "Evaluated returns": len(ret),
                "Mean exposure %": 100 * exposure,
                "Mean sizing estimate %": 100
                * (
                    audit["Asset estimate"]
                    if label == "Buy and hold"
                    else audit["Managed estimate"]
                ).mean(),
                "Leverage-needed days": (
                    pd.NA
                    if label == "Buy and hold"
                    else int(audit["Leverage needed"].sum())
                ),
                "Zero-estimate days": (
                    pd.NA
                    if label == "Buy and hold"
                    else int(audit["Zero estimate"].sum())
                ),
            }
        )
    return pd.DataFrame(rows)


def zero_case():
    """Score both declared fallback policies without refitting at the loss date."""
    dates = pd.bdate_range("2025-01-02", periods=23).strftime("%Y-%m-%d")
    returns = pd.Series([0.001] * 22 + [-0.12], index=dates)
    risk = sizing(returns).iloc[0]
    if not risk["Zero estimate"]:
        raise ValueError("the synthetic case requires a zero volatility estimate")
    loss_day = risk.name
    return pd.DataFrame(
        [
            (
                policy,
                dates[-3],
                dates[-2],
                loss_day,
                100 * risk["Asset estimate"],
                100 * exposure,
                100 * risk["Asset estimate"] * exposure,
                0.0 if exposure == 0 else 100 * returns.at[loss_day] * exposure,
            )
            for policy, exposure in (
                ("Full exposure fallback", risk["Exposure"]),
                ("Cash fallback", 0.0),
            )
        ],
        columns=[
            "Policy",
            "Estimate ends",
            "Execution close",
            "Earned return ends",
            "Asset estimate %",
            "Exposure %",
            "Managed estimate %",
            "Earned return %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--zero-case"]:
        print("Original synthetic teaching data | zero cash return and no costs")
        print(zero_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
