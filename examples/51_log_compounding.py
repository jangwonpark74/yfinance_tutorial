r"""Reconcile log returns with compounded wealth

Why can log returns be added across time but simple returns cannot?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare summing daily percentages with multiplying daily growth factors.

Run the optional --case. Both assets finish where they started. Why does averaging their log returns miss the wealth of a rebalanced portfolio?

All three columns use the same observations; the sum of simple returns is not a portfolio growth rate.

Theory
------
Start with $100, gain 10%, then lose 10%. The gain is $10 but the loss is $11 because it comes out
of $110. You finish at $99, down 1%, even though the two quoted returns add to zero. Multiply the
two growth factors to follow the money.

Log returns are a convenient way to do the same accounting by addition: \(\log(1+r_1)+\log(1+r_2)\)
is the log of the combined growth factor. Undo the log by exponentiating, then subtract one. Only
that last number is the ordinary percentage gain or loss.

For a portfolio, first add the constituent simple returns weighted by their actual
beginning-of-interval weights, then take the log of the portfolio growth factor.
The weighted logs instead describe a weighted geometric mean of the asset growth factors,
not the account's weighted arithmetic growth factor. In the synthetic two-interval case,
the assets alternate +100% and −50%. Each asset's own wealth factor ends at 1. A frictionless
portfolio reset to 50/50 before each interval earns 25% each time, taking $100 to $156.25.
A 50/50 buy-and-hold portfolio starts with the same weights but ends at $100 because it does
not restore the weights after the first interval. These deliberately large returns expose
the aggregation error and are not evidence of a realizable rebalancing premium.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + log compounding",
    "Reconcile log returns with compounded wealth",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    logs = np.log1p(r).sum()
    return q.by_asset(
        {
            "Sum of daily %": 100 * r.sum(),
            "Compounded %": 100 * ((1 + r).prod() - 1),
            "From log sum %": 100 * np.expm1(logs),
        }
    )


def portfolio_log_case():
    """Compare actual wealth logs to a fixed-weight average of two assets' logs."""
    returns = pd.DataFrame({"A": [1.0, -0.5], "B": [-0.5, 1.0]}, index=[1, 2])
    target = pd.DataFrame(0.5, index=returns.index, columns=returns.columns)
    reset = q.account(returns, target)["Net"]
    hold = q.account(returns, target.iloc[:1])["Net"]
    rows = []
    for label, logs in (
        ("50/50 reset", np.log1p(reset)),
        ("50/50 buy and hold", np.log1p(hold)),
        ("Weighted asset logs (wrong)", (np.log1p(returns) * target).sum(axis=1)),
    ):
        total = logs.sum()
        rows.append((label, total, 100 * np.exp(total)))
    return pd.DataFrame(rows, columns=["Method", "Log sum", "Ending value on 100"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(
            portfolio_log_case().to_string(
                index=False, float_format=lambda x: f"{x:.6f}"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
