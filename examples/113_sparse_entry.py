"""Build a sparse Apple entry signal

Can a model discard redundant inputs yet still identify sessions worth owning?

Fit Lasso on standardized predictors. The absolute-value penalty can set coefficients exactly to zero; use the remaining forecast only when it clears costs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Inspect the fitted coefficients and identify one feature removed by the penalty. Does removing it from the input change the first order?

A zero coefficient is conditional on this penalty and the other predictors, not proof that the feature is useless. A simulated fill is not a broker transaction.

Theory
------
Lasso penalizes the sum of absolute standardized slopes. Unlike a squared penalty, its sharp
corner at zero can make a fitted slope exactly zero, so an input may drop out of the forecast
entirely. With two closely related momentum features, one can survive while the other
disappears even if both carry similar information. A zero slope is not proof that the market
variable is irrelevant. It means this penalized fit did not need it to set the predicted
session return against the fee hurdle.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Lasso
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Lasso", "AAPL dated trade ledger", 3)
TERMS = {
    "Lasso": "A regression with an absolute-value coefficient penalty that can eliminate predictors entirely.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Forecast bp"


def fetch():
    return tr.bars("AAPL")


def decide(train, features):
    model = make_pipeline(StandardScaler(), Lasso(alpha=2, max_iter=5000))
    model.fit(train[tr.X], train[tr.Y])
    bp = model.predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
