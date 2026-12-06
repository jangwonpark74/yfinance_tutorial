r"""Translate duration into dollars

What is the approximate dollar loss for a one-basis-point rate rise?

Compute the PV-weighted payment time, divide by one plus yield, then multiply modified duration by price and one basis point.

Compare the coupon bond with a ten-year zero. Which one returns some of its value earlier?

DV01 here is a positive loss magnitude for rising yields. It is local and assumes every payment uses the same yield.

Theory
------
Modified duration converts a small decimal yield move into a fractional price move with the opposite sign. DV01 applies that slope to a price and to 0.0001 of yield. Years, percent and dollars are not interchangeable.

Let P denote price and D modified duration. The estimated dollar loss for a 1 bp rise is \(P D\times 10^{-4}\); the exact model loss is \(P(y)-P(y+10^{-4})\). Their difference measures local curvature, not an extra fee.

A bond worth $98 with modified duration 8 loses about $0.0784 per $100 face for a 1 bp rise. Scaling face value scales that dollar risk, but not duration.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + dv01", "DV01 USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)["10Y"] / 100
    p, duration, _ = d.sensitivities(y)
    return d.rows(
        {
            "Price USD": p,
            "Modified duration years": duration,
            "DV01 USD": p * duration / 10000,
            "Repriced 1bp loss USD": p - d.bond(y + 0.0001),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
