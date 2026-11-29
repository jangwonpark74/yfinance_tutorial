r"""Measure the arithmetic–geometric growth gap

How much does dispersion reduce the constant daily rate equivalent to the observed path?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Convert the mean log growth back to a daily simple rate, then measure the gap in basis points.

Compare the exact gap with the second-order estimate. Try alternating +50% and −50%.

This gap describes observed variability; it is not a separate cost to subtract from realized wealth.

Theory
------
The arithmetic mean answers “what was the average one-day return?” The geometric mean asks
for the constant daily rate that would reproduce the same ending wealth. With returns of +10%
and −10%, the arithmetic mean is zero but the geometric rate is \(\sqrt{0.99}-1\), about −0.50% per
day. Variability makes the two means diverge even with no fees. This gap is a property of
compounding, not a cash charge deducted from the account.

For small fluctuations around the arithmetic mean a, expand \(\log(1+r)\) around a.
The linear term averages to zero and the quadratic term lowers mean log growth by
\(\frac{v}{2(1+a)^2}\), with v the mean squared deviation over the observed path (ddof=0).
Transforming back to simple returns gives an approximate daily gap \(\frac{v}{2(1+a)}\),
close to \(\frac v2\) when a is near zero. For +50% and −50%, the exact gap is about
1,339.75 bp, versus 1,250 bp from the approximation. Use the exact gap for observed
compounding; the approximation need not be accurate for large or skewed moves.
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
    gap = a - g
    approx = r.var(ddof=0) / (2 * (1 + a))
    return q.by_asset(
        {
            "Mean daily bp": 1e4 * a,
            "Geometric daily bp": 1e4 * g,
            "Gap bp": 1e4 * gap,
            "Second-order gap bp": 1e4 * approx,
            "Exact minus approximate bp": 1e4 * (gap - approx),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
