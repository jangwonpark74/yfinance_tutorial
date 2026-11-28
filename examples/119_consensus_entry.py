"""Require two different forecasts to agree

What happens when either a linear or a nonlinear Apple model can veto the order?

Fit ridge and a shallow tree to the same earlier targets. The score is the smaller prediction, so both models must clear the hurdle before any shares are requested.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare the minimum with the average. Find a date when one model alone would have traded but the veto kept cash.

Agreement can reduce exposure without improving selection. Compare the trade count as well as equity. A simulated fill is not a broker transaction.

Theory
------
Taking the smaller of the ridge and tree forecasts implements an AND rule: the minimum clears
the hurdle if and only if both predictions do. For example, estimates of +25 bp and +5 bp
would average +15 bp, yet their minimum is +5 bp and the order is vetoed. This conservative
score is not a lower confidence bound. The models share training outcomes and can agree on
the same mistake; the cost of agreement can be missing good trades as well as avoiding bad
ones.
"""

import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.tree import DecisionTreeRegressor
import lab
import trade_replay as tr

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
    weaker = np.minimum(linear.predict(features), tree.predict(features))
    return weaker, weaker > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
