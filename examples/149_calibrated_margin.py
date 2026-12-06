r"""Calibrate a nonlinear margin before trading

Can an SVM confidence score be converted into an interpretable probability without using the test year?

Train a radial-basis support vector classifier on the first portion of history. Fit a separate sigmoid on its margins from a later, purged calibration block; freeze both fits.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare the success probability with the raw margin on the same ten rows. Why is a margin of 0.6 not a 60% chance? Run --ranking-case to see equal ranking but different entry decisions on six fictional sessions.

A small calibration set or changing market regime can make apparently precise probabilities unreliable. A simulated fill is not a broker transaction.

Theory
------
A support-vector classifier gives a score saying which side of its boundary a day falls on and how
strongly it leans that way. A score of 0.8 does not mean an 80% chance. To give scores a probability
scale, take a later slice of training days and fit an S-shaped curve linking their scores to how
often the session actually covered fees.

The entry rule uses that estimated probability. Calibrating on the same examples that taught the
classifier its boundary would reward it for separating cases it had already seen. Using held-back
examples is fairer, but the link between score and success can still change in the future.

ROC AUC measures the fraction of positive-negative pairs ranked correctly, counting a tie
as half. Brier loss instead compares each probability \(p_i\) to its binary outcome \(y_i\):
\[
\operatorname{Brier}(p,y)=\frac{1}{n}\sum_{i=1}^{n}(p_i-y_i)^2.
\]
In the synthetic case, a one means the fictional session cleared fees. Rescaling every
forecast to \(q_i=0.60p_i\) preserves all pairwise ranks, giving the same AUC of \(6/9\).
Brier loss rises from 0.2242 to 0.2607, and the same strict 50% cutoff selects only session 6
instead of sessions 4, 5 and 6. A strict 30% cutoff on the rescaled values restores the
original selections because \(0.60p_i>0.30\) exactly when \(p_i>0.50\).
This cutoff conversion is arithmetic, not a cutoff chosen by looking at outcomes.
The rescaling is illustrative, not the fitted sigmoid above. Rank preservation for that
sigmoid depends on the mapping being strictly increasing in the margin. None of these
scores or decisions establish profit: a binary label leaves out payoff size and fills.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

CAPABILITY = ("yf.download + Margin calibration", "NVDA dated trade ledger", 3)
TERMS = {
    "Margin calibration": "Mapping a classifier’s real-valued decision score into probabilities on separate labeled observations.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Calibrated probability"
PROBABILITY_GATE = 0.50


def fetch():
    return tr.bars("NVDA")


def decide(train, features):
    fit, calibration = tr.inner_split(train)
    svm = make_pipeline(StandardScaler(), SVC(C=1, kernel="rbf"))
    svm.fit(fit[tr.X], tr.fee_clear_labels(fit[tr.Y]))
    margin = svm.decision_function(calibration[tr.X]).reshape(-1, 1)
    sigmoid = LogisticRegression().fit(margin, tr.fee_clear_labels(calibration[tr.Y]))
    p = sigmoid.predict_proba(svm.decision_function(features).reshape(-1, 1))[:, 1]
    return p, p > PROBABILITY_GATE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def ranking_case():
    """Score two probability scales and three gates on the same invented outcomes."""
    sessions = pd.RangeIndex(1, 7)
    cleared_fees = pd.Series([0, 1, 0, 1, 0, 1], index=sessions)
    original = pd.Series([0.15, 0.30, 0.40, 0.60, 0.70, 0.85], index=sessions)
    scale = 0.60
    rescaled = scale * original
    rows = []
    for name, forecasts, cutoff in (
        ("Original", original, PROBABILITY_GATE),
        ("Rescaled, same cutoff", rescaled, PROBABILITY_GATE),
        ("Rescaled, equivalent cutoff", rescaled, scale * PROBABILITY_GATE),
    ):
        selected = forecasts.index[forecasts.gt(cutoff)]
        rows.append(
            (
                name,
                100 * cutoff,
                roc_auc_score(cleared_fees, forecasts),
                brier_score_loss(cleared_fees, forecasts),
                ", ".join(map(str, selected)),
            )
        )
    return pd.DataFrame(
        rows,
        columns=["Policy", "Cutoff %", "ROC AUC", "Brier loss", "Selected sessions"],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--ranking-case"]:
        print(
            "Original synthetic teaching data | one means cleared fees | strict probability cutoff"
        )
        print(ranking_case().to_string(index=False, float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
