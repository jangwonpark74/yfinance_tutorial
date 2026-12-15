r"""Price the choice of funds at policy weights

Would QQQ and TLT beat the benchmark if the manager had kept the policy mix?

Weight the QQQ-minus-SPY return by 60% and TLT-minus-IEF by 40%. Keep each contribution visible.

Set QQQ equal to SPY while TLT underperforms IEF. Which contribution survives?

Selection is a return attribution label, not evidence of stock-picking skill: growth and duration exposures differ between these ETFs.

Theory
------
**Change the funds while keeping policy weights.** Compare QQQ with SPY for stocks and TLT
with IEF for Treasuries. Multiply each return difference by the policy weight for that asset
class. Their sum measures the effect of fund selection at the original allocation.

A +2 point equity selection spread and a −1 point Treasury spread at 60/40 yield +0.8 points, not the unweighted +1 point sum.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + selection effect", "Selection pp", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    r, _, _ = d.sleeves(frame)
    e = 60 * (r.QQQ - r.SPY)
    f = 40 * (r.TLT - r.IEF)
    return d.rows(
        {"Equity selection pp": e, "Bond selection pp": f, "Selection pp": e + f}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
