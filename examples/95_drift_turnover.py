"""Measure trading against drifted holdings

Why is turnover nonzero even when an allocation target never changes?

Read the saved adjusted closes for SPY, TLT in date order.
Rebalance to equal weight every 21 observations and reconcile purchases and sales against drifted holdings.

Replace both asset return paths with the same series. What turnover remains after inception?

These are rebalance-event fractions of pre-trade wealth, not annual fund turnover disclosures. The no-fee cash draw measures net purchases, not trading costs.

Theory
------
The order is the difference between desired and currently held weights, not between two
instructions issued weeks apart. If a 50/50 pair has drifted to 60/40, restoring the same
target sells 10% of wealth and buys 10%. This lab’s absolute risky-notional convention
reports 20% traded, not zero and not the one-way 10% sometimes called turnover. The initial
move from cash also consumes trading notional even though no security is sold.
A 100% purchase from cash has 100% total traded, zero matched buy/sell notional,
and a 100% cash draw. At a fully invested rebalance, matched notional is the
lesser leg: a 10% sale funding a 10% purchase matches 10%, trades 20%, and
draws no net cash. Half of total traded equals matched notional only when the
legs are equal.

Synthetic execution case: run python examples/95_drift_turnover.py --execution-case
from the course root. Start at 60/40/0 in A/B/cash and request 40/60/0. A 15%
cap on half the gross risky notional scales the submitted legs to 15 each. At unchanged
prices and with no fees or flows, assume the sale fills for 15 and the buy for only 6.
The account is now 45/46/9, not the submitted 45/55/0. Gross traded is 21%, half-gross
risky turnover is 10.5%, matched notional is 6%, and cash rises by 9%. Half the absolute
weight change including cash is 15%, a different measure from the order cap. The
unfilled buy is canceled in this snapshot; do not infer real fills from daily bars.
"""

import sys

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + drift turnover",
    "Measure trading against drifted holdings",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    r = q.returns(frame)
    dates = r.index[::21]
    targets = pd.DataFrame(0.5, index=dates, columns=r.columns)
    trades = q.account(r, targets, trade_legs=True).loc[dates] * 100
    bought, sold = trades["Bought"], trades["Sold"]
    cash_draw = bought - sold
    cash_draw = cash_draw.mask(cash_draw.abs() < 1e-12, 0)  # Suppress floating-point dust.
    return (
        pd.DataFrame(
            {
                "Drift-aware traded %": trades["Traded"],
                "Bought %": bought,
                "Sold %": sold,
                "Matched buy/sell %": trades[["Bought", "Sold"]].min(axis=1),
                "Net cash draw %": cash_draw,
                "Target-change proxy %": np.where(
                    np.arange(len(dates)) == 0, 100.0, 0.0
                ),
            },
            index=dates,
        )
        .rename_axis("Date")
        .reset_index()
    )


def execution_case(sell_capacity=15.0, buy_capacity=6.0):
    """Fictional single rebalance in units per 100 of pre-trade NAV, with no costs."""
    if not np.isfinite([sell_capacity, buy_capacity]).all() or min(sell_capacity, buy_capacity) < 0:
        raise ValueError("fill capacity must be finite and nonnegative")

    opening_a, opening_b, opening_cash = 60.0, 40.0, 0.0
    desired_sale, desired_buy = opening_a - 40, 60 - opening_b
    cap = 15.0
    desired_half_gross = (desired_sale + desired_buy) / 2
    scale = min(1, cap / desired_half_gross)
    submitted_sale, submitted_buy = desired_sale * scale, desired_buy * scale
    filled_sale = min(submitted_sale, sell_capacity)
    # Model the sale first; a buy cannot spend proceeds that did not actually arrive.
    filled_buy = min(submitted_buy, buy_capacity, opening_cash + filled_sale)

    def stage(label, sale, buy):
        cash_change = sale - buy
        gross = buy + sale
        return {
            "Stage": label,
            "Sold %": sale,
            "Bought %": buy,
            "A weight %": opening_a - sale,
            "B weight %": opening_b + buy,
            "Cash %": opening_cash + cash_change,
            "Gross traded %": gross,
            "Half-gross risky %": gross / 2,
            "Matched %": min(buy, sale),
            "Cash-inclusive change %": (gross + abs(cash_change)) / 2,
        }

    return pd.DataFrame([
        stage("Desired", desired_sale, desired_buy),
        stage("Submitted", submitted_sale, submitted_buy),
        stage("Filled", filled_sale, filled_buy),
    ])


if __name__ == "__main__":
    if sys.argv[1:] == ["--execution-case"]:
        print("Synthetic execution case: sold first; remaining orders canceled.")
        print(execution_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
