r"""Price the sponsor’s funding buffer

What contribution would restore 110% coverage on each valuation date?

Compare the unaltered buy-and-hold book with 110% of liability PV. Calculate a nonnegative hypothetical top-up, not a withdrawal on surplus days.

Change the coverage target to 100%. If the fund is already overfunded, does the formula return a negative cash call?

Each row is a separate what-if on the same unaltered holdings. The contribution is not deposited and carried into future rows.

Theory
------
**Calculate the target asset value first.** Multiply the present value of obligations by the
desired coverage ratio. If assets fall short, the difference is the required contribution.
Otherwise the contribution is zero. A plan can cover its promises today and still fall short
of a 110% target.

With $102 of assets and $100 of liabilities, full funding needs no cash. A 110% target requires $8 more. A fund already holding $115 is not instructed to withdraw its $5 cushion.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + funding buffer", "Top-up USD", 3)


def fetch():
    return d.capture(d.JOINT)


def explore(frame):
    equity, bonds = d.asset_book(frame)
    _, _, near, far = d.obligations(frame)
    target = 1.10 * (near + far)
    assets = equity + bonds
    gap = target - assets
    return d.rows(
        {
            "Assets USD": assets,
            "Target assets USD": target,
            "Top-up USD": gap.where(gap > d.USD_EPS, 0.0),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
