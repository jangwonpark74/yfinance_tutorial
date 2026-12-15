r"""Price the decision to overweight equity

How much active return came from holding 70% rather than 60% in equity, before picking funds?

Apply the 10-point equity overweight and offsetting Treasury underweight to the policy sleeve returns, SPY and IEF.

Give SPY and IEF the same return. Can the overweight contribute anything under this convention?

Equity and Treasury are the chosen attribution buckets. Another policy benchmark or grouping can change the allocation effect.

Theory
------
**Hold the benchmark funds constant.** Every dollar shifted from bonds to stocks earns the
equity return and gives up the bond return. Multiply the difference between those returns by
the fraction of the account moved. This isolates the allocation effect.

With SPY up 2% and IEF up 1%, moving 10% of capital from IEF to SPY adds 0.10 percentage points. Positive equity performance alone is insufficient: what the funding sleeve earned matters.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + allocation effect", "Allocation pp", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    r, _, _ = d.sleeves(frame)
    spread = r.SPY - r.IEF
    return d.rows(
        {
            "Policy equity %": 100 * r.SPY,
            "Policy bonds %": 100 * r.IEF,
            "Allocation pp": 100 * 0.10 * spread,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
