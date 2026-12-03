"""Compress correlated inputs before fitting Nasdaq returns

Do three broad combinations of inputs carry enough information to drive a trade?

Standardize and rotate the six features into principal components learned in training. Regress returns on just the first three components, then compare the forecast with the fee hurdle.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --variance-case. Two fictional sessions look identical to the first three components, but their next-session returns are opposite. Does keeping all six change the order?

PCA preserves feature variation, not predictability. A low-variance component can contain useful information. A simulated fill is not a broker transaction.

Theory
------
Six market indicators can repeat much of the same information. Principal component analysis (PCA)
combines the standardized inputs into directions, keeping the three with the most variation in
training. Ridge then predicts returns using only those three summaries. Two days that look identical
in the summaries get the same prediction, whatever the other three directions say.

PCA chose what moves most, not what predicts returns best. A small difference between two otherwise
similar indicators may be quiet but useful. Once that direction is discarded, the return model can't
recover it.

In the worked case, each of three feature pairs usually moves together.
Most of the training variation comes from those shared moves. Only the
small difference inside the first pair predicts the fictional next-session
return. On two new rows, hold the shared moves fixed and reverse that
difference. The three-component model scores both near zero. The full
rotation sees the difference and puts only the positive case above the
fee hurdle.

Both fits use the same 64 training rows, standardization and ridge
penalty. Compare the displayed training variance with the forecast errors
on the same two held-out rows. This intentionally constructed example
illustrates a failure mode, not evidence that six components improve the
QQQ replay or that the synthetic orders are fills.
"""

import sys
from itertools import product

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = (
    "yf.download + Principal component regression",
    "QQQ dated trade ledger",
    3,
)
TERMS = {
    "Principal component regression": "Fitting a prediction model to a reduced set of uncorrelated directions learned from training predictors.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Component forecast bp"


def fetch():
    return tr.bars("QQQ")


def fit_components(train, components):
    model = make_pipeline(
        StandardScaler(), PCA(n_components=components), Ridge(alpha=25)
    )
    return model.fit(train[tr.X], train[tr.Y])


def decide(train, features):
    bp = fit_components(train, 3).predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def variance_case():
    """Isolate low-variance signal with two held-out synthetic rows."""

    def paired_inputs(shared, differences):
        # Each pair moves together except for a small opposite shift.
        paired = np.stack((shared + differences, shared - differences), axis=-1)
        return pd.DataFrame(paired.reshape(-1, 6), columns=tr.X)

    grid = np.array(list(product((-1.0, 1.0), repeat=6)))
    scales = np.array([0.25, 0.20, 0.15])
    train = paired_inputs(grid[:, :3], grid[:, 3:] * scales)
    train[tr.Y] = 60 * grid[:, 3]

    # Shared moves are identical, and these rows did not occur in training.
    candidates = paired_inputs(
        np.full((2, 3), 0.5), np.array([[-0.25, 0, 0], [0.25, 0, 0]])
    )
    outcomes = np.array([-60.0, 60.0])
    reports = []
    for count in (3, 6):
        model = fit_components(train, count)
        forecasts = model.predict(candidates)
        reports.append(
            pd.DataFrame(
                {
                    "Components": count,
                    "Training variance kept %": 100
                    * model.named_steps["pca"].explained_variance_ratio_.sum(),
                    "Fictional return bp": outcomes,
                    SCORE: forecasts,
                    "Absolute error bp": np.abs(outcomes - forecasts),
                    "Order": forecasts > tr.HURDLE,
                }
            )
        )
    return pd.concat(reports, ignore_index=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--variance-case"]:
        print(
            f"Original synthetic teaching data | 64 training rows | hurdle {tr.HURDLE:.3f} bp"
        )
        print(variance_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
