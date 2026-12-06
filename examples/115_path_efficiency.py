r"""Separate net movement from distance travelled

Which asset travelled most directly from its start to its finish?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Divide absolute endpoint log movement by the sum of absolute daily log movements over 63 intervals.

Reconcile net movement and travelled distance from the up and down steps. Then reverse the log-return signs.

An efficient historical path is not evidence that the trend will continue.

Theory
------
Compare how far a walker ended from home with how far they walked in all. Here each step is a daily
log price change: add the signed steps for the net move, take its absolute size, and divide by the
sum of the absolute step sizes. An uninterrupted fall scores one just like an uninterrupted rise.
Equal steps out and back score zero however large the swings were. Use the signed move for
direction. If the price never changed, there was no distance to divide by, so efficiency is
undefined.

Write U for the sum of positive log moves and D for the absolute sum of negative
ones. Net movement is \(U-D\), travelled distance is \(U+D\), and the distance that
cancels is \(U+D-\lvert U-D\rvert=2\min(U,D)\). Reversing every log-return sign swaps
U and D without changing path efficiency. The synthetic examples end at the same
price after either a single direct move or repeated reversals. The metric also
ignores ordering if the same steps are rearranged; it is not a drawdown measure.
"""

import lab
import numpy as np
import quant_input as q

CAPABILITY = (
    "yf.download + path efficiency",
    "Separate net movement from distance travelled",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = np.log1p(q.returns(frame)).tail(63)
    if len(r) < 63:
        raise ValueError("path efficiency needs 63 returns (64 observed closes)")
    up = r.clip(lower=0).sum()
    down = -r.clip(upper=0).sum()
    distance = up + down
    net = up - down
    cancellation = distance - net.abs()
    return q.by_asset(
        {
            "Signed log move %": 100 * net,
            "Travelled log %": 100 * distance,
            "Efficiency": net.abs() / distance.where(distance > 0),
            "Up log distance %": 100 * up,
            "Down log distance %": 100 * down,
            "Canceled log distance %": 100 * cancellation,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
