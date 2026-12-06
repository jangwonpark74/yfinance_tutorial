r"""Build an entry forecast in small corrections

Can shallow trees correct the systematic misses of a simple SPY forecast?

Boosting starts with a constant prediction. Each successive shallow tree fits residuals; a small learning rate limits its contribution to the trading score.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --stage-case to identify the first stage that changes the order. Compare the 30- and 60-stage forecasts from the same fit.

More boosting stages can fit noise. Testing repeatedly on 2025 spends the same holdout. A simulated fill is not a broker transaction.

Theory
------
Boosting edits a forecast in stages. Start with a constant estimate, see what it got wrong, and fit
a small tree to those remaining errors. Use only a fraction of its suggested correction: at a
learning rate of 0.04, a +5 basis-point correction adds just +0.2 basis points. The next tree works
on what's still unexplained. Compare only the final sum with trading costs. More stages can improve
the fit to earlier days without adding any new evidence about later ones.

In the offline stage case, the training outcomes are 3 bp in the low-feature group
and 11 bp in the high-feature group, 50 observations each. The starting prediction
is the overall mean, 7 bp. Each tree can recover the same group structure; it closes
4% of the remaining error at each stage. The high-group prediction after stage
\(k\) is \(11-4(0.96)^k\) bp. It is about 9.82 bp at stage 30, below the fee
hurdle, and 10.65 bp at stage 60, above it. The first order appears at stage 35.
The low-group forecast stays below the hurdle. Score the same two queries from the
same fit, before looking at any outcomes. This deliberately clean example is not
evidence for selecting the number of stages on held-out results.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.ensemble import GradientBoostingRegressor

CAPABILITY = ("yf.download + Gradient boosting", "SPY dated trade ledger", 3)
TERMS = {
    "Gradient boosting": "An additive model in which each new learner corrects errors left by earlier learners.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Boosted bp"


def fetch():
    return tr.bars("SPY")


def fit_boosting(train):
    model = GradientBoostingRegressor(
        n_estimators=60,
        learning_rate=0.04,
        max_depth=2,
        min_samples_leaf=20,
        random_state=7,
    )
    return model.fit(train[tr.X], train[tr.Y])


def decide(train, features):
    bp = fit_boosting(train).predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def stage_case():
    """Use fixed synthetic training groups; compare stages without refitting."""
    train = pd.DataFrame(0.0, index=range(100), columns=tr.X)
    train[tr.X[0]] = [-1.0] * 50 + [1.0] * 50
    train[tr.Y] = [3.0] * 50 + [11.0] * 50
    queries = train[tr.X].iloc[[0, -1]]
    model = fit_boosting(train)
    rows = []
    for stage, (low, high) in enumerate(model.staged_predict(queries), 1):
        rows.append((stage, low, high, low > tr.HURDLE, high > tr.HURDLE))
    return pd.DataFrame(
        rows,
        columns=[
            "Stage",
            "Low forecast bp",
            "High forecast bp",
            "Low order",
            "High order",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--stage-case"]:
        rows = stage_case()
        crossing = rows.loc[rows["High order"], "Stage"].iloc[0]
        print(f"Original synthetic teaching data | fee hurdle {tr.HURDLE:.3f} bp")
        print(f"First high-group order: stage {crossing}")
        print(
            rows.loc[rows.Stage.isin([30, crossing - 1, crossing, 60])].to_string(
                index=False, float_format="{:.3f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
