r"""Quantify diversification at several stock weights

How much smaller is portfolio volatility than the weighted sum of standalone risks?

Read the saved adjusted closes for SPY, TLT in date order.
Evaluate several stock/bond allocations on one common covariance estimate.

Set correlation to +1 without changing either asset’s standalone volatility. What becomes of diversification?

A higher diversification ratio does not imply higher expected return or smaller maximum drawdown.

Theory
------
The numerator weights each asset’s standalone volatility as if all risk pointed in the same
direction; the denominator uses the actual covariances. For equal weights in two uncorrelated
assets of equal volatility, the ratio is \(\sqrt2\). If the two returns instead move perfectly
together in the same direction, it is one. A larger ratio describes more cancellation
relative to that mix’s own numerator; it need not identify the mix with the lowest absolute
volatility.

The stress replaces only the covariance with the product of the two sample standard
deviations. For a long-only mix, that makes portfolio volatility exactly the
weighted sum of standalone volatilities; the ratio is one wherever volatility
is positive. A constant sleeve has no defined correlation; its covariance stays zero.
We report the volatility increase in percentage points using \(\sqrt{252}\)
for both fits. This is a conditional stress on the same inputs, not a forecast
that stock and bond returns will start moving together.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + diversification ratio",
    "Quantify diversification at several stock weights",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    r = q.returns(frame)[["SPY", "TLT"]]
    cov = r.cov().to_numpy()
    sd = np.sqrt(np.diag(cov))
    annual_percent = 100 * np.sqrt(252)
    rows = []
    for stock in (0, 0.25, 0.5, 0.75, 1):
        w = np.array([stock, 1 - stock])
        port = np.sqrt(max(0, w @ cov @ w))
        stress_port = w @ sd  # For correlation +1, variance is (weighted vol)².
        rows.append(
            {
                "SPY weight %": 100 * stock,
                "Diversification ratio": stress_port / port if port > 0 else np.nan,
                "Vol %": annual_percent * port,
                "Vol at +1 correlation %": annual_percent * stress_port,
                "Vol increase pp": annual_percent * (stress_port - port),
                "Ratio at +1 correlation": 1.0 if stress_port > 0 else np.nan,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
