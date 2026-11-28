"""Calibrate a nonlinear margin before trading

Can an SVM confidence score be converted into an interpretable probability without using the test year?

Train a radial-basis support vector classifier on the first portion of history. Fit a separate sigmoid on its margins from a later, purged calibration block; freeze both fits.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare the success probability with the raw margin on the same ten rows. Why is a margin of 0.6 not a 60% chance?

A small calibration set or changing market regime can make apparently precise probabilities unreliable. A simulated fill is not a broker transaction.

Theory
------
The support-vector model produces a signed margin, not a probability measured in percent. A
separate sigmoid maps margins to observed frequencies of clearing costs in a later slice of
training history. This can change which margins cross a 50% probability gate without changing
the underlying SVM fit. Using the same dates to fit the separator and calibrate it would let
its in-sample separation stand in for out-of-sample reliability. The reserved calibration
slice does not eliminate future shifts in that mapping.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Margin calibration", "NVDA dated trade ledger", 3)
TERMS = {
    "Margin calibration": "Mapping a classifier’s real-valued decision score into probabilities on separate labeled observations.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Calibrated probability"


def fetch():
    return tr.bars("NVDA")


def decide(train, features):
    fit, calibration = tr.inner_split(train)
    svm = make_pipeline(StandardScaler(), SVC(C=1, kernel="rbf"))
    svm.fit(fit[tr.X], fit[tr.Y] > tr.HURDLE)
    margin = svm.decision_function(calibration[tr.X]).reshape(-1, 1)
    sigmoid = LogisticRegression().fit(margin, calibration[tr.Y] > tr.HURDLE)
    p = sigmoid.predict_proba(svm.decision_function(features).reshape(-1, 1))[:, 1]
    return p, p > 0.50


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
