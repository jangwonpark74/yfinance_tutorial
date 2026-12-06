r"""Write the funding committee’s stress memo

Would the fund still cover both promises after equities sell off and discount rates fall?

Stress the marked buy-and-hold book: SPY −20%, TLT +5%, both liability rates −50 bp. Reprice both promises, then report the shortfall against 100% stressed coverage.

Set the shocks to zero, reconcile the unstressed surplus, then change only the bond ETF shock. What dollar exposure moves the cash call?

This is one simultaneous deterministic scenario, not a VaR percentile, an actuarial deficit, or a recommendation to raise cash. ETF returns are assumed separately from liability rate moves.

Theory
------
Stress both sides of the balance sheet before issuing a verdict. A Treasury ETF rally can cushion an equity selloff while falling discount rates raise the value of what is owed. Report the dollar deficit and its assumptions; a pass means only that this particular scenario is funded.

Let E and B be the marked equity and bond sleeves. The stress uses \(A_s=0.80E+1.05B\) and \(L_s=40/(1+y_5-0.005)^5+80/(1+y_{10}-0.005)^{10}\), with yields in decimal units. The full-coverage cash call is \(\max(0,L_s-A_s)\).

For $60 of stock and $40 of bonds, the asset shocks leave $48 plus $42, or $90. If stressed promises cost $95, the call to restore full coverage is $5. Comparing $90 to the unstressed liability would answer the wrong question.
"""

import institutional_desk as d
import lab
import numpy as np

CAPABILITY = ("yf.download + joint stress", "Cash call USD", 3)


def fetch():
    return d.capture(d.JOINT)


def explore(frame):
    e, b = d.asset_book(frame)
    y5, y10, near, far = d.obligations(frame)
    assets = 0.80 * e + 1.05 * b
    liability = d.pv(40, 5, y5 - 0.005) + d.pv(80, 10, y10 - 0.005)
    surplus = assets - liability
    surplus = surplus.mask(surplus.abs() <= d.USD_EPS, 0.0)
    call = (-surplus).where(surplus < 0, 0.0)
    return d.rows(
        {
            "Base surplus USD": e + b - near - far,
            "Stressed assets USD": assets,
            "Stressed liability USD": liability,
            "Stressed surplus USD": surplus,
            "Cash call USD": call,
            "Memo": np.where(call > 0, "Funding gap", "Covered in scenario"),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
