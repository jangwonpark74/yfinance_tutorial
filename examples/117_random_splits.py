"""Average randomized trees before buying Microsoft

Does averaging many deliberately different trees make a usable MSFT entry forecast?

Fit extremely randomized trees with different random candidate splits and average their predicted returns. Require the ensemble mean to exceed costs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare the forecast from one tree with the ensemble mean on the first five decisions. Which is more sensitive to the seed?

Averaging reduces variation between trees but cannot remove bias common to all of them. A simulated fill is not a broker transaction.

Theory
------
Extremely randomized trees deliberately try different split thresholds and subsets of
features. Averaging their leaf predictions can reduce sensitivity to the quirks of any single
partition, especially when the trees make different mistakes. A fixed seed reproduces the
partitions, not the forecasting relationship. All trees learn from the same historical
market, so 64 predictions averaged into one basis-point score are not 64 independent tests of
an edge.
"""

from sklearn.ensemble import ExtraTreesRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Extremely randomized trees", "MSFT dated trade ledger", 3)
TERMS = {
    "Extremely randomized trees": "An ensemble that averages trees built from randomized candidate feature splits.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Forest mean bp"


def fetch():
    return tr.bars("MSFT")


def decide(train, features):
    forest = ExtraTreesRegressor(
        n_estimators=64,
        max_depth=5,
        min_samples_leaf=18,
        max_features=0.75,
        random_state=7,
        n_jobs=1,
    )
    forest.fit(train[tr.X], train[tr.Y])
    bp = forest.predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
