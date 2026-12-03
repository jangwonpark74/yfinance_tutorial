r"""Forecast next-session risk with EWMA

How does an exponentially decaying variance forecast respond to a large move?

Read the saved adjusted closes for SPY in date order.
Compare two fixed decay settings on matching target dates and print the last input date.

Find a large move. Which decay reacts more at the next observation, and which remembers it longer?

The uncentered recursion assumes negligible daily mean. The seed and chosen decay affect early estimates.

Theory
------
After a large move in either direction, should tomorrow's risk estimate rise? This rule blends the
previous estimate of daily variance with the square of today's return:
\[\sigma_{t+1}^{2}=0.94\,\sigma_t^{2}+0.06\,r_t^{2}\]. Squaring removes the sign, so a 3% rise and a
3% fall have the same effect. Starting from 1% daily volatility, the new variance is 1.48 in
percent-squared units; taking its square root gives about 1.22% daily volatility.

The updated number belongs to the next day, not the day whose move just went into it. One subsequent
move can be large or small even under a good risk forecast: its absolute size isn't the day's true
volatility.

Compare \(\lambda=0.94\) with \(\lambda=0.98\). The larger value puts 2% rather than 6% weight on
the newest squared return, so the immediate response is smaller and older shocks
decay more slowly. A shock’s weight halves after \(\frac{\log(0.5)}{\log(\lambda)}\) updates, about
11.2 and 34.3 observations respectively. Both series seed with the first squared
return and wait for 20 prior observations before printing a forecast. The dates are
observed bars, not a check against an exchange calendar. This is a fixed-parameter
comparison, not selection of the best forecast from the displayed outcomes.

Waiting for 20 inputs does not remove the effect of the seed. The optional
synthetic case begins with a 10% return followed only by 1% returns before
each forecast. Let \(k\) be the number of observed returns and express variance
in squared percentage points. Seeding the recursion with the first square
gives
\[
v_k=1+99\lambda^{k-1}.
\]
Alternatively, start with the mean of the first 20 squared returns, 5.95,
and apply the same updates from input 21 onward. This alternative uses all
first 20 observations before issuing its first forecast; it does not backfill
earlier forecasts. With decay 0.94, the two first reported volatilities are
5.62% and 2.44%; after 40 inputs they are still 3.14% and 1.56%. The slower
0.98 decay preserves more of the initial difference. Neither initialization is
declared better by this constructed tape. Choose a seed and warm-up policy
before testing and check how much it affects early risk decisions.

Run `uv run --offline --no-sync python examples/61_ewma_forecast.py --seed-case`
to compare both starts on the same information sets.

"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download + ewma forecast", "Forecast next-session risk with EWMA", 3)


def fetch():
    return q.adjusted("SPY")


def forecast_variance(returns, decay):
    return (
        returns.pow(2)
        .ewm(alpha=1 - decay, adjust=False, min_periods=20)
        .mean()
        .shift(1)
    )


def explore(frame):
    r = q.returns(frame)["SPY"]
    variance = forecast_variance(r, 0.94)
    slower_variance = forecast_variance(r, 0.98)
    last_input_date = r.index.to_series().shift(1)
    return (
        pd.DataFrame(
            {
                "Forecast daily %": 100 * np.sqrt(variance),
                "Slow forecast daily %": 100 * np.sqrt(slower_variance),
                "Absolute move %": 100 * r.abs(),
                "Last input date": last_input_date,
            }
        )
        .dropna()
        .tail(20)
        .reset_index()
    )


def seed_case():
    """Compare initialization rules at identical forecast cutoffs on a synthetic path."""
    returns = pd.Series([0.10] + [0.01] * 39 + [-0.20])
    squares = returns.pow(2)
    rows = []
    for decay in (0.94, 0.98):
        usual = forecast_variance(returns, decay)
        initialized = squares.iloc[:20].mean()
        for k in range(20, 41):
            if k > 20:
                initialized = decay * initialized + (1 - decay) * squares.iloc[k - 1]
            if k in (20, 40):
                rows.append(
                    (
                        decay,
                        k,
                        k + 1,
                        100 * np.sqrt(usual.iloc[k]),
                        100 * np.sqrt(initialized),
                    )
                )
    return pd.DataFrame(
        rows,
        columns=[
            "Decay",
            "Observed returns",
            "Forecast for return #",
            "First-square seed vol %",
            "20-return mean-square seed vol %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--seed-case"]:
        print(
            "Original synthetic data: a 10% first return, then 1% before each forecast."
        )
        print(seed_case().to_string(index=False, float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
