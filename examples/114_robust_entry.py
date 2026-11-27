"""Downweight outliers in an NVIDIA return forecast

Should a few exceptional NVIDIA sessions dictate the next entry decision?

Fit Huber regression: small residuals receive a squared-error penalty but large residuals enter approximately linearly. Keep those large days in the ledger.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare Huber with ordinary least squares on the same dates. Separate changes to order selection from changes to costs.

Robust fitting is not downside protection; it can also downweight informative jumps. These are simulated fills on historical bars, not broker transactions.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import HuberRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Huber loss", "NVDA dated trade ledger", 3)
TERMS = {
    "Huber loss": "A loss that reduces the leverage of large prediction errors without deleting the observations.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Forecast bp"


def fetch():
    return tr.bars("NVDA")


def decide(train, features):
    model = make_pipeline(StandardScaler(), HuberRegressor(epsilon=1.35, max_iter=1000))
    model.fit(train[tr.X], train[tr.Y])
    bp = model.predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
