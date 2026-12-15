r"""Read a Treasury yield move

The ten-year quote rose. Did the bondholder earn that change?

Read Close for the 5-, 10- and 30-year yield indices. Difference adjacent observed quotes before converting percentage points to basis points.

Raise only the second ten-year quote by 0.10. Which two adjacent changes move in opposite directions?

These are changes between observed marks, not bond returns or proof that every exchange session is present.

Theory
------
**Subtract yields in the same units.** The quotes are annual percentages. Subtract the earlier
quote from the later one, then multiply by 100 to convert percentage points to basis points. A
higher discount rate reduces the present value of the same future payment.

A move from 4.00% to 4.10% is +10 bp. The relative change in the quoted number is +2.5%, but neither figure measures the return from owning a bond.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + basis point", "10Y change bp", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)
    moves = y.diff().iloc[1:] * 100
    return d.rows(
        {"Prior date": y.index[:-1], **{f"{t} change bp": moves[t] for t in y}}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
