r"""Learn an intraday policy for each small-cap state

Is it preferable to stay in cash in particular combinations of volatility, range and volume?

Fit three training clusters on trailing risk and volume features. Estimate the average next-session return in each training cluster, then freeze the centers and state payoffs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --state-case. Hold the state assignment fixed and remove one training outcome at a time. Which omission flips the candidate order?

A cluster ID is arbitrary. The payoff attached to a training cluster is not a stable economic regime premium. A simulated fill is not a broker transaction.

Theory
------
First sort past days by what was visible at the close: volatility, trading range and relative
volume. Don't use the next session's payoff to decide which days look alike. Only after forming the
groups does the lab attach a payoff to each one: the average following session return of its
training members.

A new day takes the payoff estimate of the nearest frozen group center. Renaming the groups doesn't
change the decision as long as their payoffs travel with them. In a small group, a single big win
can lift the average enough to permit an order; the label is no guarantee of another win.

Two hundred fifty-two labeled sessions can still contain just one distinct
feature vector. Even if their average payoff is +20 bp, the data cannot
identify three separate states. Withhold the replay rather than silently
trading on the unconditional mean. Check for at least three distinct
feature vectors and verify that all three fitted groups have training
members. Passing these checks makes the three-state calculation possible;
it does not make the groups economically meaningful.

For state \(c\) with \(n_c\) training observations and mean payoff \(\bar r_c\),
omitting an outcome \(r_j\) while holding assignments fixed yields
\[
\bar r_{c,-j}=\frac{n_c\bar r_c-r_j}{n_c-1}, \qquad n_c>1.
\]
On the fictional tape, one state has observed payoffs of −10, −10, −10 and
+90 bp. The full mean is +15 bp, higher than the strict fee hurdle of about
10.005 bp. Omitting one of the −10 bp rows raises the mean to about +23.33 bp.
Omitting the +90 bp row drops it to −10 bp, rejecting the same candidate.
A fixed state assignment does not imply a stable estimate of its payoff.

This is a training-only influence check, not a confidence interval, a refit
of the cluster centers, or a recipe for deleting large returns from the model.
It uses no new signal outcome and makes no claim about realized fills.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + State payoff", "IWM dated trade ledger", 3)
TERMS = {
    "State payoff": "The average subsequent return of the training observations assigned to one learned cluster.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "State payoff bp"


def fetch():
    return tr.bars("IWM")


def decide(train, features):
    cols = ["Vol bp", "Range bp", "Relative volume"]
    training_features = train[cols]
    if len(training_features.drop_duplicates()) < 3:
        raise ValueError(
            "three-state policy needs at least three distinct training feature vectors"
        )
    model = make_pipeline(
        StandardScaler(), KMeans(n_clusters=3, n_init=10, random_state=7)
    )
    labels = model.fit_predict(training_features)
    payoffs = train.groupby(labels)[tr.Y].mean()
    if len(payoffs) != 3:
        raise ValueError(
            "three-state policy needs training members in all three fitted states"
        )
    bp = payoffs.loc[model.predict(features[cols])].to_numpy()
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def state_case():
    """Jackknife the training mean for a single fixed, fictional state."""
    returns = pd.Series([-10, -10, -10, 90], index=pd.RangeIndex(1, 5))
    rows = []
    datasets = [("All observations", returns)]
    datasets.extend(
        (f"Omit session {session}", returns.drop(session)) for session in returns.index
    )
    for name, history in datasets:
        score = history.mean()
        rows.append((name, len(history), score, score > tr.HURDLE))
    return pd.DataFrame(rows, columns=["Case", "Training rows", SCORE, "Order"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--state-case"]:
        print(
            f"Original synthetic teaching data | fixed state assignment | hurdle {tr.HURDLE:.3f} bp"
        )
        print(state_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
