r"""Explain why surplus changed

Did the investment book move, did the debt reprice, or did both happen?

Buy and hold $60 SPY and $40 TLT on the first date. Revalue the fixed-horizon five- and ten-year liability schedule on each curve. Bridge consecutive surplus marks.

Freeze both ETF prices and lower yields. Which bridge term explains the decline in surplus?

Liability maturities are held constant to isolate repricing. This is a constant-horizon scenario series, not a dated actuarial roll-forward with accrual or benefit payments.

Theory
------
**Measure both changes in dollars.** Use the same two dates for assets and obligations.
Subtract the change in the present cost of the promises from the change in asset value.
Convert the yield movement into a change in liability value before combining the two sides.

Assets rising from $100 to $102 add $2. Debt rising from $95 to $100 consumes $5. The fund gained on investments while losing $3 of surplus.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + surplus bridge", "Surplus change USD", 3)


def fetch():
    return d.capture(d.JOINT)


def explore(frame):
    equity, bonds = d.asset_book(frame)
    _, _, near, far = d.obligations(frame)
    assets = equity + bonds
    liability = near + far
    return d.rows(
        {
            "Asset change USD": assets.diff().iloc[1:],
            "Liability change USD": liability.diff().iloc[1:],
            "Surplus change USD": (assets - liability).diff().iloc[1:],
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
