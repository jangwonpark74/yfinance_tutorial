r"""Skip NVIDIA sessions unlike the training sample

What happens if the system refuses to submit its usual opening order in unfamiliar conditions?

Fit an isolation forest to training features without using returns. Its decision function measures unusual isolation; hold cash below the training contamination boundary and otherwise use the normal opening budget.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --shift-case to see why freezing a training cutoff does not keep the later veto rate at 10%. Check what happens to a score exactly at zero.

Unusual is not synonymous with bearish. The filter may remove some of the best days. A simulated fill is not a broker transaction.

Theory
------
Imagine repeatedly splitting a group of past market days by their characteristics. An isolated day
can often be separated from the rest with just a few questions; a day surrounded by similar ones
usually takes more. An isolation forest uses that difference to flag unusual inputs. The cutoff is
set from the training data, not from what happened to returns afterward.

A negative score tells the rule to stay out because the day looks unfamiliar. It does not predict a
loss. The cutoff is not a quota either: if market conditions change, more than 10% of new days can
fall below the training boundary.

The signed inlier score \(d_t\) is measured relative to the fitted cutoff. The
policy, including its boundary tie, is
\[
w_t=\begin{cases}0 & d_t<0,\\1 & d_t\ge 0.\end{cases}
\]
The 10% setting is a training calibration choice, not a quota for new sessions.
The offline case supplies fictional signed scores, not a second fitted forest.
One of ten training scores is negative, but six of ten later scores are
negative with the same frozen cutoff. A score of zero is still admitted.
For comparison, forcing a single veto by taking the lowest-scored day in the
entire later block would admit five days that crossed the frozen boundary.
That retrospective rule uses future scores to set each day's decision;
it is included only as a counterexample, not a usable replay policy.
Neither veto count measures the direction or size of subsequent returns.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.ensemble import IsolationForest

CAPABILITY = ("yf.download + Isolation forest", "NVDA dated trade ledger", 3)
TERMS = {
    "Isolation forest": "A detector that tends to isolate unusual feature vectors after fewer random partitions.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Inlier score"


def fetch():
    return tr.bars("NVDA")


def admit(normality):
    return np.asarray(normality) >= 0


def decide(train, features):
    detector = IsolationForest(
        n_estimators=80, contamination=0.10, random_state=7, n_jobs=1
    ).fit(train[tr.X])
    normality = detector.decision_function(features)
    return normality, admit(normality)


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def shift_case():
    """Compare a frozen zero cutoff with a retrospective quota on invented scores."""
    training = np.array([-0.10, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18])
    later = np.array([-0.20, -0.10, 0.04, -0.40, 0.00, -0.30, 0.06, -0.05, 0.10, -0.02])
    by_quota = np.ones(len(later), dtype=bool)
    by_quota[later.argmin()] = False
    return pd.DataFrame(
        {
            "Session": np.arange(1, len(later) + 1),
            "Training score": training,
            "Training admitted": admit(training),
            "Later score": later,
            "Frozen cutoff admitted": admit(later),
            "Retrospective quota admitted": by_quota,
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--shift-case"]:
        print("Original synthetic teaching data | no returns or fitted detector")
        result = shift_case()
        print(result.to_string(index=False, float_format="{:.2f}".format))
        for label, column in (
            ("Training", "Training admitted"),
            ("Later with frozen cutoff", "Frozen cutoff admitted"),
            (
                "Later with retrospective quota (not tradable)",
                "Retrospective quota admitted",
            ),
        ):
            print(f"{label}: {(~result[column]).sum()}/{len(result)} vetoed")
    else:
        lab.run(__file__, fetch, explore)
