r"""Ask nearby Nasdaq sessions to vote on an entry

Do sessions with similar price and volume features tend to pay back the round-trip cost?

Scale the inputs before measuring distance. Use a distance-weighted vote from 35 earlier neighbors on whether the session beat fees. Enter if the vote exceeds 55%.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline vote case with the same 35 neighbors. Compare which observations
drive the two votes and why the orders differ. Run --tie-case to see why the date rule matters when the last available place is tied.

Consecutive neighbors share history and their votes are not independent evidence. A simulated fill is not a broker transaction.

Theory
------
Ask the 35 most similar earlier days a specific yes-or-no question: did the next open-to-close gain
cover both trading fees? Inputs are put on comparable scales before measuring similarity. A closer
day gets more weight, so the model's vote need not equal the fraction of all 35 that said yes.

The rule asks for a weighted vote above 55% before ordering. A majority of small gains can be
outweighed by a minority of large losses. The vote controls whether to participate; it measures
neither expected dollar profit nor confidence that the rule works.

Run python examples/116_neighbor_vote.py --vote-case. In this invented case, five of
35 neighbors have the same standardized features as the query and all five beat the
fee hurdle; the other 30 did not. With the usual inverse-distance weighting, a computed
zero distance gives weight only to the zero-distance neighbors. The resulting vote of
100% comes from five contributing outcomes. Equal weights give \(\tfrac5{35}\), or about 14.29%,
on those same 35 rows. This is not a calibrated 100% chance. If training only observed
one outcome class, the weighted vote still works: all failures give zero and all
successes give one.

When several neighbors share a computed distance, sort those neighbors by earlier
signal date before taking the first 35. Decide this tie rule without looking at
outcomes, not by whichever rows happen to come first in the file. In the optional
tie case all 36 distances are equal and nonzero. Omitting a failure gives 20 wins
in 35 (57.14%); omitting a win gives 19 in 35 (54.29%). That difference flips the
55% order decision. Take the 35 earliest dated observations, so reordering the
same records cannot deliberately or accidentally change the result.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Distance weighting", "QQQ dated trade ledger", 3)
TERMS = {
    "Distance weighting": "Closer historical feature vectors receive more influence than distant neighbors.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Success probability"


def fetch():
    return tr.bars("QQQ")


def decide(train, features, *, weights="distance"):
    if len(train) < 35 or not train.index.is_unique or train.index.hasnans:
        raise ValueError("need at least 35 uniquely dated neighbors")
    if weights not in {"distance", "uniform"}:
        raise ValueError("weights must be distance or uniform")
    train = train.sort_index()
    scaler = StandardScaler().fit(train[tr.X])
    search = NearestNeighbors(n_neighbors=len(train)).fit(scaler.transform(train[tr.X]))
    distances, candidates = search.kneighbors(scaler.transform(features))
    # Candidate indices refer to date order. Include the entire cutoff tie.
    order = np.lexsort((candidates, distances), axis=1)[:, :35]
    nearest = np.take_along_axis(candidates, order, axis=1)
    if weights == "uniform":
        influence = np.ones(nearest.shape)
    else:
        distance = np.take_along_axis(distances, order, axis=1)
        zero = distance == 0
        # Scale inverse distances by the nearest distance; votes are unchanged.
        influence = np.divide(
            distance[:, :1], distance, out=np.zeros_like(distance), where=~zero
        )
        influence = np.where(zero.any(axis=1, keepdims=True), zero, influence)
    success = tr.fee_clear_labels(train[tr.Y])[nearest]
    vote = (influence * success).sum(axis=1) / influence.sum(axis=1)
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
        rows.append(
            {
                "Weights": name,
                "Neighbors": 35,
                "Contributing neighbors": 5 if weights == "distance" else 35,
                "Vote %": 100 * vote[0],
                "Order": "Yes" if order[0] else "No",
            }
        )
    return pd.DataFrame(rows)


def tie_case():
    dates = pd.bdate_range("2024-01-02", periods=36)
    train = pd.DataFrame(0.0, index=dates, columns=tr.X)
    train[tr.X[0]] = [-1] * 18 + [1] * 18
    train[tr.Y] = [20] * 20 + [0] * 16
    query = pd.DataFrame(0.0, index=[0], columns=tr.X)
    rows = []
    for label, data in (
        ("Date order", train),
        ("Shuffled", train.sample(frac=1, random_state=1)),
    ):
        vote, order = decide(data, query)
        rows.append((label, 100 * vote[0], bool(order[0])))
    return pd.DataFrame(rows, columns=["Input order", "Vote %", "Order"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--tie-case"]:
        print("Original synthetic teaching data | 36 tied distances for 35 places")
        print(tie_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    elif sys.argv[1:] == ["--vote-case"]:
        print("Original synthetic teaching data | order only above 55%")
        print(vote_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
