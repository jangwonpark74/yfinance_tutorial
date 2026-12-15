"""Combine noisy clues with a Gaussian Bayes classifier

When do Nasdaq momentum, volatility and volume jointly favor an intraday position?

Estimate a separate Gaussian feature distribution for winning and nonwinning sessions. Combine feature likelihoods with class frequencies, then require a 55% success probability.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline likelihood case. Duplicate one observation column without changing
the underlying information. Does the calculated probability cross the order threshold?

Conditional independence is a strong approximation for overlapping market indicators; confidence can be exaggerated. A simulated fill is not a broker transaction.

Theory
------
**Update the starting odds with today’s evidence.** Begin with the historical frequency of
covering costs. Fit a bell-shaped distribution for each indicator in each outcome group.
For each indicator, compare how likely today’s reading is in the two groups. Multiply
the starting odds by each of those likelihood ratios to get the updated odds.

That multiplication assumes the indicators are independent once the outcome group is known.
Yesterday's move is also part of the five-day move. Treating the two as separate confirmations can
push the quoted chance above the entry threshold without adding a second piece of news.

Run python examples/147_bayes_evidence.py --evidence-case. On this invented balanced
training set, a single feature yields a probability of about 53.00%. Giving the same
feature a second column multiplies its likelihood ratio twice. That yields about
55.97% and crosses the 55% gate, even though no information was added. An estimated
probability is not proof that the features supply independent evidence. If a training
window has only one fee-outcome class, this lab refuses the comparison rather than
pretending both conditional distributions were estimated.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.naive_bayes import GaussianNB

CAPABILITY = ("yf.download + Gaussian naive Bayes", "QQQ dated trade ledger", 3)
TERMS = {
    "Gaussian naive Bayes": "A classifier combining separate class-conditional feature likelihoods under an independence assumption.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Success probability"


def fetch():
    return tr.bars("QQQ")


def decide(train, features, *, columns=tr.X):
    success = tr.fee_clear_labels(train[tr.Y])
    if not success.any() or success.all():
        raise ValueError(
            "Gaussian Bayes needs both fee-clearing and non-clearing training outcomes"
        )
    if not train[columns].nunique().gt(1).any():
        raise ValueError(
            "Gaussian Bayes needs variation in at least one training feature"
        )
    model = GaussianNB().fit(train[columns], success)
    p = model.predict_proba(features[columns])[:, model.classes_.tolist().index(True)]
    return p, p > 0.55


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def evidence_case():
    x = [-1.2, 0.8] * 20 + [-0.8, 1.2] * 20
    train = pd.DataFrame({"Feature": x, "Copy": x, tr.Y: [0.0] * 40 + [20.0] * 40})
    query = pd.DataFrame({"Feature": [0.3], "Copy": [0.3]})
    rows = []
    for label, columns in (("Single", ["Feature"]), ("Duplicate", ["Feature", "Copy"])):
        probability, order = decide(train, query, columns=columns)
        p = probability[0]
        rows.append(
            {
                "Evidence": label,
                "Success %": 100 * p,
                "Success odds": p / (1 - p),
                "Order": "Yes" if order[0] else "No",
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--evidence-case"]:
        print("Original synthetic teaching data | order only above 55%")
        print(evidence_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
