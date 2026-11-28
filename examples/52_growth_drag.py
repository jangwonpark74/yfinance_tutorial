"""Measure the arithmetic–geometric growth gap

How much does dispersion reduce the constant daily rate equivalent to the observed path?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Convert the mean log growth back to a daily simple rate, then measure the gap in basis points.

Replace one series with a constant growth path. Does the gap persist?

This gap describes observed variability; it is not a separate cost to subtract from realized wealth.

Theory
------
The arithmetic mean answers “what was the average one-day return?” The geometric mean asks
for the constant daily rate that would reproduce the same ending wealth. With returns of +10%
and −10%, the arithmetic mean is zero but the geometric rate is √0.99 − 1, about −0.50% per
day. Variability makes the two means diverge even with no fees. This gap is a property of
compounding, not a cash charge deducted from the account.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + growth drag",
    "Measure the arithmetic–geometric growth gap",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    a = r.mean()
    g = np.expm1(np.log1p(r).mean())
    return q.by_asset(
        {
            "Mean daily bp": 1e4 * a,
            "Geometric daily bp": 1e4 * g,
            "Gap bp": 1e4 * (a - g),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
