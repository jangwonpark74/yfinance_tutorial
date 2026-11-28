"""Measure co-exceedance in the lower tail

Which ETFs also had weak days when SPY was in its own lower tail?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Give each ETF its own empirical decile threshold and condition on SPY’s tail dates.

Change the quantile to 5% and inspect the observation count before interpreting any ranking.

Finite-threshold co-exceedance is not the limiting copula tail-dependence coefficient.

Theory
------
First mark each asset’s own low-return days, then restrict the denominator to days when SPY
is in its tail. If an asset is in its tail on 10 of 100 days, and three coincide with SPY’s
ten tail days, its unconditional frequency is 10% but its conditional frequency is 30%.
Dividing by 100 would instead estimate the joint frequency. This is a finite-threshold
comparison, not a correlation or a claim about arbitrarily rare crashes.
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


def explore(frame):
    r = q.returns(frame)
    low = r.le(r.quantile(0.10))
    market = low["SPY"]
    counts = low.loc[market].sum()
    return q.by_asset(
        {
            "Joint days": counts,
            "SPY tail days": int(market.sum()),
            "Conditional %": 100 * counts / market.sum(),
            "Unconditional %": 100 * low.mean(),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
