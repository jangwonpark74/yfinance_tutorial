"""Separate net movement from distance travelled

Which asset travelled most directly from its start to its finish?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Divide absolute endpoint log movement by the sum of absolute daily log movements over 63 intervals.

Reverse all return signs. Which outputs should stay unchanged?

An efficient historical path is not evidence that the trend will continue.

Theory
------
Think of the daily log moves as signed steps along a line. The net distance between endpoints
cannot exceed the sum of the absolute step lengths, so efficiency lies between zero and one
when the path moves at all. Equal forward and backward log steps give zero efficiency even on
a very volatile path; a sequence of only declines gives one. Use the separate signed move to
recover direction. A completely flat path gives zero divided by zero, not evidence of a
perfect trend.
"""

import numpy as np
import lab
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
        raise ValueError('path efficiency needs 63 returns (64 observed closes)')
    distance = r.abs().sum()
    net = r.sum()
    return q.by_asset(
        {
            "Signed log move %": 100 * net,
            "Travelled log %": 100 * distance,
            "Efficiency": net.abs() / distance.where(distance > 0),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
