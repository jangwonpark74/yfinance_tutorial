r"""Measure the arithmetic–geometric growth gap

How much does dispersion reduce the constant daily rate equivalent to the observed path?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Convert the mean log growth back to a daily simple rate, then measure the gap in basis points.

Compare the exact gap with the second-order estimate. Try alternating +50% and −50%.

This gap describes observed variability; it is not a separate cost to subtract from realized wealth.

Theory
------
After a 10% gain and a 10% loss, $100 has become $99. The arithmetic average of the two daily
returns is zero. But a constant rate that actually took $100 to $99 over two days would have to be
negative: \(\sqrt{0.99}-1\), about −0.50% a day. That constant rate is the geometric average. The
gap between the two averages is a consequence of applying gains and losses to changing amounts of
money. No fee was deducted.

For small fluctuations around the arithmetic mean a, expand \(\log(1+r)\) around a.
The linear term averages to zero and the quadratic term lowers mean log growth by
\(\frac{v}{2(1+a)^2}\), with v the mean squared deviation over the observed path (ddof=0).
Transforming back to simple returns gives an approximate daily gap \(\frac{v}{2(1+a)}\),
close to \(\frac v2\) when a is near zero. For +50% and −50%, the exact gap is about
1,339.75 bp, versus 1,250 bp from the approximation. Use the exact gap for observed
compounding; the approximation need not be accurate for large or skewed moves.

**Worked case: equal mean and variance, different compounded wealth.** Run `--skew-case`.
One synthetic path loses 50% and then gains 25% twice. The other gains 50%
and then loses 25% twice. Both have zero arithmetic mean and mean squared
deviation of 0.125 in decimal return units. The second-order gap is 625 bp
per observation for both.

\[
g=\left(\prod_{t=1}^{n}(1+r_t)\right)^{1/n}-1,\qquad
\text{exact gap}=a-g,\qquad
\text{second-order gap}\approx\frac{v}{2(1+a)}.
\]

Ending wealth per starting dollar is 0.78125 and 0.84375, respectively,
giving exact gaps of 789.92 bp and 550.59 bp. The approximation understates
the first gap and overstates the second. These paths mirror the entire
distribution of gains and losses, not just their order: reordering the
same returns alone cannot change ending wealth when there are no flows or
changes in exposure. The extreme moves illustrate a limit of the approximation,
not a forecast of typical daily growth.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + growth drag",
    "Measure the arithmetic–geometric growth gap",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def growth_metrics(r):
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


def explore(frame):
    return growth_metrics(q.returns(frame))


def skew_case():
    returns = pd.DataFrame(
        {
            "Large loss": [-0.50, 0.25, 0.25],
            "Large gain": [0.50, -0.25, -0.25],
        }
    )
    rows = growth_metrics(returns).set_index("Asset")
    rows["Variance (decimal returns)"] = returns.var(ddof=0)
    rows["Ending wealth per $1"] = (1 + returns).prod()
    return rows.reset_index()


if __name__ == "__main__":
    if sys.argv[1:] == ["--skew-case"]:
        print("Original synthetic data: equal mean and variance, opposite skew.")
        print(skew_case().to_string(index=False, float_format=lambda x: f"{x:.5f}"))
    else:
        lab.run(__file__, fetch, explore)
