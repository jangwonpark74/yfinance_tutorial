"""Trade with a covariance-aware class boundary

Does accounting for correlated predictors change which small-cap sessions are worth buying?

Use shrinkage linear discriminant analysis to estimate class centers and a shared covariance matrix. It measures separation along directions that account for correlations.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Remove covariance shrinkage and compare which near-threshold ticket changes first.

A common covariance matrix for winners and losers is a simplifying assumption, not a property guaranteed by markets. A simulated fill is not a broker transaction.

Theory
------
Suppose two indicators usually rise together. Seeing both rise is less surprising than seeing one
rise while the other falls. Linear discriminant analysis uses that pattern when it compares today
with two groups of past days: sessions that beat fees and sessions that didn't. It compares each
group's center using a shared estimate of how the indicators vary together.

Shrinkage stabilizes that estimate so tiny differences between nearly duplicate inputs don't
dominate the comparison. The model uses a straight decision boundary and the rule requests a trade
only above a 52% estimated chance. Neither the line nor the cutoff proves markets fall into two
cleanly separated groups.
"""

from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Discriminant analysis", "IWM dated trade ledger", 3)
TERMS = {
    "Discriminant analysis": "Classification by class means and a covariance-aware measure of separation.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Success probability"


def fetch():
    return tr.bars("IWM")


def decide(train, features):
    model = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
    model.fit(train[tr.X], tr.fee_clear_labels(train[tr.Y]))
    p = model.predict_proba(features)[:, 1]
    return p, p > 0.52


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
