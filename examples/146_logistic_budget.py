"""Turn a probability into a position budget

Must a probability model always choose between all cash and a fully invested account?

Estimate the chance of beating fees. Map probability above 50% into a graded budget: 55% permits a quarter allocation, and 70% or higher permits the full budget.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline budget case. Reconcile the unspent budget to whole-share rounding,
a better opening price, or an order that expires.

The scaling rule is a teaching assumption, not a calibrated utility optimum. A simulated fill is not a broker transaction.

Theory
------
A 60% probability is not an instruction to invest 60% of your money. First the model estimates how
likely the next session is to beat fees. Then a separate rule decides what fraction of cash to
offer: none at 50%, half at 60%, all at 70% or higher, with a straight line between the endpoints.
This schedule is a design choice, not an optimal bet calculated from win and loss sizes. Whole-share
rounding or an open above the limit can leave actual exposure below the request. Sometimes no shares
are bought.

Run python examples/146_logistic_budget.py --budget-case. At a 55% forecast a 10,000 USD
account budgets 2,500 USD. A 102 USD opening limit plus the entry fee permits 24
shares, reserving 2,449.224 USD. If the open is 100 USD, the fill spends 2,401.20 USD
including the entry fee, or 24.012% of starting cash. The unspent budget is the
50.776 USD left by rounding plus 48.024 USD released because the fill was cheaper.
An above-limit open releases the whole reservation; very small positive budgets
may fail to reserve even one share. Each synthetic ticket starts with the same cash.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr

CAPABILITY = ("yf.download + Probability sizing", "MSFT dated trade ledger", 3)
TERMS = {
    "Probability sizing": "A mapping from a forecast probability into the fraction of cash made available to an order.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Success probability"


def fetch():
    return tr.bars("MSFT")


def decide(train, features):
    p = tr.classifier(train, features)
    return p, cash_fraction(p)


def cash_fraction(probability):
    p = np.asarray(probability, dtype=float)
    return np.where(p >= 0.70, 1.0, np.clip((p - 0.50) / 0.20, 0, 1))


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def budget_case():
    rows = []
    fee = tr.FEE_BP / 10_000
    for name, p, opening in (
        ("Cheaper open", 0.55, 100.0),
        ("Above limit", 0.55, 103.0),
        ("Below one share", 0.501, 100.0),
    ):
        fraction = float(cash_fraction(p))
        prices = pd.DataFrame(
            {"Signal close USD": [100.0], "Open USD": [opening], "Close USD": [opening]}
        )
        ticket = tr.account(prices, [fraction]).iloc[0]
        budget = tr.START_USD * fraction
        reserved = ticket["Requested"] * ticket["Limit USD"] * (1 + fee)
        spent = ticket["Shares"] * opening * (1 + fee)
        rows.append(
            {
                "Case": name,
                "Budget USD": budget,
                "Requested": int(ticket["Requested"]),
                "Filled": int(ticket["Shares"]),
                "Reserved USD": reserved,
                "Spent USD": spent,
                "Spent % of cash": 100 * spent / tr.START_USD,
                "Rounding USD": budget - reserved,
                "Released USD": reserved - spent,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--budget-case"]:
        print("Original synthetic teaching data | entry spending includes the buy fee")
        print(budget_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
