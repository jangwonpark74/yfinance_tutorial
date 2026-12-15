r"""Why does a bond trade away from par?

What offsets a below-market coupon on an otherwise identical promise?

Value ten annual $4 coupons and a $100 redemption using one ten-year rate. Compare the sum with par.

Hold the coupon fixed and change the yield from 4% to 5%. Which cash flow changed?

These are model prices immediately after a coupon date. Real Treasury coupon conventions and accrued interest differ.

Theory
------
**Value the coupons and principal separately.** Discount each coupon to today, then add the
discounted principal due at maturity. When the annual coupon rate equals the annual discount
rate under this convention, the payments together are worth exactly the face value.

At a 4% yield a ten-year $4 coupon bond with $100 redemption is worth $100. A move to 5% does not reduce any promised payment; it reduces what a buyer pays for those payments today.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + par", "Price USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)["10Y"] / 100
    principal = d.pv(100, 10, y)
    price = d.bond(y)
    return d.rows(
        {
            "Coupon PV USD": price - principal,
            "Principal PV USD": principal,
            "Price USD": price,
            "Premium USD": price - 100,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
