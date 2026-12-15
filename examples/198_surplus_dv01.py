r"""Measure the rate risk of a surplus

If assets and liabilities have the same value, is the plan hedged?

Invest exactly the total liability PV in a five-year zero. Compare asset and liability DV01 for a parallel upward move.

At equal opening values, move the later liability payment out in time. Does matching dollars still match rate sensitivity?

The gap is first order, per parallel basis point, under fixed promised cash flows. It omits twists and spread moves.

Theory
------
**Compare the dollar losses for a one basis point rise.** Start with assets and obligations of
equal value. If both fall when yields rise, the surplus improves when the liability value
falls more. With DV01 quoted as a positive loss, subtract asset DV01 from liability DV01 to
estimate that improvement.

If assets lose $0.04 per bp and liabilities lose $0.07 per bp, a 1 bp rise improves surplus by about $0.03. A negative DV01 gap therefore need not mean a loss when rates rise.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + surplus dv01 gap", "Asset DV01 USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y5, y10, near, far = d.obligations(frame)
    asset = (near + far) * 5 / (1 + y5) / 10000
    liability = (near * 5 / (1 + y5) + far * 10 / (1 + y10)) / 10000
    return d.rows(
        {
            "Asset DV01 USD": asset,
            "Liability DV01 USD": liability,
            "Asset minus liability DV01 USD": asset - liability,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
