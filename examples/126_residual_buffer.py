"""Budget for a forecast miss using calibration residuals

How can a Nasdaq position shrink when forecast errors, rather than predicted average returns, dominate risk?

Fit ridge on an early block and estimate a one-sided overprediction buffer on later training dates. Subtract the buffer from the point forecast; risk at most 75 basis points of capital against that estimated downside.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Raise the residual percentile from 90 to 95. Compare the resulting share counts before looking at P/L.

This empirical residual buffer has no guaranteed coverage under dependent, shifting market conditions. A simulated fill is not a broker transaction.

Theory
------
Measure past overprediction as forecast minus realized return on dates not used to fit ridge.
A positive high quantile of those errors estimates how far to lower the next forecast; a
negative one is floored at zero so the “buffer” never boosts a forecast. For example, +15 bp
from the model with a 50 bp buffer becomes −35 bp before the fee allowance and exposure cap.
One buffer is shared across dates, so it can be too small precisely when market conditions
become more variable.
"""

import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Residual buffer", "QQQ dated trade ledger", 3)
TERMS = {
    "Residual buffer": "An estimate of how far a point forecast can overshoot an observed outcome, measured on later calibration data.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Buffered return bp"


def fetch():
    return tr.bars("QQQ")


def decide(train, features):
    fit, calibration = tr.inner_split(train)
    model = make_pipeline(StandardScaler(), Ridge(alpha=25)).fit(fit[tr.X], fit[tr.Y])
    over = model.predict(calibration[tr.X]) - calibration[tr.Y]
    buffer = max(0, np.quantile(over, 0.90, method="higher"))
    lower = model.predict(features) - buffer
    return lower, np.minimum(1, 75 / (np.maximum(-lower, 1) + tr.HURDLE))


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
