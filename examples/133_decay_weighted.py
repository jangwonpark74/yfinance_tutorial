"""Weight recent Apple observations more heavily

Can a forecaster adapt gradually rather than discarding all data older than a fixed cutoff?

Use exponential training weights with a 126-session half-life. Fit the scaler and the ridge regression with those weights; refit after each 63-session evaluation block.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Change the half-life to 252. Which historical observations gain influence even though the test dates do not change?

Recent regimes can reverse; weighting recent labels more heavily sacrifices effective sample size. A simulated fill is not a broker transaction.

Theory
------
A half-life of 126 observations means weight one for the newest labeled return, one half 126
observations back and one quarter 252 back. There is no hard cutoff. Weighting the scaler too
ensures that “one standard deviation” and the slope penalty reflect the same emphasis on
recent history as the fitting loss. A 63-session refit schedule is a separate choice: weights
alter each fit; they do not update the coefficients after every new price.
"""

import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Exponential forgetting", "AAPL dated trade ledger", 3)
TERMS = {
    "Exponential forgetting": "Reducing the influence of older training observations by a fixed fraction per elapsed interval.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Weighted forecast bp"


def fetch():
    return tr.bars("AAPL")


def decide(train, features):
    age = np.arange(len(train) - 1, -1, -1)
    w = 0.5 ** (age / 126)
    scale = StandardScaler().fit(train[tr.X], sample_weight=w)
    model = Ridge(alpha=25).fit(
        scale.transform(train[tr.X]), train[tr.Y], sample_weight=w
    )
    bp = model.predict(scale.transform(features))
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE, refit=63)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
