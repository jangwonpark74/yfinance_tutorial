r"""Reserve the first payment before allocating risk capital

How much of a $100 grant fund is actually available to pursue the long-term goal?

Price the $40 five-year payment. Invest up to the $100 on hand in its matching zero, then assign any unspent dollars to the ten-year goal.

In a copy of the input, set one five-year yield to −20%. Can the fund still secure all $40 without borrowing?

The reserve assumes a default-free dollar zero matching the payment exactly. This is not the same as buying a Treasury ETF with rolling duration.

Theory
------
**Reserve the near payment first.** Find the present cost of a bond that pays the promised
amount on the five-year date. Set aside that cost up to the cash available. The remaining
dollars form the starting investment for the ten-year goal.

At zero yield the near reserve costs $40 and leaves $60. At an illustrative −20%, the same promise costs $122.07 today. Investing the whole $100 secures only $32.77 at maturity. The $22.07 shortfall is in today’s dollars; it is not a negative allocation or the unpaid amount in five years.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + dedicated reserve", "Risk sleeve USD", 3)


def fetch():
    return d.capture(d.CURVE[:2])


def explore(frame):
    _, _, near, _ = d.obligations(frame)
    invested, free, shortfall = d.reserve_budget(near)
    return d.rows(
        {
            "Reserve cost USD": near,
            "Reserve invested USD": invested,
            "Reserve shortfall USD": shortfall,
            "Risk sleeve USD": free,
            "Reserved payment USD": 40 * (invested / near).clip(upper=1),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
