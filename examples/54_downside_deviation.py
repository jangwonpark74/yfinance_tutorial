r"""Estimate zero-target downside deviation

What changes when only shortfalls below zero count as risk?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Square negative returns, average across all days, and compare the resulting scale with total volatility.

Change the daily target from zero to a small positive hurdle and recompute both the shortfall and the numerator.

Both Sortino ratios use a 252-observation convention. The positive hurdle is a fixed classroom assumption, not a cash-rate series.

Theory
------
How far did returns fall short of the target, counting days when nothing went wrong as well? With a
zero target, a −2% return misses by two percentage points and a positive or flat return misses by
zero. Square each miss, average over all days, then take the square root to return to daily
percentage units. One −2% day and three flat days give 1% downside deviation.

Measuring only the losing days would discard how often they occurred. If nothing falls short,
downside deviation is zero. The Sortino ratio divides reward above the target by that measure, so
the lab leaves the ratio blank rather than dividing by zero.

The second fit uses a hypothetical 5% effective annual hurdle. Convert it to daily
as \((1+0.05)^{1/252}-1\), about 1.94 bp. Subtract this daily hurdle from every
return in both parts of Sortino: annualize the mean excess by 252 and annualize the
root-mean-square shortfall by \(\sqrt{252}\). A flat day can be a shortfall against 5%, even
though the asset did not lose money. Neither ratio is a forecast or a compounded
annual return.

Use the same complete session sample for every asset. A missing return is
not a zero shortfall, and dropping it from only one series changes that
series' denominator. Reject an incomplete panel rather than comparing
different samples. The effective annual hurdle must be finite and above
−100% to define a positive gross wealth factor.

The optional synthetic case separates the size of a shortfall from how
often it happens. Both eight-session paths average +1% per session. A
falls 4% once, while B falls 3% on four sessions. Looking only at losing
sessions makes A's typical squared shortfall larger. On the full sample,
A's downside deviation is lower:
\[
D_A=\sqrt{\frac{4^2}{8}}\%,\qquad
D_B=\sqrt{\frac{4(3^2)}{8}}\%.
\]
They are about 1.41% and 2.12% per session. With the same mean excess at a
zero target, A has the higher zero-target Sortino under the lab's annualization
convention. This does not make A safer by every measure: its single worst
loss is larger. The exercise is arithmetic on two short fictional paths,
not evidence that either path has a stable risk-adjusted return.

Run `uv run --offline --no-sync python examples/54_downside_deviation.py --frequency-case`
to compare both denominators and the reported Sortino.

"""

import sys

import lab
import numpy as np
import pandas as pd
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
    if not np.isfinite(annual_hurdle) or annual_hurdle <= -1:
        raise ValueError("annual hurdle must be finite and above -100%")
    if (
        returns.empty
        or not np.isfinite(returns.to_numpy(dtype=float, na_value=np.nan)).all()
    ):
        raise ValueError("downside comparison needs a complete finite return panel")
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


def frequency_case():
    """Keep mean return fixed while changing shortfall frequency and severity."""
    returns = pd.DataFrame(
        {
            "A": [-0.04] + [0.12 / 7] * 7,
            "B": [-0.03, 0.05] * 4,
        }
    )
    below = returns.lt(0)
    conditional = np.sqrt(returns.where(below).pow(2).mean())
    _, annual_downside, sortino = downside_stats(returns, 0)
    return pd.DataFrame(
        {
            "Mean session return %": 100 * returns.mean(),
            "Shortfall sessions": below.sum(),
            "Shortfall-only RMS %": 100 * conditional,
            "All-session downside %": 100
            * annual_downside
            / np.sqrt(SESSIONS_PER_YEAR),
            "Worst session %": 100 * returns.min(),
            "Annualized Sortino (zero target)": sortino,
        }
    ).rename_axis("Synthetic path")


if __name__ == "__main__":
    if sys.argv[1:] == ["--frequency-case"]:
        print("Original synthetic data: eight sessions per path, zero hurdle.")
        print(frequency_case().to_string(float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
