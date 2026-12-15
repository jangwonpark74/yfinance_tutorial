r"""Can price fall while a bond earns its yield?

A premium bond drifts toward par. What does the holder earn if yields stay fixed?

Buy the modeled ten-year bond, collect one $4 coupon, and value the remaining nine-year bond at the unchanged yield.

Raise the coupon above the market yield and compare coupon income with price drift. Which term offsets the other?

This is one hypothetical year per quote, not one year of subsequently observed bond P/L. There is no reinvestment interval for the single ending coupon.

Theory
------
**Include the coupon and the price change.** Add the coupon to the bond’s value just after
payment, then compare that total with the purchase price. With an unchanged flat yield, the
one-year return equals that yield. The coupon alone misses the price movement toward face
value.

A one-year bond paying a $10 coupon and $100 principal costs $104 at a yield of about 5.77%. At maturity the investor collects $10 but loses $4 on redemption relative to the purchase price. The $6 net gain on $104, not the coupon alone, is the holding return.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + pull to par", "Holding return %", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)["10Y"] / 100
    opening = d.bond(y)
    change = d.bond(y, 9) - opening
    return d.rows(
        {
            "Starting price USD": opening,
            "Coupon return %": 400 / opening,
            "Price return %": 100 * change / opening,
            "Holding return %": 100 * (4 + change) / opening,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
