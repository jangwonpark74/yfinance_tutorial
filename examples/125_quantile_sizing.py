"""Size SPY against a learned lower-tail move

How much capital fits a one-percent account risk budget if the next session resembles a bad historical day?

Fit a gradient-boosted conditional tenth percentile of the next session return. Translate the downside estimate plus approximate fees into an allocation capped at 100%.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Locate the day with the smallest allocation. Did the realized market loss exceed its predicted tenth-percentile loss?

A tenth percentile is not a maximum loss. The position can lose more than the target budget. These are simulated fills on historical bars, not broker transactions.
"""

import numpy as np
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
    risk_bp = np.maximum(-lower, 1) + tr.HURDLE
    return lower, np.minimum(1, 100 / risk_bp)


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
