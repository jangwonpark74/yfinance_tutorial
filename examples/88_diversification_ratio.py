r"""Quantify diversification at several stock weights

How much smaller is portfolio volatility than the weighted sum of standalone risks?

Read the saved adjusted closes for SPY, TLT in date order.
Evaluate several stock/bond allocations on one common covariance estimate.

Set correlation to +1 without changing either asset’s standalone volatility. What becomes of diversification?

A higher diversification ratio does not imply higher expected return or smaller maximum drawdown.

Theory
------
How bumpy would this mix be if all the holdings moved in lockstep, compared with how bumpy it
actually was? The diversification ratio divides the weighted sum of separate volatilities by the
volatility of the whole portfolio. For equal amounts of two equally volatile assets, perfect
positive correlation gives one: nothing cancels. Zero correlation gives \(\sqrt2\) because the
combined swings are smaller. A higher ratio means more risk reduction relative to that mix's own
starting point, not necessarily the lowest risk in dollars or percent.

The stress replaces only the covariance with the product of the two sample standard
deviations. For a long-only mix, that makes portfolio volatility exactly the
weighted sum of standalone volatilities; the ratio is one wherever volatility
is positive. A constant sleeve has no defined correlation; its covariance stays zero.
We report the volatility increase in percentage points using \(\sqrt{252}\)
for both fits. This is a conditional stress on the same inputs, not a forecast
that stock and bond returns will start moving together.

Run python examples/88_diversification_ratio.py --objective-case. Two
fictional, uncorrelated sleeves have 10% and 30% annual volatility. If
\(a=w_A\sigma_A\) and \(b=w_B\sigma_B\), their diversification ratio is
\((a+b)/\sqrt{a^2+b^2}\). Since \((a-b)^2\ge0\), this ratio reaches
\(\sqrt{2}\) when the two weighted standalone risks are equal, at 75% A
and 25% B. That mix has 10.61% volatility.

Minimum variance instead weights the sleeves in inverse proportion to their
variances under this zero-covariance assumption. It assigns 90% to A and 10%
to B, with 9.49% volatility and a smaller diversification ratio of 1.265.
Both are long-only and fully invested, use the same covariance, and optimize
different quantities. The two weight formulas are specific to this
uncorrelated example.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + diversification ratio",
    "Quantify diversification at several stock weights",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def allocation_audit(cov, first_weights, annual_percent):
    """Compare mixes at the same covariance, given the percent annualization scale."""
    sd = np.sqrt(np.diag(cov))
    rows = []
    for stock in first_weights:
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


def explore(frame):
    r = q.returns(frame)[["SPY", "TLT"]]
    return allocation_audit(
        r.cov().to_numpy(), (0, 0.25, 0.5, 0.75, 1), 100 * np.sqrt(252)
    )


def objective_case():
    """Use one annual covariance and compare two separate allocation objectives."""
    sd = np.array([0.10, 0.30])
    covariance = np.diag(sd**2)
    mix_weights = [(1 / s)[0] / (1 / s).sum() for s in (sd, sd**2)]
    rows = (
        allocation_audit(covariance, mix_weights, 100)
        .loc[:, ["SPY weight %", "Diversification ratio", "Vol %"]]
        .rename(columns={"SPY weight %": "A capital %"})
    )
    rows.insert(0, "Objective", ["Maximum diversification ratio", "Minimum variance"])
    rows.insert(2, "B capital %", 100 - rows["A capital %"])
    return rows


if __name__ == "__main__":
    if sys.argv[1:] == ["--objective-case"]:
        print(
            "Original synthetic data: annual sleeve volatilities 10% and 30%, zero correlation."
        )
        print(objective_case().to_string(index=False, float_format="{:.6f}".format))
    else:
        lab.run(__file__, fetch, explore)
