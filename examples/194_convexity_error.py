r"""When does the duration estimate miss?

How much of a large shock does a first-order price estimate leave out?

Raise yield by 100 bp. Reprice all payments, then compare the duration estimate and its convexity correction against that price.

Change the shock from +100 to +10 bp. Do the linear and quadratic errors shrink at the same rate?

Fixed cash flows give positive convexity here. Callable bonds can respond differently, and a Taylor approximation is not a full reprice.

Theory
------
**Check the estimate against a repriced bond.** Duration uses the slope of the price curve at
the starting yield. Convexity adjusts for the curve’s bend. Subtract the fully repriced value
from each estimate. A negative error means the estimate was too low.

With decimal yield shock h, modified duration D and convexity C, the estimated price change is \(\Delta P \approx P(-Dh+Ch^2/2)\). The first term flips sign when the shock reverses; the second does not.

For price $100, duration 8 and convexity 75, a +1 percentage point shock gives a linear change of −$8. The curvature term adds $0.375, not $37.50: square the decimal shock first.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + convexity", "Linear error USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)["10Y"] / 100
    p, duration, convexity = d.sensitivities(y)
    shock = 0.01
    exact = d.bond(y + shock)
    linear = p * (1 - duration * shock)
    quadratic = linear + p * 0.5 * convexity * shock**2
    return d.rows(
        {
            "Exact price USD": exact,
            "Linear error USD": linear - exact,
            "Quadratic error USD": quadratic - exact,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
