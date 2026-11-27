"""Compress correlated inputs before fitting Nasdaq returns

Do three broad combinations of inputs carry enough information to drive a trade?

Standardize and rotate the six features into principal components learned in training. Regress returns on just the first three components, then compare the forecast with the fee hurdle.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Try two instead of three components. Inspect which high-volume sessions switch from cash to invested.

PCA preserves feature variation, not predictability. A low-variance component can contain useful information. These are simulated fills on historical bars, not broker transactions.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
import lab
import trade_replay as tr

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


def decide(train, features):
    model = make_pipeline(StandardScaler(), PCA(n_components=3), Ridge(alpha=25))
    model.fit(train[tr.X], train[tr.Y])
    bp = model.predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
