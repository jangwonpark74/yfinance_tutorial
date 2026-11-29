r"""Ask nearby Nasdaq sessions to vote on an entry

Do sessions with similar price and volume features tend to pay back the round-trip cost?

Scale the inputs before measuring distance. Use a distance-weighted vote from 35 earlier neighbors on whether the session beat fees. Enter if the vote exceeds 55%.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline vote case with the same 35 neighbors. Compare which observations
drive the two votes and why the orders differ.

Consecutive neighbors share history and their votes are not independent evidence. A simulated fill is not a broker transaction.

Theory
------
The vote estimates a particular event: did the next open-to-close move exceed the two-sided
fee hurdle? The 35 neighbors are chosen in standardized feature space and closer ones carry
more weight, so the returned probability need not equal a simple count divided by 35. Even a
strong weighted majority says nothing about how large the losing minority’s losses were. The
55% gate controls participation, not expected dollar profit or statistical confidence.

Run python examples/116_neighbor_vote.py --vote-case. In this invented case, five of
35 neighbors have the same standardized features as the query and all five beat the
fee hurdle; the other 30 did not. With scikit-learn distance weighting, a computed
zero distance gives weight only to the zero-distance neighbors. The resulting vote of
100% comes from five contributing outcomes. Equal weights give \(\tfrac5{35}\), or about 14.29%,
on those same 35 rows. This is not a calibrated 100% chance. If training only observed
one outcome class, read the probability by the fitted class label rather than assuming
a second probability column exists: all failures give a vote of zero and all successes
give one.
"""

import sys

import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Distance weighting", "QQQ dated trade ledger", 3)
TERMS = {
    "Distance weighting": "Closer historical feature vectors receive more influence than distant neighbors.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Success probability"


def fetch():
    return tr.bars("QQQ")


def decide(train, features, *, weights="distance"):
    model = make_pipeline(
        StandardScaler(), KNeighborsClassifier(n_neighbors=35, weights=weights)
    )
    model.fit(train[tr.X], train[tr.Y] > tr.HURDLE)
    probabilities = model.predict_proba(features)
    success = np.flatnonzero(model.classes_)  # True is the fee-clearing class
    vote = probabilities[:, success[0]] if success.size else np.zeros(len(features))
    return vote, vote > 0.55


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def vote_case():
    train = pd.DataFrame(0.0, index=range(35), columns=tr.X)
    train[tr.X[0]] = [0.0] * 5 + [1.0] * 30
    train[tr.Y] = [20.0] * 5 + [0.0] * 30
    query = train[tr.X].iloc[:1].copy()
    rows = []
    for name, weights in (("Distance", "distance"), ("Equal", "uniform")):
        vote, order = decide(train, query, weights=weights)
        rows.append({"Weights": name, "Neighbors": 35,
                     "Contributing neighbors": 5 if weights == "distance" else 35,
                     "Vote %": 100 * vote[0], "Order": "Yes" if order[0] else "No"})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--vote-case"]:
        print("Original synthetic teaching data | order only above 55%")
        print(vote_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
