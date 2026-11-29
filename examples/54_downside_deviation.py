r"""Estimate zero-target downside deviation

What changes when only shortfalls below zero count as risk?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Square negative returns, average across all days, and compare the resulting scale with total volatility.

Change the daily target from zero to a small positive hurdle and recompute both the shortfall and the numerator.

Both Sortino ratios use a 252-observation convention. The positive hurdle is a fixed classroom assumption, not a cash-rate series.

Theory
------
Downside deviation measures shortfall from a chosen target, here zero. Square each
below-target return, count all other days as zero, average over all days and take the square
root. A single −2% day and three flat days have a daily downside deviation of 1%; taking the
standard deviation of only the losing days would miss the frequency altogether. With no
downside observations the Sortino denominator vanishes, so the lab does not report a finite
reward-to-downside ratio.

The second fit uses a hypothetical 5% effective annual hurdle. Convert it to daily
as \((1+0.05)^{1/252}-1\), about 1.94 bp. Subtract this daily hurdle from every
return in both parts of Sortino: annualize the mean excess by 252 and annualize the
root-mean-square shortfall by \(\sqrt{252}\). A flat day can be a shortfall against 5%, even
though the asset did not lose money. Neither ratio is a forecast or a compounded
annual return.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + downside deviation",
    "Estimate zero-target downside deviation",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


SESSIONS_PER_YEAR = 252
POSITIVE_ANNUAL_HURDLE = 0.05


def downside_stats(returns, annual_hurdle):
    daily_hurdle = np.expm1(np.log1p(annual_hurdle) / SESSIONS_PER_YEAR)
    excess = returns - daily_hurdle
    down = np.sqrt(excess.clip(upper=0).pow(2).mean() * SESSIONS_PER_YEAR)
    ratio = SESSIONS_PER_YEAR * excess.mean() / down.where(down > 0)
    return daily_hurdle, down, ratio


def explore(frame):
    r = q.returns(frame)
    _, zero_down, zero_ratio = downside_stats(r, 0)
    hurdle, hurdle_down, hurdle_ratio = downside_stats(r, POSITIVE_ANNUAL_HURDLE)
    return q.by_asset(
        {
            "Downside %": 100 * zero_down,
            "Total vol %": 100 * r.std() * np.sqrt(SESSIONS_PER_YEAR),
            "Sortino (zero target)": zero_ratio,
            "5% hurdle daily bp": 1e4 * hurdle,
            "Downside at 5% hurdle %": 100 * hurdle_down,
            "Sortino (5% hurdle)": hurdle_ratio,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
