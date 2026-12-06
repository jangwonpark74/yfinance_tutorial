r"""Budget for a forecast miss using calibration residuals

How can a Nasdaq position shrink when forecast errors, rather than predicted average returns, dominate risk?

Fit ridge on an early block and estimate a one-sided overprediction buffer on later training dates. Subtract the buffer from the point forecast; risk at most 75 basis points of capital against that estimated downside.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --buffer-case to change only the residual percentile from 90 to 95. Compare the two cash allocations before any execution outcomes are known.

This empirical residual buffer has no guaranteed coverage under dependent, shifting market conditions. A simulated fill is not a broker transaction.

Theory
------
How much room should you allow for a return forecast being too optimistic? Fit ridge on early dates,
then compare its forecasts with actual returns on different, later training dates. Forecast minus
actual is the amount of overprediction. Take a high percentile of those errors as a cushion; if it
is negative, use zero instead. The cushion can lower a forecast but never raise it.

A +15 basis-point forecast with a 50 basis-point cushion becomes −35 before allowing for fees and
the position cap. One cushion is shared across dates, so it may be too small when the market becomes
more volatile.

For \(n\) sorted calibration errors \(e_i=\widehat{r}_i-r_i\), the zero-based
index for the lab's higher quantile at level \(q\) is \(k=\lceil(n-1)q\rceil\).
The buffer is \(b_q=\max(0,e_{(k)})\). At a new signal the buffered return
\(\ell_q=\widehat{r}-b_q\) determines the cash fraction:
\[
w_q=\min\!\left(1,\frac{75}{\max(-\ell_q,1)+h}\right),
\]
where \(h\) is the round-trip gross fee hurdle in basis points. The outer cap
prevents leverage; the inner one-basis-point floor prevents sizing against a
nonpositive loss estimate. The 75 bp is a model-based budget, not a loss limit.

With 12 fictional calibration errors, the 90th percentile picks the
second-largest error (50 bp); the 95th picks the largest (90 bp). At the
same +15 bp point forecast, the buffered scores are −35 and −75 bp.
The first allocation hits the 100% cash cap; the second falls to 88.23%.
On small calibration blocks, a percentile change can jump one observation
or leave the selected observation unchanged. A higher percentile is not a
promise that a corresponding fraction of future returns will clear the buffer.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Residual buffer", "QQQ dated trade ledger", 3)
TERMS = {
    "Residual buffer": "An estimate of how far a point forecast can overshoot an observed outcome, measured on later calibration data.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Buffered return bp"
RESIDUAL_LEVEL = 0.90
BUDGET_BP = 75


def fetch():
    return tr.bars("QQQ")


def residual_buffer(errors, level):
    return max(0, np.quantile(errors, level, method="higher"))


def buffered_allocation(lower_bp):
    return np.minimum(1, BUDGET_BP / (np.maximum(-lower_bp, 1) + tr.HURDLE))


def decide(train, features):
    fit, calibration = tr.inner_split(train)
    model = make_pipeline(StandardScaler(), Ridge(alpha=25)).fit(fit[tr.X], fit[tr.Y])
    over = model.predict(calibration[tr.X]) - calibration[tr.Y]
    buffer = residual_buffer(over, RESIDUAL_LEVEL)
    lower = model.predict(features) - buffer
    return lower, buffered_allocation(lower)


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def buffer_case():
    """Hold one point forecast and a fictional calibration tape fixed."""
    errors = [-40, -25, -20, -10, -5, 0, 5, 10, 20, 30, 50, 90]
    point_bp = 15
    rows = []
    for level in (RESIDUAL_LEVEL, 0.95):
        buffer = residual_buffer(errors, level)
        lower = point_bp - buffer
        rows.append(
            (
                100 * level,
                len(errors),
                point_bp,
                buffer,
                lower,
                100 * buffered_allocation(lower),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Percentile",
            "Calibration rows",
            "Point forecast bp",
            "Buffer bp",
            "Buffered return bp",
            "Allocation %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--buffer-case"]:
        print(
            "Original synthetic teaching data | same calibration errors and point forecast"
        )
        print(buffer_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
