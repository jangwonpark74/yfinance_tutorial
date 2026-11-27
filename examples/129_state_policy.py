"""Learn an intraday policy for each small-cap state

Is it preferable to stay in cash in particular combinations of volatility, range and volume?

Fit three training clusters on trailing risk and volume features. Estimate the average next-session return in each training cluster, then freeze the centers and state payoffs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Check whether the most profitable training state earns a positive net P/L on the test days assigned to it.

A cluster ID is arbitrary. The payoff attached to a training cluster is not a stable economic regime premium. These are simulated fills on historical bars, not broker transactions.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import lab
import trade_replay as tr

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
    model = make_pipeline(
        StandardScaler(), KMeans(n_clusters=3, n_init=10, random_state=7)
    )
    labels = model.fit_predict(train[cols])
    payoffs = train.groupby(labels)[tr.Y].mean()
    bp = payoffs.loc[model.predict(features[cols])].to_numpy()
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
