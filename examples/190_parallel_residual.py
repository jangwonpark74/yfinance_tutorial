r"""Separate a common yield move from a twist

Would a single rate shock describe all three maturities?

Use the equal-weight mean move as the parallel component. Keep each maturity’s unexplained move.

Change only the long end by 30 bp. How much of that change does the common shift assign to the short end?

Equal maturity weights are descriptive, not a portfolio hedge or an estimated principal component.

Theory
------
**Measure the error at each maturity.** Use the mean yield change as the common shift.
Subtract it from each actual change and find the largest absolute difference. The signed
differences always sum to zero, even when the common shift misses individual maturities badly.

For moves of 0, 0 and +30 bp, a +10 bp parallel move leaves deviations of −10, −10 and +20 bp. A portfolio concentrated at thirty years sees the largest miss.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + parallel shift", "Largest miss bp", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    moves = d.curve(frame).diff().iloc[1:] * 100
    common = moves.mean(axis=1)
    residual = moves.sub(common, axis=0)
    return d.rows(
        {
            "Parallel bp": common,
            "Largest miss bp": residual.abs().max(axis=1),
            **{f"{t} residual bp": residual[t] for t in moves},
            "Residual sum bp": residual.sum(axis=1),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
