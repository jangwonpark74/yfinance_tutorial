"""Measure trading against drifted holdings

Why is turnover nonzero even when an allocation target never changes?

Read the saved adjusted closes for SPY, TLT in date order.
Rebalance to equal weight every 21 observations and reconcile purchases and sales against drifted holdings.

Replace both asset return paths with the same series. What turnover remains after inception?

These are rebalance-event fractions of pre-trade wealth, not annual fund turnover disclosures. A close-to-close replay cannot size a trade at the next open.

Theory
------
Suppose you instructed your account to hold two funds 50/50. A month later the winning fund is 60%
of the account and the other is 40%. Repeating the same 50/50 instruction still requires a trade:
sell 10% of the account in one fund and buy 10% in the other. The lab counts both legs, so 20% of
wealth traded. A one-way turnover measure would say 10%.

Measure orders from what you actually own just before trading, not from last month's target. Buying
your first holdings out of cash also generates trading volume, even with no sale to match it.

A 100% purchase from cash has 100% total traded, zero matched buy/sell notional, and a 100% cash
draw. At a fully invested rebalance, matched notional is the lesser leg: a 10% sale funding a 10%
purchase matches 10%, trades 20%, and draws no net cash. Half of total traded equals matched
notional only when the legs are equal.

Synthetic execution case: run python examples/126_drift_turnover.py --execution-case
from the course root. Start at 60/40/0 in A/B/cash and request 40/60/0. A 15%
cap on half the gross risky notional scales the submitted legs to 15 each. At unchanged
prices and with no fees or flows, assume the sale fills for 15 and the buy for only 6.
The account is now 45/46/9, not the submitted 45/55/0. Gross traded is 21%, half-gross
risky turnover is 10.5%, matched notional is 6%, and cash rises by 9%. Half the absolute
weight change including cash is 15%, a different measure from the order cap. The
unfilled buy is canceled in this snapshot; do not infer real fills from daily bars.

**Worked case: overnight drift changes order size.** Run `--overnight-case`.
Start with $60 in A and $40 in B at the close. The target is 50/50. At that
close the rebalance would sell $10 of A and buy $10 of B. If it waits until
the open and A rises 10% overnight while B is flat, the unchanged holdings
are worth $66 and $40. The new target is $53 per holding, so the orders are
$13 on each side. Gross traded is $26, or about 24.53% of the $106 pre-trade
portfolio, not 26%. Both scenarios assume full fills, fractional shares
and no costs; they are not executable quotations.

The default close-to-close replay applies target weights at the start of
each modeled return interval, before that interval's price move. Its row
date labels the close that ends the interval, not a fill date or time. A
next-open sizing calculation must first mark the old shares at the open;
it cannot be reconstructed from the closing bars alone. In either replay
a positive cash draw is net buying, not a fee.
"""

import sys

import lab
import numpy as np
import pandas as pd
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
    cash_draw = cash_draw.mask(
        cash_draw.abs() < 1e-12, 0
    )  # Suppress floating-point dust.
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
    if (
        not np.isfinite([sell_capacity, buy_capacity]).all()
        or min(sell_capacity, buy_capacity) < 0
    ):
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

    return pd.DataFrame(
        [
            stage("Desired", desired_sale, desired_buy),
            stage("Submitted", submitted_sale, submitted_buy),
            stage("Filled", filled_sale, filled_buy),
        ]
    )


def overnight_case():
    """Reconcile the same 50/50 target under two fictional rebalance clocks."""
    close_values = pd.Series({"A": 60.0, "B": 40.0})
    open_values = close_values * pd.Series({"A": 1.10, "B": 1.0})
    rows = []
    for clock, before in (("Previous close", close_values), ("Next open", open_values)):
        wealth = before.sum()
        target = wealth / 2
        sold, bought = before["A"] - target, target - before["B"]
        rows.append(
            {
                "Rebalance": clock,
                "A before USD": before["A"],
                "B before USD": before["B"],
                "Pre-trade NAV USD": wealth,
                "Target each USD": target,
                "Sold USD": sold,
                "Bought USD": bought,
                "Gross traded USD": sold + bought,
                "Gross traded %": 100 * (sold + bought) / wealth,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--execution-case"]:
        print("Synthetic execution case: sold first; remaining orders canceled.")
        print(execution_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--overnight-case"]:
        print(
            "Original synthetic data: the same target before and after overnight drift."
        )
        print(overnight_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
