"""Build an entry forecast in small corrections

Can shallow trees correct the systematic misses of a simple SPY forecast?

Boosting starts with a constant prediction. Each successive shallow tree fits residuals; a small learning rate limits its contribution to the trading score.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Cut the number of stages in half and compare the first changed decision. Are the changes clustered around the fee hurdle?

More boosting stages can fit noise. Testing repeatedly on 2025 spends the same holdout. A simulated fill is not a broker transaction.

Theory
------
Boosting builds an additive forecast rather than averaging independent trees. Under squared
error, the next shallow tree tries to explain what the current forecast missed. With a
learning rate of 0.04, a fitted residual correction of +5 bp adds just +0.2 bp to the running
forecast. Only the sum is compared with costs. Later stages can learn useful nonlinear
corrections or fit historical noise; more stages are not new observations.
"""

from sklearn.ensemble import GradientBoostingRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Gradient boosting", "SPY dated trade ledger", 3)
TERMS = {
    "Gradient boosting": "An additive model in which each new learner corrects errors left by earlier learners.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Boosted bp"


def fetch():
    return tr.bars("SPY")


def decide(train, features):
    model = GradientBoostingRegressor(
        n_estimators=60,
        learning_rate=0.04,
        max_depth=2,
        min_samples_leaf=20,
        random_state=7,
    )
    model.fit(train[tr.X], train[tr.Y])
    bp = model.predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
