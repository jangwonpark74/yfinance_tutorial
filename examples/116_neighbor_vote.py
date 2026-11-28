"""Ask nearby Nasdaq sessions to vote on an entry

Do sessions with similar price and volume features tend to pay back the round-trip cost?

Scale the inputs before measuring distance. Use a distance-weighted vote from 35 earlier neighbors on whether the session beat fees. Enter if the vote exceeds 55%.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Use equal instead of distance weights. Inspect a date whose action changes rather than comparing only the final balances.

Consecutive neighbors share history and their votes are not independent evidence. A simulated fill is not a broker transaction.

Theory
------
The vote estimates a particular event: did the next open-to-close move exceed the two-sided
fee hurdle? The 35 neighbors are chosen in standardized feature space and closer ones carry
more weight, so the returned probability need not equal a simple count divided by 35. Even a
strong weighted majority says nothing about how large the losing minority’s losses were. The
55% gate controls participation, not expected dollar profit or statistical confidence.
"""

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


def decide(train, features):
    model = make_pipeline(
        StandardScaler(), KNeighborsClassifier(n_neighbors=35, weights="distance")
    )
    model.fit(train[tr.X], train[tr.Y] > tr.HURDLE)
    p = model.predict_proba(features)[:, 1]
    return p, p > 0.55


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
