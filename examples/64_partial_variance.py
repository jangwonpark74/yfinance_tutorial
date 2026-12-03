"""Split the daily second moment by sign

What share of squared movement came from down days?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Accumulate squared negative and positive moves separately, then divide by total squared movement.

Compare downside share with the percentage of negative days. Why can they disagree?

Uses daily observations around zero; it is not intraday realized semivariance.

Theory
------
Did losses account for much of the size of daily moves, or were there simply many losing days? With
two +1% days and one −2% day, squaring the moves gives 1, 1 and 4 in squared percentage points. The
one loss supplied four of six units, or two thirds of the total movement by this measure.

The lab squares returns relative to zero; it doesn't subtract an average as sample variance does.
The up and down shares sum to 100% if there is any movement to divide. They describe intensity, not
the probability of the next day being up or down.

The down-day contribution to the uncentered second moment is the fraction of
down days times their mean squared return. Squaring the conditional root-mean-square
move recovers that mean square; an ordinary conditional mean cannot replace it.
Flat days count for frequency but contribute no squared movement. If no day fell,
there is no down-day RMS to estimate. If every day is flat, both movement shares
are undefined, not zero. The percentage-point gap is descriptive, not a forecast.
"""

import lab
import numpy as np
import quant_input as q

CAPABILITY = (
    "yf.download + partial variance",
    "Split the daily second moment by sign",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    squared = r.pow(2)
    down, up = r.lt(0), r.gt(0)
    total = squared.sum().replace(0, np.nan)
    down_share = 100 * squared.where(down, 0).sum() / total
    down_freq = 100 * down.mean()
    return q.by_asset(
        {
            "Down share %": down_share,
            "Up share %": 100 * squared.where(up, 0).sum() / total,
            "Down days %": down_freq,
            "Up days %": 100 * up.mean(),
            "Flat days %": 100 * r.eq(0).mean(),
            "Down share vs frequency pp": down_share - down_freq,
            "Down day RMS %": 100 * np.sqrt(squared.where(down).mean()),
            "Up day RMS %": 100 * np.sqrt(squared.where(up).mean()),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
