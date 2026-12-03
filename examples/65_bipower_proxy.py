"""Contrast quadratic and bipower variation

How much of the sampled variation is not matched by adjacent absolute moves?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Sum squared log returns and compare with a finite-sample-scaled sum of adjacent absolute-return products.

Reorder the same returns so large moves become neighbors. Compare the signed and floored gaps.

Daily closes are coarse observations. The positive gap is illustrative, not a statistically identified jump fraction.

Theory
------
Was a large move isolated or surrounded by other large moves? The first measure (quadratic
variation) adds squared log returns, so one big day counts heavily on its own. The second (bipower
variation) multiplies neighboring absolute moves and adds the scaled products. A big day next to
small days then counts less than two big days next to one another. The reported jump proxy keeps
only the positive part of the difference. A positive gap on daily data is a reason to inspect the
path, not proof of an intraday jump.

Keep the signed gap before flooring so a negative result is not mistaken for exact
agreement. In the synthetic practice tape, two paths contain the same three large
returns and four flat returns. Separating the large moves makes all adjacent products
zero. Placing them together increases bipower variation above quadratic variation,
although the quadratic totals match. The floored gap then reads zero while the signed
gap is negative. This demonstrates sensitivity to order, not a jump detector.

**A missing close can put two large moves next to each other.** On four
scheduled sessions with closes of $100, $110, $110 and $121, the two
10% gains are separated by a flat session. The adjacent products are zero.
Remove the third close and the same two gains appear consecutive: quadratic
variation is unchanged, but the signed gap share falls from 100% to about
−57.1%. The second gain now spans two sessions, so that is not a valid
one-session bipower comparison. Pass an independent list of ISO session dates
as `expected_sessions` to `explore` to reject the incomplete panel before
computing any returns. The saved replay without a calendar checks observed
rows only; it cannot verify that a whole session is present.
"""

import lab
import numpy as np
import quant_input as q

CAPABILITY = (
    "yf.download + bipower proxy",
    "Contrast quadratic and bipower variation",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame, *, expected_sessions=None):
    if expected_sessions is not None:
        lab.require_session_schedule(frame, expected_sessions)
    r = np.log1p(q.returns(frame))
    n = len(r)
    rv = r.pow(2).sum()
    bv = (np.pi / 2) * n / (n - 1) * (r.abs() * r.abs().shift()).sum()
    gap_share = 100 * (rv - bv) / rv.where(rv > 0)
    return q.by_asset(
        {
            "Quadratic": rv,
            "Bipower": bv,
            "Positive gap share %": gap_share.clip(lower=0),
            "Signed gap share %": gap_share,
            "Adjacent pairs": n - 1,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
