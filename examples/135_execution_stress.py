r"""Audit an ensemble at two execution costs

Does a seemingly usable SPY signal survive when the same decisions face more expensive fills?

Refit a ridge forecast and a shallow boosting forecast every 63 sessions. Average their predictions equally, apply the base-cost entry gate once, then replay the resulting allocations at both 5 and 15 bp per side.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Export the ledger and reconcile the final base and stressed equity. Run the optional --fee-bridge-case to separate the higher per-share cost from the effect of changed share counts.

The stress test holds the signal fixed, not the number of shares. Neither cost level represents an observed broker fill or a fitted market-impact model.

Theory
------
The two accounts use the same averaged model forecasts and requested fractions, including the
entry gate calculated at the base fee. Only execution fees change. This isolates the stress
of charging more for an unchanged policy; it does not ask which policy would be optimal at
the higher fee. A new fee affects both current buying power and accumulated cash.
Consequently the whole-share counts can diverge, and tripling the per-side fee need not
triple the final dollar drag.

Run python examples/135_execution_stress.py --fee-bridge-case to reconcile two
fictional sessions. First charge the fee increase on the base share count.
Then value the change in share count at stressed net P/L per share. With
opening and closing prices \(O\) and \(C\), base and stress counts \(q_b,q_s\),
and decimal fees per side \(f_b,f_s\), the daily stress-minus-base P/L is
\[-q_b(f_s-f_b)(O+C)+(q_s-q_b)\bigl[C-O-f_s(O+C)\bigr].\]
The first term holds quantity fixed. The second includes any quantity change
from current buying power or past cash differences; it does not claim to split
those two causes. Fewer shares can cushion a loss or reduce a gain. Both books
start with the same cash, so summing the daily differences gives the ending
equity difference.

Separate synthetic size case: run python examples/135_execution_stress.py --impact-case
from the course root. Model one full fill with $1 million average daily dollar volume,
2% daily volatility, a coefficient of 0.5, 20 bp gross edge and a 5 bp linear charge.
For notional Q, charge a modeled impact rate of \(0.5\times2\%\times\sqrt{\frac{Q}{1{,}000{,}000\ \mathrm{USD}}}\).
Q divided by daily volume is a size-to-ADV proxy, not realized intraday participation.
The $10,000 order nets +$5 and the $40,000 order nets −$20. Quadrupling size doubles the
impact rate but multiplies dollar impact by eight. Break-even is $22,500, where impact
uses the 15 bp left after the linear charge. This prespecified shape and coefficient
are not calibrated to SPY or Korean equities. There is no separate exit leg, fill
model, spread, opportunity cost or proof of a tradable capacity limit.
"""

import sys
from math import sqrt

import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Cost stress test", "SPY dated trade ledger", 3)
TERMS = {
    "Cost stress test": "Replaying the same decisions at a less favorable transaction-cost assumption to assess sensitivity.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Blend bp"


def fetch():
    return tr.bars("SPY")


def decide(train, features):
    linear = make_pipeline(StandardScaler(), Ridge(alpha=50)).fit(
        train[tr.X], train[tr.Y]
    )
    boost = GradientBoostingRegressor(
        n_estimators=40, max_depth=2, min_samples_leaf=25, random_state=7
    ).fit(train[tr.X], train[tr.Y])
    bp = (linear.predict(features) + boost.predict(features)) / 2
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE, refit=63, stress=True)


def size_impact_case():
    """Fictional single-event sizing stress, separate from the historical replay."""
    adv_usd = 1_000_000
    daily_vol = 0.02
    coefficient = 0.5
    gross_bp, linear_bp = 20, 5
    impact_scale_bp = 10_000 * coefficient * daily_vol
    break_even = adv_usd * ((gross_bp - linear_bp) / impact_scale_bp) ** 2

    rows = []
    for label, notional in (("Small", 10_000), ("Break-even", break_even), ("Large", 40_000)):
        size_to_adv = notional / adv_usd
        impact_bp = impact_scale_bp * sqrt(size_to_adv)
        gross, linear, impact = (notional * bp / 10_000 for bp in (gross_bp, linear_bp, impact_bp))
        rows.append({
            "Case": label,
            "Order USD": notional,
            "Size to ADV %": 100 * size_to_adv,
            "Gross bp": gross_bp,
            "Linear fee bp": linear_bp,
            "Impact bp": impact_bp,
            "Gross USD": gross,
            "Linear fee USD": linear,
            "Impact USD": impact,
            "Net USD": gross - linear - impact,
        })
    return pd.DataFrame(rows)


def fee_bridge_case():
    """Reconcile higher fees and changed quantities for an identical order policy."""
    days = pd.DataFrame({"Signal close USD": [97.92, 100.0],
                         "Open USD": [99.0, 100.0], "Close USD": [100.0, 99.0]})
    base_fee, stress_fee = tr.FEE_BP, 15.0
    base = tr.account(days, [1, 1], fee_bp=base_fee)
    stress = tr.account(days, [1, 1], fee_bp=stress_fee)
    round_trip = days["Open USD"] + days["Close USD"]
    stress_per_share = (days["Close USD"] - days["Open USD"]
                        - round_trip * stress_fee / 10_000)
    rate_effect = -base.Shares * (stress_fee - base_fee) / 10_000 * round_trip
    size_effect = (stress.Shares - base.Shares) * stress_per_share
    return pd.DataFrame({
        "Session": [1, 2],
        "Base shares": base.Shares,
        "Stress shares": stress.Shares,
        "Fee-rate effect USD": rate_effect,
        "Share-count effect USD": size_effect,
        "Net P/L difference USD": stress["Net USD"] - base["Net USD"],
        "Equity difference USD": stress["Equity USD"] - base["Equity USD"],
    })


if __name__ == "__main__":
    if sys.argv[1:] == ["--impact-case"]:
        print("Synthetic size impact: one full fill; not calibrated to market data.")
        print(size_impact_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--fee-bridge-case"]:
        print("Synthetic fee bridge: differences are stress minus base.")
        print(fee_bridge_case().round(4).to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
