r"""Solve the return the remaining capital must earn

What annual growth rate would turn the residual risk budget into the $80 ten-year payment?

Deduct the near reserve from $100 and solve the compound-growth equation on the remaining dollars. Compare with the ten-year yield proxy.

Use the same −20% five-year stress as Lab 216. Why is the hurdle blank rather than zero or a very large return?

The required return is a break-even rate, not a forecast or an argument for taking enough risk to reach it. Nonpositive residual capital cannot fund this target by compounding.

Theory
------
Reverse the usual projection. Instead of entering an expected return to get ending wealth, enter the promised ending wealth and solve for the annual rate: \(h=(F/A)^{1/T}-1\). Higher starting capital lowers the hurdle without changing markets.

Turning $50 into $100 in ten years requires about 7.18% compounded annually, not 10% simple growth. A hurdle above the available matching rate identifies a funding problem, not an investment opportunity.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + funding hurdle", "Required annual %", 3)


def fetch():
    return d.capture(d.CURVE[:2])


def explore(frame):
    _, y10, near, _ = d.obligations(frame)
    _, free, shortfall = d.reserve_budget(near)
    h = (80 / free.where(free > 0)) ** 0.1 - 1
    return d.rows(
        {
            "Available USD": free,
            "Near reserve shortfall USD": shortfall,
            "Required annual %": 100 * h,
            "10Y proxy %": 100 * y10,
            "Hurdle gap pp": 100 * (h - y10),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
