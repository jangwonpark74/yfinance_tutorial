"""Compare constant mix with buy and hold

Do two equal-weight portfolios stay equivalent if only one rebalances?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compound the equal-weight and buy-and-hold paths. Reconcile the wealth gap to allocation differences and the return on earlier wealth differences.

Add a third period after a rebalance advantage is established. Can the gap grow even when both portfolios earn the same return in that period?

Daily rebalancing is frictionless in this comparison. Any difference is path-dependent, not a guaranteed rebalancing premium.

Theory
------
Imagine $50 in each of two assets. One doubles while the other stays flat, leaving $150. If the
winner then halves, doing nothing takes you back to $100. But if you reset to $75 in each just
before that fall, only $75 faces the loss and you finish with $112.50 before costs. Rebalancing
changed which dollars were exposed on the second day. If the winner had kept rising instead, selling
it early would have hurt.

For the audit, first apply the difference in the period's portfolio returns to buy-and-hold opening
wealth. This is the allocation effect on a common capital base. Then apply the mix return to the
opening wealth gap. This is the effect of compounding the difference already earned. Their sum
equals the change in the wealth gap. It is a benchmark-based attribution, not an estimate of trading
costs or a guaranteed premium.

The strategy can rebalance only on dates present in the input. If the doubled-price
session disappears from the example above, an observed-row replay sees two flat
endpoints and the 12.5 percentage-point gap vanishes. Pass an independent exchange
calendar as `expected_sessions` to `explore` to reject a missing or unexpected session
before computing either path. Without it, the result is an observed-row replay.
"""

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + rebalance paths",
    "Compare constant mix with buy and hold",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame, *, expected_sessions=None):
    if expected_sessions is not None:
        lab.require_session_schedule(frame, expected_sessions)
    p = q.prices(frame)
    r = q.returns(frame)
    hold = 100 * (p / p.iloc[0]).mean(axis=1)
    mix_r = r.mean(axis=1)
    mix = 100 * (1 + mix_r).cumprod().reindex(p.index, fill_value=1.0)
    hold_r = hold.pct_change(fill_method=None).loc[r.index]
    hold_open = hold.shift().loc[r.index]
    gap = mix - hold
    allocation = (hold_open * (mix_r - hold_r)).reindex(p.index, fill_value=0.0)
    compounding = (gap.shift().loc[r.index] * mix_r).reindex(p.index, fill_value=0.0)
    out = pd.DataFrame(
        {
            "Constant mix": mix,
            "Buy and hold": hold,
            "Mix minus hold": gap,
            "Cumulative allocation effect": allocation.cumsum(),
            "Cumulative compounding effect": compounding.cumsum(),
        }
    )
    return out.iloc[sorted(set([*range(0, len(out), 21), len(out) - 1]))].reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
