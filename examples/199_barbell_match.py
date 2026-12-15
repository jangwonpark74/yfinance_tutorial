r"""Build a two-bond liability hedge

What dollar holdings match both the value and local parallel sensitivity of the two claims?

Use five- and thirty-year model zeros. Solve two linear equations for the market value in each wing; check the remaining DV01 gap.

Replace the long asset’s duration with the short asset’s duration. Why does the pair stop spanning two independent constraints?

This matches first-order parallel risk, not individual payment dates. Short and long name maturities, not trade directions. The calculation does not impose long-only feasibility. If the wing durations agree to within one part in a trillion, their difference cannot reliably size two holdings; those cells stay blank, not zero.

Theory
------
**Start with all the money in the shorter bond.** Moving one dollar to the longer bond adds
the difference between the two modified durations to dollar duration. Divide the remaining
dollar duration needed by that difference to find the amount to move. Total market value stays
fixed.

Let L be liability PV and let D denote modified duration. Long-wing market value is \(x=L(D_L-D_5)/(D_{30}-D_5)\); put the remaining \(L-x\) in the short wing. The subscript L denotes the liability, not the long bond. Equal wing durations make the denominator zero.

For a $100 liability with duration 8 and assets with durations 5 and 20, moving $20 to the long wing raises dollar duration from 500 to 800 dollar-years. The weights match sensitivity without replicating the payments.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + immunization", "Short sleeve USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    short, long, gap, status = d.match_barbell(frame)
    return d.rows(
        {
            "Short sleeve USD": short,
            "Long sleeve USD": long,
            "DV01 gap USD": gap,
            "Hedge status": status,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
