r"""Give direction and risk to different models

When a directional signal is favorable, how much NVIDIA exposure can a volatile session support?

Use a classifier to decide whether to enter and a forest trained on absolute intraday moves to size the trade. A predicted 200 bp move gets half the exposure of a 100 bp move, up to the cash cap.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --sizing-case to compare risk-sized and full-size books with the same entry gate. Separate accepted signals from actual fills.

An average absolute move is not a loss quantile. The 100 bp budget is a sizing scale, not a guaranteed bound. A simulated fill is not a broker transaction.

Theory
------
Ask two questions in order: “Is the next session likely enough to cover fees?” and, only if yes,
“How much cash should be exposed?” A classifier answers the first. A second model estimates the size
of the move, ignoring its direction. For an estimated move of 200 basis points, the rule uses half
the cash budget under its 100 basis-point sizing scale. If the first model says no, that same size
estimate leads to no order. A size forecast is not a stop or a limit on what the investor can lose.

Write the classifier's probability of clearing fees as \(p_t\) and the expected
absolute move in basis points as \(m_t\). Compare the two policies at a common
entry gate:
\[
a_t=\mathbf{1}_{\{p_t>0.50\}},\qquad
w_t^{\mathrm{sized}}=a_t\min\!\left(1,\frac{100}{\max(1,m_t)}\right),
\qquad w_t^{\mathrm{full}}=a_t.
\]
The comparator is not the daily-entry benchmark: it accepts exactly the same
signals as the sized book. Each policy compounds from its own cash and rounds
to whole shares at the same opening limit. A matching signal does not guarantee
a matching fill: an opening gap can block both, and a small budget can round to
zero shares in just one book.

The optional case holds four fictional forecasts and execution bars fixed. An
accepted loss and an accepted gain both fill; the sized book reduces the dollar
loss but captures less of the dollar gain. A third accepted signal gaps above
the limit and fills neither book, and the signal exactly at 50% stays in cash.
The comparison attributes differences to sizing and its effect on available
cash, not to different model predictions. It is not evidence of better returns
or risk-adjusted performance.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.ensemble import RandomForestRegressor

CAPABILITY = ("yf.download + Two-stage sizing", "NVDA dated trade ledger", 3)
TERMS = {
    "Two-stage sizing": "Separating the decision to take a trade from the decision of how much capital to risk.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Predicted move bp"


def fetch():
    return tr.bars("NVDA")


def size_fraction(probability, predicted_move_bp):
    return (probability > 0.50) * np.minimum(1, 100 / np.maximum(1, predicted_move_bp))


def decide(train, features):
    p = tr.classifier(train, features)
    risk = RandomForestRegressor(
        n_estimators=60, max_depth=4, min_samples_leaf=20, random_state=7, n_jobs=1
    )
    risk.fit(train[tr.X], train[tr.Y].abs())
    move = risk.predict(features)
    return move, size_fraction(p, move)


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def sizing_case():
    """Compare two funded books on one original synthetic signal and price tape."""
    days = pd.DataFrame(
        {
            "Signal close USD": [100] * 4,
            "Open USD": [100, 100, 103, 100],
            "Close USD": [97, 105, 104, 109],
        }
    )
    probability = np.array([0.60, 0.60, 0.60, 0.50])
    move_bp = np.array([200, 400, 200, 100])
    accepted = probability > 0.50
    weight = size_fraction(probability, move_bp)
    sized = tr.account(days, weight)
    full = tr.account(days, accepted)
    return pd.DataFrame(
        {
            "Session": np.arange(1, len(days) + 1),
            "Probability %": 100 * probability,
            "Accepted": accepted,
            "Sized allocation %": 100 * weight,
            "Sized shares": sized.Shares,
            "Full shares": full.Shares,
            "Sized net USD": sized["Net USD"],
            "Full net USD": full["Net USD"],
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--sizing-case"]:
        print("Original synthetic teaching data | same entry signals, different sizes")
        print(sizing_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
