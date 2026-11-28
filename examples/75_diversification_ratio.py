"""Quantify diversification at several stock weights

How much smaller is portfolio volatility than the weighted sum of standalone risks?

Read the saved adjusted closes for SPY, TLT in date order.
Evaluate several stock/bond allocations on one common covariance estimate.

Replace TLT returns by a positive multiple of SPY returns. What becomes of diversification?

A higher diversification ratio does not imply higher expected return or smaller maximum drawdown.

Theory
------
The numerator weights each asset’s standalone volatility as if all risk pointed in the same
direction; the denominator uses the actual covariances. For equal weights in two uncorrelated
assets of equal volatility, the ratio is √2. If the two returns instead move perfectly
together in the same direction, it is one. A larger ratio describes more cancellation
relative to that mix’s own numerator; it need not identify the mix with the lowest absolute
volatility.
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
    rows = []
    for stock in (0, 0.25, 0.5, 0.75, 1):
        w = np.array([stock, 1 - stock])
        port = np.sqrt(w @ cov @ w)
        rows.append(
            {
                "SPY weight %": 100 * stock,
                "Diversification ratio": w @ sd / port if port > 0 else np.nan,
                "Vol %": 100 * np.sqrt(252) * port,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
