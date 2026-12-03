"""Average randomized trees before buying Microsoft

Does averaging many deliberately different trees make a usable MSFT entry forecast?

Fit extremely randomized trees with different random candidate splits and average their predicted returns. Require the ensemble mean to exceed costs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare the forecast from one tree with the ensemble mean on the first five decisions. Which is more sensitive to the seed?

Averaging reduces variation between trees but cannot remove bias common to all of them. A simulated fill is not a broker transaction.

Theory
------
One decision tree can change its answer sharply at a single dividing line. Here 64 trees try
different input combinations and randomly proposed dividing lines, then average their predicted
next-session returns. If their mistakes differ, one tree's odd choice matters less. The rule
compares that one average return with the cost hurdle. A fixed random seed lets another reader
reproduce the calculation; it doesn't turn the same market history into 64 independent tests.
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
