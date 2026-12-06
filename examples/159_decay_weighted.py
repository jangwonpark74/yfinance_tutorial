r"""Weight recent Apple observations more heavily

Can a forecaster adapt gradually rather than discarding all data older than a fixed cutoff?

Use exponential training weights with a 126-session half-life. Fit the scaler and the ridge regression with those weights; refit after each 63-session evaluation block.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --weight-scale-case to separate the effect of relative weights from the effect of total weight. Then try changing the half-life from 126 to 252 at a fixed penalty per unit of weighted loss.

Recent regimes can reverse; weighting recent labels more heavily sacrifices effective sample size. A simulated fill is not a broker transaction.

Theory
------
How quickly should old evidence fade? At each fit the newest known outcome carries full weight. One
126-observation half-life back, an outcome counts half as much; another half-life back it counts a
quarter as much. There's no cliff at which a past day suddenly stops counting. Use the same weights
to measure the usual scale of the inputs and to fit the return forecast.

Do not confuse fading memory with a daily refit. The half-life says how to weigh observations when
fitting; the separate 63-session schedule says when the model actually learns new weights.

For standardized inputs \(z_i\), an unpenalized intercept \(a\), coefficient
vector \(\beta\), and positive total weight \(W=\sum_i w_i\), the ridge
objective can be written as
\[
\frac{1}{W}\sum_i w_i(y_i-a-z_i^\top\beta)^2+
\frac{\alpha}{W}\|\beta\|_2^2.
\]
A common positive multiplier on all weights leaves their relative emphasis and
the weighted scaler unchanged. With fixed \(\alpha\), it changes the penalty
relative to weighted mean error. Multiplying \(\alpha\) by that same factor
restores the original objective and prediction.

In the fictional four-row case, use one feature with values −1, +1, −1, +1
and outcomes equal to 100 times those values in basis points. At a +1 query,
quartering every weight at fixed \(\alpha=25\) cuts the forecast from 13.793
to 3.846 bp, below the fee hurdle of 10.005 bp. Quartering \(\alpha\) too
restores the original forecast. No realized query outcome is used.

An illustrative 252-row window has total weight 136.710 with a 126-session
half-life and 182.030 with a 252-session half-life. At fixed \(\alpha=25\),
the longer half-life changes relative weights and reduces \(\alpha/W\) by
about 25%. To isolate the relative-weight change, normalize each weight
vector to the same sum, or hold the ratio \(\alpha/W\) fixed. This is an
experimental control, not a recommendation to change the default model.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Exponential forgetting", "AAPL dated trade ledger", 3)
TERMS = {
    "Exponential forgetting": "Reducing the influence of older training observations by a fixed fraction per elapsed interval.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Weighted forecast bp"
HALF_LIFE = 126
ALPHA = 25


def fetch():
    return tr.bars("AAPL")


def decay_weights(count, half_life):
    age = np.arange(count - 1, -1, -1)
    return 0.5 ** (age / half_life)


def weighted_forecast(inputs, outcomes, features, weights, *, alpha):
    scale = StandardScaler().fit(inputs, sample_weight=weights)
    model = Ridge(alpha=alpha).fit(
        scale.transform(inputs), outcomes, sample_weight=weights
    )
    return model.predict(scale.transform(features))


def decide(train, features):
    weights = decay_weights(len(train), HALF_LIFE)
    bp = weighted_forecast(train[tr.X], train[tr.Y], features, weights, alpha=ALPHA)
    return bp, bp > tr.HURDLE


def weight_scale_case():
    """Keep relative training weights fixed and vary their common multiplier."""
    inputs = np.array([[-1.0], [1.0], [-1.0], [1.0]])
    outcomes = 100 * inputs[:, 0]
    query = np.array([[1.0]])
    rows = []
    for case, weight, alpha in (
        ("Unit weights", 1.0, ALPHA),
        ("Quarter weights", 0.25, ALPHA),
        ("Quarter weights and alpha", 0.25, ALPHA * 0.25),
    ):
        weights = np.full(len(inputs), weight)
        (bp,) = weighted_forecast(inputs, outcomes, query, weights, alpha=alpha)
        total = weights.sum()
        rows.append((case, total, alpha, alpha / total, bp, bp > tr.HURDLE))
    return pd.DataFrame(
        rows,
        columns=["Case", "Total weight", "Alpha", "Alpha per weight", SCORE, "Order"],
    )


def explore(frame):
    return tr.replay(frame, decide, SCORE, refit=63)


if __name__ == "__main__":
    if sys.argv[1:] == ["--weight-scale-case"]:
        print(
            f"Original synthetic teaching data | unchanged relative weights | hurdle {tr.HURDLE:.3f} bp"
        )
        print(weight_scale_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
