"""Reconcile log returns with compounded wealth

Why can log returns be added across time but simple returns cannot?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare summing daily percentages with multiplying daily growth factors.

Replace two adjacent returns with a gain and an equal percentage loss. Which totals still agree?

All three columns use the same observations; the sum of simple returns is not a portfolio growth rate.

Theory
------
Simple returns apply to changing amounts of capital. A 10% rise followed by a 10% fall takes
$100 to $99 although the two percentages sum to zero. Logarithms turn a product into a sum:
log(1 + r₁) + log(1 + r₂) is log of the ending wealth factor. Exponentiate that sum and
subtract one to recover the −1% holding-period return. The log sum itself is not the
percentage change in wealth.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + log compounding",
    "Reconcile log returns with compounded wealth",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    logs = np.log1p(r).sum()
    return q.by_asset(
        {
            "Sum of daily %": 100 * r.sum(),
            "Compounded %": 100 * ((1 + r).prod() - 1),
            "From log sum %": 100 * np.expm1(logs),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
