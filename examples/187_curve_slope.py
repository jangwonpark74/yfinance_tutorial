r"""Measure the long–short yield spread

Does lending for thirty years offer a higher quoted yield than lending for five?

Subtract the five-year mark from the thirty-year mark on the same date. Keep both levels beside the spread.

Add 0.25 percentage points to all three maturities on one date. Which output is unchanged?

The spread is neither a forecast of short rates nor the expected excess return of a long Treasury.

Theory
------
The slope here is an endpoint spread, not a regression slope per year of maturity. A positive spread means the long quote exceeds the short quote. Either endpoint can move without the other.

Five years at 4.00% and thirty at 4.50% give +50 bp. If both rise by 25 bp, discounting changes at both ends while the spread stays +50 bp.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + term spread", "30Y minus 5Y bp", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)
    return d.rows(
        {
            "5Y yield %": y["5Y"],
            "30Y yield %": y["30Y"],
            "30Y minus 5Y bp": 100 * (y["30Y"] - y["5Y"]),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
