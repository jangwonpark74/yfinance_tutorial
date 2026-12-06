"""Read an IWM decision tree as a trading rule

Which combinations of volume and market movement lead a small-cap tree to take a position?

Grow a depth-three regression tree with at least 40 training days per terminal group. Each new close inherits the mean next-session return of its training group.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline leaf case. Compare two signals just across a split, then compare two
signals with the same forecast but different opening prices.

A price just across a learned split can produce a different order even if conditions barely change. A simulated fill is not a broker transaction.

Theory
------
Think of the tree as a short series of yes-or-no questions about a day. At the end of a branch, it
forecasts the average next-session return of the training days that reached the same endpoint,
called a leaf. Two different-looking days in one leaf get exactly the same forecast; a small change
that crosses a split can change the order decision abruptly.

Requiring at least 40 training days per leaf stops one spectacular day from becoming a rule of its
own. The leaf value is an average return, not a success probability or a promised payoff.

Run python examples/141_tree_leaf.py --leaf-case. The invented tree splits on relative
volume at 1.00, with 40 training observations per leaf. At 0.99 it forecasts 6 bp and
at 1.01 it forecasts 18 bp, so a small input change flips the order around the same
10.005 bp hurdle. Two otherwise independent tickets above the split each start with
the same cash and signal close. One opens at 100 and fills; the other opens at 103,
above its 102 limit, and expires. The predicted leaf mean controls the order, not the fill.
The training count is support for the leaf, not a prediction interval.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.tree import DecisionTreeRegressor

CAPABILITY = ("yf.download + Terminal leaf", "IWM dated trade ledger", 3)
TERMS = {
    "Terminal leaf": "The final group of training observations reached by following a tree’s split rules.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Leaf mean bp"


def fetch():
    return tr.bars("IWM")


def fit_tree(train):
    tree = DecisionTreeRegressor(max_depth=3, min_samples_leaf=40, random_state=7)
    return tree.fit(train[tr.X], train[tr.Y])


def decide(train, features):
    leaf_mean = fit_tree(train).predict(features)
    return leaf_mean, leaf_mean > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def leaf_case():
    """Separate a learned split, an order, and a fill using invented inputs."""
    train = pd.DataFrame(0.0, index=range(80), columns=tr.X)
    train["Relative volume"] = [0.75] * 40 + [1.25] * 40
    train[tr.Y] = [6.0] * 40 + [18.0] * 40
    tree = fit_tree(train)
    features = pd.DataFrame(0.0, index=range(3), columns=tr.X)
    features["Relative volume"] = [0.99, 1.01, 1.01]
    forecasts = tree.predict(features)
    support = tree.tree_.n_node_samples[tree.apply(features)]
    rows = []
    for i, (name, opening) in enumerate(
        (("Below split", 100.0), ("Above split", 100.0), ("Above limit", 103.0))
    ):
        order = forecasts[i] > tr.HURDLE
        # Each single-session replay starts with the same cash.
        day = pd.DataFrame(
            {
                "Signal close USD": [100.0],
                "Open USD": [opening],
                "Close USD": [opening + 1.0],
            }
        )
        ticket = tr.account(day, [order]).iloc[0]
        rows.append(
            {
                "Case": name,
                "Root split": tree.tree_.threshold[0],
                "Relative volume": features.at[i, "Relative volume"],
                "Leaf train N": int(support[i]),
                SCORE: forecasts[i],
                "Order": "Yes" if order else "No",
                "Limit USD": ticket["Limit USD"],
                "Open USD": opening,
                "Shares": int(ticket["Shares"]),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--leaf-case"]:
        print(f"Original synthetic teaching data | fee hurdle {tr.HURDLE:.3f} bp")
        print(leaf_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
