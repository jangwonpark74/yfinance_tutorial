"""Measure co-exceedance in the lower tail

Which ETFs also had weak days when SPY was in its own lower tail?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Give each ETF its own inclusive empirical decile threshold. Compare the observed joint count with a reference that assumes independence at the observed tail frequencies.

Create several ties at an asset’s decile. Does its observed tail frequency still equal 10%, and how does the independence reference change?

Finite-threshold co-exceedance is not the limiting copula tail-dependence coefficient.

Theory
------
First mark each asset’s own low-return days, then restrict the denominator to days when SPY
is in its tail. If an asset is in its tail on 10 of 100 days, and three coincide with SPY’s
ten tail days, its unconditional frequency is 10% but its conditional frequency is 30%.
Dividing by 100 would instead estimate the joint frequency. This is a finite-threshold
comparison, not a correlation or a claim about arbitrarily rare crashes.
The independence reference is SPY tail count times the asset’s observed tail
frequency: in this example 10 × 10% = one joint day. Three joint days are
three times that reference. Ties at the inclusive cutoff can push either
observed tail frequency above 10%, so do not plug in 10% by assumption.
The reference is descriptive, not a test, and does not apply to SPY versus itself.
"""

import lab
import quant_input as q

CAPABILITY = (
    "yf.download + tail dependence",
    "Measure co-exceedance in the lower tail",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def summarize(returns):
    cutoff = returns.quantile(0.10)
    low = returns.le(cutoff)
    market = low["SPY"]
    market_n = int(market.sum())
    counts = low.loc[market].sum()
    marginal = low.mean()
    expected = (market_n * marginal).drop(index="SPY").reindex(counts.index)
    return q.by_asset(
        {
            "Joint days": counts,
            "SPY tail days": market_n,
            "Tail days": low.sum(),
            "Tail cutoff %": 100 * cutoff,
            "Conditional %": 100 * counts / market_n,
            "Unconditional %": 100 * marginal,
            "Joint % of all days": 100 * counts / len(returns),
            "Independent joint days": expected,
            "Joint vs independent": counts / expected.where(expected > 0),
        }
    )


def explore(frame):
    return summarize(q.returns(frame))


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
