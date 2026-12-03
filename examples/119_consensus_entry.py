"""Require two different forecasts to agree

What happens when either a linear or a nonlinear Apple model can veto the order?

Fit ridge and a shallow tree to the same earlier targets. The score is the smaller prediction, so both models must clear the hurdle before any shares are requested.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline veto case and trace the missed gain and the avoided loss. Does the
rule with the higher win rate on filled tickets also have the higher total net P/L?

Agreement can reduce exposure without improving selection. Compare the trade count as well as equity. A simulated fill is not a broker transaction.

Theory
------
Imagine one model forecasting a 25 basis-point rise and another forecasting only 5. Their average is
15, but this rule gives either model a veto. It takes the smaller forecast, 5, and compares it with
the trading costs. An order therefore requires both to clear the hurdle. The smaller number is not a
statistical lower bound: the models learned from the same outcomes and can be wrong together. A veto
may avoid a loss or miss a profitable trade.

Run python examples/119_consensus_entry.py --veto-case to hold forecasts, costs and
execution assumptions fixed while changing only the decision rule. Three separate
synthetic tickets each start with the same cash. The average forecast sends all
three orders. The minimum sends one: it avoids a losing ticket but also misses a
larger winning ticket. Its win rate rises from two-thirds to 100%, yet total net
P/L across the tickets falls. This compares two entry rules, not a continuous account
or a risk-matched comparison; no outcomes are used to decide which tickets to send.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

CAPABILITY = ("yf.download + Model veto", "AAPL dated trade ledger", 3)
TERMS = {
    "Model veto": "A rule allowing either predictor to reject an entry even if the other one is favorable.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Weaker forecast bp"


def fetch():
    return tr.bars("AAPL")


def decide(train, features):
    linear = make_pipeline(StandardScaler(), Ridge(alpha=50)).fit(
        train[tr.X], train[tr.Y]
    )
    tree = DecisionTreeRegressor(max_depth=3, min_samples_leaf=35, random_state=7).fit(
        train[tr.X], train[tr.Y]
    )
    weaker, _ = couple(linear.predict(features), tree.predict(features))
    return weaker, weaker > tr.HURDLE


def couple(linear, tree):
    return np.minimum(linear, tree), (linear + tree) / 2


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def veto_case():
    """Compare independently funded tickets with identical execution inputs."""
    linear, tree = np.array([20.0, 25.0, 5.0]), np.array([20.0, 5.0, 25.0])
    weaker, mean = couple(linear, tree)
    rows = []
    for i, (name, close) in enumerate(
        (("Common win", 100.3), ("Missed gain", 100.6), ("Avoided loss", 99.8))
    ):
        orders = (weaker[i] > tr.HURDLE, mean[i] > tr.HURDLE)
        day = pd.DataFrame(
            {"Signal close USD": [100.0], "Open USD": [100.0], "Close USD": [close]}
        )
        veto, average = (tr.account(day, [order]).iloc[0] for order in orders)
        rows.append(
            {
                "Case": name,
                "Linear bp": linear[i],
                "Tree bp": tree[i],
                "Minimum bp": weaker[i],
                "Average bp": mean[i],
                "Veto shares": int(veto["Shares"]),
                "Average shares": int(average["Shares"]),
                "Veto net USD": veto["Net USD"],
                "Average net USD": average["Net USD"],
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--veto-case"]:
        table = veto_case()
        print("Original synthetic teaching data | each ticket funded separately")
        print(table.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
        for rule in ("Veto", "Average"):
            count = table[f"{rule} shares"].gt(0).sum()
            net = table[f"{rule} net USD"]
            print(
                f"{rule}: {net.gt(0).sum()}/{count} wins, total net USD {net.sum():.2f}"
            )
    else:
        lab.run(__file__, fetch, explore)
