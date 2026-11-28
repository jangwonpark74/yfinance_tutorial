"""Contrast quadratic and bipower variation

How much of the sampled variation is not matched by adjacent absolute moves?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Sum squared log returns and compare with a finite-sample-scaled sum of adjacent absolute-return products.

Place a large move beside another large move. What happens to the bipower estimate?

Daily closes are coarse observations. The positive gap is illustrative, not a statistically identified jump fraction.

Theory
------
Quadratic variation squares each log return on its own. Bipower variation pairs the absolute
value of each return with the preceding one, with a scale adjustment. An isolated large move
next to small moves contributes its square to the first sum but only large-times-small
products to the second. Two large neighboring moves can lift both. The reported gap floors
negative differences at zero; on daily bars a positive gap is a diagnostic, not
identification of a particular intraday price jump.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + bipower proxy",
    "Contrast quadratic and bipower variation",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = np.log1p(q.returns(frame))
    n = len(r)
    rv = r.pow(2).sum()
    bv = (np.pi / 2) * n / (n - 1) * (r.abs() * r.abs().shift()).sum()
    return q.by_asset(
        {
            "Quadratic": rv,
            "Bipower": bv,
            "Positive gap share %": 100 * (rv - bv).clip(lower=0) / rv.where(rv > 0),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
