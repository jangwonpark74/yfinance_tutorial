"""Compare constant mix with buy and hold

Do two equal-weight portfolios stay equivalent if only one rebalances?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compound the daily equal-weight return and compare it with the average of four separately compounded sleeves.

Make all asset returns identical. Why must the two paths then coincide?

Daily rebalancing is frictionless in this comparison. Any difference is path-dependent, not a guaranteed rebalancing premium.

Theory
------
Consider two assets starting at equal weights. One doubles and then halves; the other stays
flat. Buy-and-hold ends back at its initial wealth. A daily equal-weight investor first grows
by a factor of 1.5, sells some of the winner to restore equal weights, then retains 0.75 of
that larger base: 1.125 overall before costs. The difference comes from which dollars faced
the second move. It is not a guaranteed rebalancing bonus on a persistently trending path.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + rebalance paths",
    "Compare constant mix with buy and hold",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    r = q.returns(frame)
    hold = (p / p.iloc[0]).mean(axis=1)
    mix = (1 + r.mean(axis=1)).cumprod().reindex(p.index, fill_value=1.0)
    out = pd.DataFrame({"Constant mix": 100 * mix, "Buy and hold": 100 * hold})
    return out.iloc[sorted(set([*range(0, len(out), 21), len(out) - 1]))].reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
