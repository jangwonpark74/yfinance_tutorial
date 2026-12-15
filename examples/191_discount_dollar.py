r"""Price a future dollar

What would $100 promised in ten years be worth at today’s ten-year quote?

Treat the ten-year index quote as an effective annual discount rate. Discount a single payment; report the difference from face.

Set the yield to zero. Then double the payment, not the rate. Which relationship is linear?

The Yahoo index is a yield proxy, not a ten-year zero-coupon spot quote or an executable STRIP price.

Theory
------
**Work backward from the promised payment.** To find what a future payment is worth today,
divide it by the growth factor for the full term. In \(PV=F/(1+y)^T\), F is the payment in
dollars, y is the annual rate written as a decimal and T is the number of years.

At 5%, $100 in one year is about $95.24 today. Discounting twice divides by 1.05 twice; simply subtracting $5 for each year would miss compounding.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + discount factor", "PV USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)["10Y"] / 100
    price = d.pv(100, 10, y)
    return d.rows(
        {"10Y yield %": 100 * y, "PV USD": price, "Face less PV USD": 100 - price}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
