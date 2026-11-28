"""Read an IWM decision tree as a trading rule

Which combinations of volume and market movement lead a small-cap tree to take a position?

Grow a depth-three regression tree with at least 40 training days per terminal group. Each new close inherits the mean next-session return of its training group.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Find two signals with identical forecasts. Explain why the share counts or net outcomes can still differ.

A price just across a learned split can produce a different order even if conditions barely change. A simulated fill is not a broker transaction.

Theory
------
A regression tree partitions the input space into groups and predicts the average
next-session return among training dates in the corresponding terminal group, or leaf. Two
quite different dates that reach the same leaf get exactly the same forecast, while a tiny
change across a split can change the order decision abruptly. The minimum leaf size keeps a
single spectacular day from forming its own rule; it does not make the leaf average a
guaranteed return or a probability.
"""

from sklearn.tree import DecisionTreeRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Terminal leaf", "IWM dated trade ledger", 3)
TERMS = {
    "Terminal leaf": "The final group of training observations reached by following a tree’s split rules.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Leaf mean bp"


def fetch():
    return tr.bars("IWM")


def decide(train, features):
    tree = DecisionTreeRegressor(max_depth=3, min_samples_leaf=40, random_state=7)
    tree.fit(train[tr.X], train[tr.Y])
    leaf_mean = tree.predict(features)
    return leaf_mean, leaf_mean > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
