r"""Reconcile six terms to portfolio variance

Where does portfolio risk come from when three individual volatilities do not add up?

Use the sample covariance of the aligned returns. List each diagonal term once and each distinct cross term twice for the 50/30/20 policy.

Sum the six terms and compare with the sample variance of the daily portfolio return in Lab 80, annualized in the same units.

A negative covariance term offsets variance; it is not a negative standalone variance or a guaranteed hedge.

Theory
------
**Count every pair twice.** Three assets give three individual variance terms and three
distinct pairs. Each pair appears on both sides of the covariance matrix’s diagonal. If you
list SPY and TLT together only once, double their weighted covariance to include both entries.

The identity is \(\sigma_p^2=\sum_i w_i^2\sigma_i^2+2\sum_{i<j}w_iw_j\sigma_{ij}\). Multiplying annual decimal variance by 10,000 expresses it in squared percentage points. Take the square root only after summing.

**Desk check: price a change in the hedge.** Suppose annual stock and bond volatilities are 15% and 10%. If their correlation rises by 0.10, the increment to variance at 50% stock and 30% bonds is \(2(0.5)(0.3)(15)(10)(0.10)=4.5\) squared percentage points. Add that to the original variance before taking the square root. A 4.5-point change in variance is not a 4.5-point change in volatility.
"""

import lab
import modern_portfolio as m
import pandas as pd
import yfinance as yf

CAPABILITY = (
    "yf.download · group_by='ticker'",
    "Reconcile six terms to portfolio variance",
    3,
)


def fetch():
    bars = lab.check(
        yf.download(
            list(m.ASSETS),
            start="2023-01-01",
            end="2025-01-01",
            interval="1d",
            group_by="ticker",
            auto_adjust=False,
            multi_level_index=True,
            threads=False,
            progress=False,
        )
    )
    return lab.dated(pd.DataFrame({s: bars[s]["Adj Close"] for s in m.ASSETS}))


def explore(frame):
    cov = m.returns(frame).cov() * m.YEAR
    rows = []
    for i, a in enumerate(m.ASSETS):
        for j in range(i, len(m.ASSETS)):
            b = m.ASSETS[j]
            term = (1 if i == j else 2) * m.POLICY[i] * m.POLICY[j] * cov.at[a, b]
            rows.append({"Pair": f"{a} / {b}", "Variance term %²": 10000 * term})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
