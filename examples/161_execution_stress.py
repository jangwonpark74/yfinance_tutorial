r"""Audit an ensemble at two execution costs

Does a seemingly usable SPY signal survive when the same decisions face more expensive fills?

Refit a ridge forecast and a shallow boosting forecast every 63 sessions. Average their predictions equally, apply the base-cost entry gate once, then replay the resulting allocations at both 5 and 15 bp per side.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Export the ledger and reconcile the final base and stressed equity. Run --fee-bridge-case to see why fewer shares can result from today’s fee or from the cash left by yesterday’s trade.

The stress test holds the signal fixed, not the number of shares. Neither cost level represents an observed broker fill or a fitted market-impact model.

Theory
------
What if exactly the same trading instructions faced higher fees? Give two accounts the same averaged
forecasts, the same base-fee entry decision and the same requested fraction of cash. Charge one 5
basis points per side and the other 15. This asks how the existing rule survives more expensive
trading, not which rule you would have chosen had you designed it for the higher fee.

The instructions match, but the share counts needn't. A larger fee can put the next whole share out
of reach today. The resulting cash balance also changes what the account can buy tomorrow. Tripling
the rate needn't triple the final dollar gap.

In the fictional two-session bridge, both books start with $10,000. On the
first session, the higher fee makes the stress book request 99 shares instead
of 100. On the second session, either fee still buys 99 shares using the base
book's starting cash. But the stress book starts with less cash from the first
session and can buy only 98. That missing share actually cushions the second
session's loss by $1.2985.

To reconcile the dollars, use base shares \(q_b\), intermediate shares
\(q_*\) (stressed fee but base starting cash), and actual stressed shares
\(q_s\). With open \(O\), close \(C\) and decimal fees per side \(f_b,f_s\),
let \(v_s=C-O-f_s(O+C)\) be stressed net P/L per share. The daily
stress-minus-base P/L is
\[
-q_b(f_s-f_b)(O+C) + (q_*-q_b)v_s + (q_s-q_*)v_s.
\]
The terms change the fee rate at fixed quantity, resize at fixed base cash,
and finally substitute the stress book's starting cash. This ordering is an
accounting convention, not a unique causal allocation; the intermediate
count is not a third self-financing portfolio. The daily differences sum to
the ending equity difference.

A whole share that exactly fits the cash budget is affordable. At a hypothetical
10.23 USD limit and 5 basis points of entry fees, one share costs 10.235115 USD.
That amount buys one share; a budget one cent lower buys none. Use the same
exact-decimal sizing rule for the actual and comparison orders. It uses the
starting cash before the current trade, not the account balance after it closes.

Separate synthetic size case: run python examples/161_execution_stress.py --impact-case
from the course root. Model one full fill with $1 million average daily dollar volume,
2% daily volatility, a coefficient of 0.5, 20 bp gross edge and a 5 bp linear charge.
For notional Q, charge a modeled impact rate of \(0.5\times2\%\times\sqrt{\frac{Q}{1{,}000{,}000\ \mathrm{USD}}}\).
Q divided by daily volume is a size-to-ADV proxy, not realized intraday participation.
The $10,000 order nets +$5 and the $40,000 order nets −$20. Quadrupling size doubles the
impact rate but multiplies dollar impact by eight. Break-even is $22,500, where impact
uses the 15 bp left after the linear charge. This prespecified shape and coefficient
are not calibrated to SPY or Korean equities. There is no separate exit leg, fill
model, spread, opportunity cost or proof of a tradable capacity limit.

**Execution-price audit.** Run `--slippage-audit` to separate worse execution
prices from higher fees. Keep forecasts, requested cash fractions, and the
5 bp fee per side fixed. For each assumed adverse rate \(s\), stress the
buy mark to \(O(1+s)\) and the sell mark to \(C(1-s)\). For positive
stress, round the buy up and the sale down to a cent. Leave the submitted
limit unchanged; if the stressed buy exceeds it, there is no fill. Each
account funds its own next order. Apply the same scenario to daily entry.

Compare absolute net return with excess versus daily entry. The latter can
improve while the strategy loses money because daily entry trades more often.
In the saved replay, 15 bp of adverse prices per side changes the strategy
from +8.55% to −1.97%, still with 35 fills, while the excess versus daily
entry widens from +17.65 to +52.43 percentage points.
That excess is neither a cash hurdle nor a risk-matched measure of alpha. The price
haircuts are counterfactual, not observed quotes, spreads, or fill probabilities.
"""

import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from math import sqrt

import lab
import pandas as pd
import trade_replay as tr
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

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


