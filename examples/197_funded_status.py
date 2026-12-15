r"""When does a funded ratio improve without investment gains?

Can a sponsor appear better funded while the asset account stays at $100?

Hold assets constant on every quote date. Compare the dollar surplus and the assets-to-liability ratio.

Lower both yields. Which way must the funded ratio move if asset value does not change?

These are separate fixed-horizon valuations at a constant asset mark, not the return history of a pension fund.

Theory
------
**Report the cushion in dollars and as a ratio.** Subtract the present value of obligations
from assets to find the surplus. Divide assets by that same liability value to find the
funding ratio. A rise in discount rates can improve both measures even if assets stay flat.

Assets of $100 against a $125 liability give 80% funding and a $25 deficit. If debt PV falls to $100 with assets unchanged, funding reaches 100% without earning a dollar.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + funded ratio", "Funded %", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    _, _, a, b = d.obligations(frame)
    liability = a + b
    return d.rows(
        {
            "Liability PV USD": liability,
            "Surplus USD": 100 - liability,
            "Funded %": 10000 / liability,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
