"""Combine noisy clues with a Gaussian Bayes classifier

When do Nasdaq momentum, volatility and volume jointly favor an intraday position?

Estimate a separate Gaussian feature distribution for winning and nonwinning sessions. Combine feature likelihoods with class frequencies, then require a 55% success probability.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Remove the highly related day and week return pair one at a time. How does that change extreme probabilities?

Conditional independence is a strong approximation for overlapping market indicators; confidence can be exaggerated. A simulated fill is not a broker transaction.

Theory
------
Bayes’ rule starts with the prior odds that a session clears costs and multiplies by how much
more likely its features are among past winners than non-winners. Gaussian naive Bayes models
each feature with a separate bell curve within each class, then multiplies the likelihoods as
if the features were conditionally independent. A daily move and a five-day move can partly
describe the same shock. Counting that evidence twice can push the estimated probability
across the entry gate without adding genuinely independent information.
"""

from sklearn.naive_bayes import GaussianNB
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Gaussian naive Bayes", "QQQ dated trade ledger", 3)
TERMS = {
    "Gaussian naive Bayes": "A classifier combining separate class-conditional feature likelihoods under an independence assumption.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Success probability"


def fetch():
    return tr.bars("QQQ")


def decide(train, features):
    model = GaussianNB().fit(train[tr.X], train[tr.Y] > tr.HURDLE)
    p = model.predict_proba(features)[:, 1]
    return p, p > 0.55


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
