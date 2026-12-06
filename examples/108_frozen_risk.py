r"""Test frozen risk estimates on later dates

Did the mix with the least fitted risk actually fluctuate least in the holdout?

Fit minimum-variance and utility weights before the last 2023 close. Freeze the targets and compare predicted annual volatility with the realized volatility of gross daily-reset returns in 2024, alongside equal weight.

Alter the final 2024 equity price in a copy. Confirm the fitted risks and weights stay unchanged even if realized risk moves.

This tests one later period and three fixed books, not independent trials. Realized volatility ignores trading costs and does not measure all losses.

Theory
------
A covariance estimate can explain its own data without forecasting new conditions. To test it, keep the estimate and allocation fixed before inspecting later outcomes. Equal weighting provides a forecast comparison that does not require choosing the best in-sample mix.

Compare \(\hat\sigma_{fit}=\sqrt{w^\top\hat\Sigma_{fit}w}\) with \(\hat\sigma_{later}=\sqrt{252}\,s(r_{later}w)\). Apply target weights to every later interval, including the first interval from the final observed 2023 close. Cash flows and fees are not part of this volatility comparison.

**Desk check: calibration and ranking are different tests.** A book forecast at 8% and realized at 10% missed by +2 percentage points, or 1.25 times its forecast. It can still be the least volatile book if the alternatives realized 12%. Conversely, a precise forecast for one book need not rank the others correctly. Compare each pair of columns first, then rank the realized column; do not refit the weights to repair this year's miss.
"""

import lab
import modern_portfolio as m
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download · Adj Close", "Test frozen risk estimates on later dates", 3)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    train, trade, test = m.split(frame)
    rows = []
    for name, fit in m.frozen_books(train).items():
        weights = fit.loc[list(m.ASSETS)]
        realized = (test @ weights).std() * np.sqrt(m.YEAR)
        rows.append(
            {
                "Book": name,
                "Fit through": train.index[-1],
                "Trade at close": trade,
                **{f"{s} %": 100 * weights[s] for s in m.ASSETS},
                "Fit vol %": 100 * fit.vol,
                "Realized vol %": 100 * realized,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
