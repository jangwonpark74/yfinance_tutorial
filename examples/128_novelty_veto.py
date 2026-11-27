"""Skip NVIDIA sessions unlike the training sample

What happens if the system refuses to submit its usual opening order in unfamiliar conditions?

Fit an isolation forest to training features without using returns. Its decision function measures unusual isolation; hold cash below the training contamination boundary and otherwise use the normal opening budget.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare a vetoed session with the benchmark on that date. Did the veto avoid a loss or miss a gain?

Unusual is not synonymous with bearish. The filter may remove some of the best days. These are simulated fills on historical bars, not broker transactions.
"""

from sklearn.ensemble import IsolationForest
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Isolation forest", "NVDA dated trade ledger", 3)
TERMS = {
    "Isolation forest": "A detector that tends to isolate unusual feature vectors after fewer random partitions.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Inlier score"


def fetch():
    return tr.bars("NVDA")


def decide(train, features):
    detector = IsolationForest(
        n_estimators=80, contamination=0.10, random_state=7, n_jobs=1
    ).fit(train[tr.X])
    normality = detector.decision_function(features)
    return normality, normality >= 0


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
