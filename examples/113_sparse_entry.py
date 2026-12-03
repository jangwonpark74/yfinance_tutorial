"""Build a sparse Apple entry signal

Can a model discard redundant inputs yet still identify sessions worth owning?

Fit Lasso on standardized predictors. The absolute-value penalty can set coefficients exactly to zero; use the remaining forecast only when it clears costs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline duplicate-feature case. Swap only the feature order and compare
the coefficients, fitted forecasts, and first order when the inputs disagree.

A zero coefficient is conditional on this penalty and the other predictors, not proof that the feature is useless. A simulated fill is not a broker transaction.

Theory
------
What if two indicators say much the same thing about tomorrow's session? Lasso fits a return
forecast but charges for the sum of the absolute sizes of its weights after the inputs are put on
comparable scales. The penalty can push a weight all the way to zero. The forecast then stops using
that input, rather than merely giving it a smaller role.

With two similar momentum indicators, one may survive and the other vanish. That does not prove the
excluded indicator is economically irrelevant. It says this fit could do without it when estimating
whether the next session's move would cover fees.

Run python examples/113_sparse_entry.py --duplicate-case. On the invented training data,
two standardized predictors are identical. Splitting a positive slope between them
leaves both the fitted values and the sum of absolute slopes unchanged, so the solution
need not identify a unique feature. The solver in this example gives the weight to the
first column. Both fits forecast 20 bp when the inputs agree at +1. When the inputs
are +1 and −1, outside the training relationship, one still forecasts 20 bp and the
other forecasts 4 bp, on opposite sides of the same fee hurdle. No trade is filled in
this comparison; it audits the decision and shows why a zero coefficient is not an
economic verdict.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import Lasso
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Lasso", "AAPL dated trade ledger", 3)
TERMS = {
    "Lasso": "A regression with an absolute-value coefficient penalty that can eliminate predictors entirely.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Forecast bp"


def fetch():
    return tr.bars("AAPL")


def fit_lasso(train, columns):
    model = make_pipeline(StandardScaler(), Lasso(alpha=2, max_iter=5000))
    return model.fit(train[columns], train[tr.Y])


def decide(train, features):
    bp = fit_lasso(train, tr.X).predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def duplicate_case():
    """Same training rows and penalty, with only the column order changed."""
    x = pd.Series([-1.0, 1.0] * 20)
    train = pd.DataFrame({"A": x, "B": x, tr.Y: 12 + 10 * x})
    query = pd.DataFrame({"A": [1.0, 1.0], "B": [1.0, -1.0]})
    rows = []
    fitted_reference = None
    for columns in (["A", "B"], ["B", "A"]):
        model = fit_lasso(train, columns)
        fitted = model.predict(train[columns])
        if fitted_reference is None:
            fitted_reference = fitted
        beta = dict(zip(columns, model.named_steps["lasso"].coef_, strict=True))
        agree, diverge = model.predict(query[columns])
        rows.append(
            {
                "Column order": ", ".join(columns),
                "A slope bp": beta["A"],
                "B slope bp": beta["B"],
                "Max training forecast gap bp": abs(fitted - fitted_reference).max(),
                "Agree forecast bp": agree,
                "Disagree forecast bp": diverge,
                "Order on disagreement": "Yes" if diverge > tr.HURDLE else "No",
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--duplicate-case"]:
        print(f"Original synthetic teaching data | fee hurdle {tr.HURDLE:.3f} bp")
        print(
            duplicate_case().to_string(index=False, float_format=lambda v: f"{v:.3f}")
        )
    else:
        lab.run(__file__, fetch, explore)
