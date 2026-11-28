"""Give direction and risk to different models

When a directional signal is favorable, how much NVIDIA exposure can a volatile session support?

Use a classifier to decide whether to enter and a forest trained on absolute intraday moves to size the trade. A predicted 200 bp move gets half the exposure of a 100 bp move, up to the cash cap.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare the same accepted trades at full size. Does the risk model reduce large losses, or mainly reduce participation?

An average absolute move is not a loss quantile. The 100 bp budget is a sizing scale, not a guaranteed bound. A simulated fill is not a broker transaction.

Theory
------
Separate permission to trade from the size of the trade. The classifier must first favor
clearing costs. If it does, the forest’s estimated absolute move sets the size: a 200 bp
forecast gives a half-budget request under the 100 bp sizing rule. The same large move
forecast gives no order if the probability gate fails. An absolute move treats rallies and
declines alike; it is a scale estimate, not a stop distance or a bound on downside loss.
"""

import numpy as np
from sklearn.ensemble import RandomForestRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Two-stage sizing", "NVDA dated trade ledger", 3)
TERMS = {
    "Two-stage sizing": "Separating the decision to take a trade from the decision of how much capital to risk.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Predicted move bp"


def fetch():
    return tr.bars("NVDA")


def decide(train, features):
    p = tr.classifier(train, features)
    risk = RandomForestRegressor(
        n_estimators=60, max_depth=4, min_samples_leaf=20, random_state=7, n_jobs=1
    )
    risk.fit(train[tr.X], train[tr.Y].abs())
    move = risk.predict(features)
    return move, (p > 0.50) * np.minimum(1, 100 / np.maximum(1, move))


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
