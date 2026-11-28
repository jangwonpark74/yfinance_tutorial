"""Size SPY against a learned lower-tail move

How much capital fits a one-percent account risk budget if the next session resembles a bad historical day?

Fit a gradient-boosted conditional tenth percentile of the next session return. Translate the downside estimate plus approximate fees into an allocation capped at 100%.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline risk-budget case and hold the forecast fixed. Compare the realized
loss on the forecast move and on the larger shock.

A tenth percentile is not a maximum loss. The position can lose more than the target budget. A simulated fill is not a broker transaction.

Theory
------
A lower-quantile forecast targets a return boundary rather than the average return below it.
The asymmetric training loss penalizes forecasting too high more heavily at the tenth
percentile. For sizing, suppose the lower return estimate is −200 bp. Adding roughly 10 bp of
costs puts the sizing denominator near 210 bp, so a 100 bp portfolio budget requests about
48% exposure. This is a loss scenario scaled by the requested fraction, not a guarantee that
90% of future losses stay within budget.

Run python examples/125_quantile_sizing.py --risk-budget-case. The 10,000 USD
accounts each budget a 100 USD loss under the same estimated −200 bp move. The
opening limit, entry fee and whole-share rounding keep the orders at 46 shares.
A realized −200 bp move loses 96.55 USD after both fees; a realized −500 bp move
loses about 234.49 USD. The later close does not change the order size. The loss budget
is a sizing input, not a stop order or a bound on realized losses.
"""

import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Conditional quantile", "SPY dated trade ledger", 3)
TERMS = {
    "Conditional quantile": "A percentile of the outcome distribution estimated for the current feature values.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Lower decile bp"


def fetch():
    return tr.bars("SPY")


def decide(train, features):
    model = GradientBoostingRegressor(
        loss="quantile", alpha=0.10, max_depth=2, min_samples_leaf=30, random_state=7
    )
    model.fit(train[tr.X], train[tr.Y])
    lower = model.predict(features)
    return lower, risk_fraction(lower)


def risk_fraction(lower):
    risk_bp = np.maximum(-np.asarray(lower, dtype=float), 1) + tr.HURDLE
    return np.minimum(1, 100 / risk_bp)


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def risk_budget_case():
    lower = -200.0
    loss_budget = 0.01 * tr.START_USD
    fraction = float(risk_fraction(lower))
    rows = []
    for name, close in (("At forecast", 98.0), ("Larger shock", 95.0)):
        prices = pd.DataFrame({"Signal close USD": [100.0], "Open USD": [100.0],
                               "Close USD": [close]})
        account = tr.account(prices, [fraction]).iloc[0]
        loss = -account["Net USD"]
        rows.append({
            "Scenario": name,
            SCORE: lower,
            "Allocation %": 100 * fraction,
            "Shares": int(account["Shares"]),
            "Loss budget USD": loss_budget,
            "Net loss USD": loss,
            "Above budget": "Yes" if loss > loss_budget else "No",
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--risk-budget-case"]:
        print("Original synthetic teaching data | same size before both outcomes")
        print(risk_budget_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
