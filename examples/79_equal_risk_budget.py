r"""Solve equal risk budgets with correlated assets

Can four long-only sleeves each supply the same fraction of total portfolio variance?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Use cyclic positive coordinate updates for a log-barrier risk-budget objective, then verify the risk shares.

Double the first asset’s relative risk budget and renormalize all budgets. Compare its capital change. Run --cap-case to check whether the equal-risk target is feasible under a capital cap, or --hrp-tie-case to see how a clustering tie can change turnover. Run --correlation-case to see what happens to total risk when the risk shares stay fixed.

This is a full-window illustration with a positive definite symmetric covariance. The main solver does not impose capital caps.

Theory
------
Suppose you want four holdings to account for equal portions of the portfolio's swings. Putting a
quarter of the cash in each won't generally do it: one might swing twice as much, or two might move
almost in lockstep. A risk budget is a target share of total portfolio risk, not a spending
allowance or a maximum loss.

For holding i, the risk share is \(\frac{w_i(\Sigma w)_i}{w^{\mathsf T}\Sigma w}\): its weight times
its covariance with the whole mix, divided by portfolio variance. The solver finds positive position
sizes x whose \(x_i(\Sigma x)_i\) match the target budgets, then scales all positions to add to one.
Scaling changes numerator and denominator in the same proportion, so the shares survive. Check the
achieved risk shares, not whether the dollar amounts match.

The tilt doubles one unnormalized budget, not the resulting risk share. With four assets,
equal targets of 25% become 40% for the first asset and 20% for each other asset.
Both runs use the same covariance matrix. The capital change measures the solver’s
response to the altered targets, not a forecast or a trade recommendation.

The optional hierarchical risk parity (HRP) case uses three synthetic assets with unit
variance and correlation 0.5 between every pair. It isolates the ordered bisection step
used by PyPortfolioOpt, rather than asking a clustering library to break the tie. An
equal-weight pair has variance \(\tfrac34\), versus 1 for a singleton. Allocate \(\tfrac37\) to the
singleton and \(\tfrac47\) to the pair by inverse block variance; split that pair evenly.
Switch the singleton from A to C. Both portfolios have variance \(\frac{33}{49}\), but trading
from one target to the other would turn over \(\tfrac17\) (14.29%) of NAV one way, measured as
half the sum of absolute weight changes with no intervening price moves. Risk shares
are \(\tfrac5{11}\) for the singleton and \(\tfrac3{11}\) each for the paired names, not equal thirds.
This is not the flat equal-risk-budget solver above. Equal capital is shown as a symmetry
control, and the case does not predict which tied order a specific library will return.

The separate synthetic cap case gives A and B volatilities of 10% and 30%, with
correlation 0.25. For two assets the cross term is the same in both risk
contributions and cancels when they are set equal. Equal contributions therefore
require \(w_A\sigma_A=w_B\sigma_B\), giving 75% in A and 25% in B. With both
weights capped at 60%, A can hold only 40% to 60%, so exact equal-risk budgeting
is infeasible. At the nearest feasible A weight of 60%, the achieved risk shares
are 25% and 75%, not 50% each. Recalculate risk from implemented capital weights
before claiming a budget was met. This is an illustrative two-asset adjustment,
not a general algorithm for optimizing constrained risk budgets.

Now hold the same 75/25 allocation and change only the correlation. Run
python examples/79_equal_risk_budget.py --correlation-case to inspect the signed
variance contributions. With annual sleeve volatilities of 10% and 30%, both
\(w_A\sigma_A\) and \(w_B\sigma_B\) equal 0.075, so portfolio variance is
\[
\sigma_p^2 = 2(0.075)^2(1+\rho).
\]
As \(\rho\) rises from −0.60 to +0.25, annual portfolio volatility rises from
6.71% to 11.86% even though each sleeve still contributes half the variance.
Equal risk shares do not control total risk.

For comparison, use 50/50 capital at correlation −0.60. A is held long but
its variance contribution \(w_A(\Sigma w)_A\) is −0.002, so A and B contribute
−12.5% and 112.5% of total variance. The shares sum to 100%. A's negative
contribution reflects its covariance with the current portfolio, not a
negative standalone variance or a short position.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + equal risk budget",
    "Solve equal risk budgets with correlated assets",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def solve(s, budget):
    s = np.asarray(s, dtype=float)
    budget = np.asarray(budget, dtype=float)
    if (
        s.ndim != 2
        or not len(s)
        or s.shape[0] != s.shape[1]
        or not np.isfinite(s).all()
    ):
        raise ValueError("need a nonempty square finite covariance")
    scale = np.abs(s).max()
    if scale == 0:
        raise ValueError("need a positive definite covariance")
    scaled = s / scale
    if not np.allclose(scaled, scaled.T, rtol=0, atol=16 * np.finfo(float).eps):
        raise ValueError("need a symmetric covariance")
    # eigvalsh reads one triangle, while the updates use the whole matrix.
    # Use the same symmetric matrix in both after allowing roundoff only.
    s = (scaled + scaled.T) / 2
    if np.linalg.eigvalsh(s)[0] <= 0:
        raise ValueError("need a positive definite covariance")
    if (
        budget.shape != (len(s),)
        or not np.isfinite(budget).all()
        or np.any(budget <= 0)
        or not np.isclose(budget.sum(), 1)
    ):
        raise ValueError("need positive normalized budgets for each asset")
    n = len(s)
    x = np.ones(n)
    for _ in range(1000):
        for i in range(n):
            cross = s[i] @ x - s[i, i] * x[i]
            x[i] = (-cross + np.sqrt(cross**2 + 4 * s[i, i] * budget[i])) / (
                2 * s[i, i]
            )
        if np.max(np.abs(x * (s @ x) - budget)) < 1e-9:
            break
    else:
        raise ValueError("risk budget iteration did not converge")
    w = x / x.sum()
    rc = w * (s @ w) / (w @ s @ w)
    return w, rc


def explore(frame):
    r = q.returns(frame)
    if len(r.columns) < 2:
        raise ValueError("the tilt comparison requires at least two assets")
    s = r.cov().to_numpy()
    budget = np.full(len(s), 1 / len(s))
    tilted_budget = np.ones(len(s))
    tilted_budget[0] = 2
    tilted_budget /= tilted_budget.sum()
    w, rc = solve(s, budget)
    tilted_w, tilted_rc = solve(s, tilted_budget)
    return pd.DataFrame(
        {
            "Asset": r.columns,
            "Capital %": 100 * w,
            "Risk share %": 100 * rc,
            "Budget %": 100 * budget,
            "Tilted budget %": 100 * tilted_budget,
            "Tilted risk share %": 100 * tilted_rc,
            "Tilted capital %": 100 * tilted_w,
            "Capital change pp": 100 * (tilted_w - w),
        }
    )


def cap_case():
    """Two assets, fully invested, with a 60% cap; not a general optimizer."""
    sigma = np.array([0.10, 0.30])
    cov = np.outer(sigma, sigma) * np.array([[1.0, 0.25], [0.25, 1.0]])
    target = np.array([0.5, 0.5])
    free, _ = solve(cov, target)
    cap = 0.60
    bounded_a = np.clip(free[0], 1 - cap, cap)
    rows = []
    for name, capital in (
        ("Uncapped budget fit", free),
        ("Feasible cap illustration", [bounded_a, 1 - bounded_a]),
    ):
        capital = np.asarray(capital)
        component = capital * (cov @ capital)
        variance = component.sum()
        achieved = component / variance
        rows.append(
            (
                name,
                *(100 * capital),
                *(100 * achieved),
                100 * np.sqrt(variance),
                np.allclose(achieved, target, rtol=0, atol=1e-8),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "A capital %",
            "B capital %",
            "A risk %",
            "B risk %",
            "Vol %",
            "Equal budget met",
        ],
    )


def correlation_case():
    """Stress total risk at fixed capital using two synthetic annual covariances."""
    sigma = np.array([0.10, 0.30])
    rows = []
    for label, rho, w in (
        ("Equal risk, low correlation", -0.60, np.array([0.75, 0.25])),
        ("Equal risk, high correlation", 0.25, np.array([0.75, 0.25])),
        ("Equal capital, low correlation", -0.60, np.array([0.50, 0.50])),
    ):
        cov = np.outer(sigma, sigma) * np.array([[1.0, rho], [rho, 1.0]])
        contributions = w * (cov @ w)
        variance = contributions.sum()
        rows.append(
            (
                label,
                rho,
                *(100 * w),
                *contributions,
                variance,
                *(100 * contributions / variance),
                100 * np.sqrt(variance),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Correlation",
            "A capital %",
            "B capital %",
            "A variance contribution",
            "B variance contribution",
            "Annual variance",
            "A risk share %",
            "B risk share %",
            "Annual vol %",
        ],
    )


def hrp_tie_case():
    """Compare two fixed tied leaf orders without data or a clustering dependency."""
    assets = ["A", "B", "C"]
    cov = pd.DataFrame(0.5 + 0.5 * np.eye(3), index=assets, columns=assets)

    def cluster_variance(names):
        block = cov.loc[names, names]
        w = 1 / np.diag(block)
        w = w / w.sum()
        return w @ block.to_numpy() @ w

    def bisect(order):
        singleton, pair = order[:1], order[1:]
        v_single = cluster_variance(singleton)
        v_pair = cluster_variance(pair)
        single_weight = v_pair / (v_single + v_pair)
        weights = [single_weight, (1 - single_weight) / 2, (1 - single_weight) / 2]
        return pd.Series(weights, index=order).reindex(assets)

    first = bisect(["A", "B", "C"])
    cases = {
        "A | B, C": first,
        "C | B, A": bisect(["C", "B", "A"]),
        "Equal-capital control": pd.Series(1 / 3, index=assets),
    }
    rows = []
    for label, weights in cases.items():
        contributions = weights * (cov @ weights)
        variance = contributions.sum()
        shares = contributions / variance
        turnover = 0.5 * (weights - first).abs().sum()
        rows.append(
            [label, *(100 * weights), variance, *(100 * shares), 100 * turnover]
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Split",
            "A weight %",
            "B weight %",
            "C weight %",
            "Variance",
            "A risk share %",
            "B risk share %",
            "C risk share %",
            "Turnover vs A split %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--hrp-tie-case"]:
        print(hrp_tie_case().round(6).to_string(index=False))
    elif sys.argv[1:] == ["--correlation-case"]:
        print(
            "Original synthetic teaching data | Annual sleeve volatilities: A 10%, B 30%"
        )
        print(correlation_case().to_string(index=False, float_format="{:.6f}".format))
    elif sys.argv[1:] == ["--cap-case"]:
        print("Original synthetic teaching data | maximum capital weight is 60%")
        print(cap_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