def adverse_marks(days, slippage_bp):
    """Price counterfactual, keeping the original signal close and order limit."""
    rate = Decimal(str(slippage_bp)) / 10_000
    if not rate.is_finite() or not 0 <= rate < 1:
        raise ValueError("slippage must be between zero and 10000 bp, exclusive")
    if rate == 0:
        return days
    cent = Decimal("0.01")
    change = {
        "Open USD": (1 + rate, ROUND_CEILING),
        "Close USD": (1 - rate, ROUND_FLOOR),
    }
    return days.assign(
        **{
            name: days[name].map(
                lambda price: float(
                    (Decimal(str(price)) * multiplier).quantize(cent, rounding=rounding)
                )
            )
            for name, (multiplier, rounding) in change.items()
        }
    )


def slippage_audit(frame):
    """Keep decisions and fees fixed; stress both funded books' execution marks."""
    days = explore(frame)
    rows = []
    for bp in (0, 5, 10, 15):
        marks = adverse_marks(days, bp)
        model = tr.account(marks, days["Allocation"])
        daily = tr.account(marks, [1.0] * len(marks))
        model_return = 100 * (model["Equity USD"].iloc[-1] / tr.START_USD - 1)
        daily_return = 100 * (daily["Equity USD"].iloc[-1] / tr.START_USD - 1)
        rows.append(
            (
                bp,
                tr.FEE_BP,
                model.Shares.gt(0).sum(),
                daily.Shares.gt(0).sum(),
                model_return,
                daily_return,
                model_return - daily_return,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Slippage bp/side",
            "Fee bp/side",
            "Strategy fills",
            "Daily-entry fills",
            "Strategy net %",
            "Daily-entry net %",
            "Excess vs daily entry pp",
        ],
    )


def size_impact_case():
    """Fictional single-event sizing stress, separate from the historical replay."""
    adv_usd = 1_000_000
    daily_vol = 0.02
    coefficient = 0.5
    gross_bp, linear_bp = 20, 5
    impact_scale_bp = 10_000 * coefficient * daily_vol
    break_even = adv_usd * ((gross_bp - linear_bp) / impact_scale_bp) ** 2

    rows = []
    for label, notional in (
        ("Small", 10_000),
        ("Break-even", break_even),
        ("Large", 40_000),
    ):
        size_to_adv = notional / adv_usd
        impact_bp = impact_scale_bp * sqrt(size_to_adv)
        gross, linear, impact = (
            notional * bp / 10_000 for bp in (gross_bp, linear_bp, impact_bp)
        )
        rows.append(
            {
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
            }
        )
    return pd.DataFrame(rows)


def fee_bridge_case():
    """Reconcile higher fees and changed quantities for an identical order policy."""
    days = pd.DataFrame(
        {
            "Signal close USD": [97.92, 99.61],
            "Open USD": [99.0, 100.0],
            "Close USD": [100.0, 99.0],
        }
    )
    base_fee, stress_fee = tr.FEE_BP, 15.0
    base = tr.account(days, [1, 1], fee_bp=base_fee, comparison_fee_bp=stress_fee)
    stress = tr.account(days, [1, 1], fee_bp=stress_fee)
    base_cash = base["Equity USD"].shift(fill_value=tr.START_USD)
    stress_cash = stress["Equity USD"].shift(fill_value=tr.START_USD)
    same_cash_shares = base["Comparison fee shares"]
    round_trip = days["Open USD"] + days["Close USD"]
    stress_per_share = (
        days["Close USD"] - days["Open USD"] - round_trip * stress_fee / 10_000
    )
    rate_effect = -base.Shares * (stress_fee - base_fee) / 10_000 * round_trip
    fee_sizing = (same_cash_shares - base.Shares) * stress_per_share
    cash_path = (stress.Shares - same_cash_shares) * stress_per_share
    return pd.DataFrame(
        {
            "Session": [1, 2],
            "Base starting cash USD": base_cash,
            "Stress starting cash USD": stress_cash,
            "Base shares": base.Shares,
            "Stress-fee shares at base cash": same_cash_shares,
            "Stress shares": stress.Shares,
            "Fee-rate effect USD": rate_effect,
            "Fee sizing effect USD": fee_sizing,
            "Cash-path effect USD": cash_path,
            "Net P/L difference USD": stress["Net USD"] - base["Net USD"],
            "Equity difference USD": stress["Equity USD"] - base["Equity USD"],
        }
    )


if __name__ == "__main__":
    if sys.argv[1:2] == ["--slippage-audit"]:
        sys.argv.pop(1)
        if {"--live", "--record"}.intersection(sys.argv[1:]):
            sys.exit(
                "--slippage-audit is offline; use saved, practice, or custom input."
            )
        lab.run(__file__, fetch, slippage_audit)
    elif sys.argv[1:] == ["--impact-case"]:
        print("Synthetic size impact: one full fill; not calibrated to market data.")
        print(size_impact_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--fee-bridge-case"]:
        print("Synthetic fee bridge: differences are stress minus base.")
        audit = fee_bridge_case().round(4)
        print(audit.iloc[:, :6].to_string(index=False))
        print()
        print(audit[["Session", *audit.columns[6:]]].to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
