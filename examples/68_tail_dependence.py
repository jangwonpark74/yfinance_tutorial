r"""Measure co-exceedance in the lower tail

Which ETFs also had weak days when SPY was in its own lower tail?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Give each ETF its own inclusive empirical decile threshold. Compare the observed joint count with a reference that assumes independence at the observed tail frequencies.

Create several ties at an asset’s decile. Does its observed tail frequency still equal 10%, and how does the independence reference change?

Finite-threshold co-exceedance is not the limiting copula tail-dependence coefficient.

Theory
------
Take 100 dates. Suppose an asset has ten unusually bad days, SPY has ten, and three dates appear on
both lists. There are three different answers: the asset had a bad day on 10% of all dates, both had
one on 3% of all dates, and the asset had one on 30% of SPY's bad days. The last answer uses only
SPY's ten bad days as its denominator.

Each asset is judged against its own low-return cutoff. This counts co-occurrences at those specific
boundaries; it isn't a correlation or a forecast of what happens in a once-in-a-century crash.

The independence reference is SPY tail count times the asset’s observed tail frequency: in this
example \(10\times 10\%=1\). Three joint days are three times that reference. Ties at the inclusive
cutoff can push either observed tail frequency above 10%, so do not plug in 10% by assumption. The
reference is descriptive, not a test, and does not apply to SPY versus itself.

Run python examples/68_tail_dependence.py --regime-case. With the same tail
cutoffs for the entire fictional sample, both assets have no tail days during
100 calm sessions and 20 each during 100 stressed sessions. Four stressed
sessions are joint tail days. Pooling makes four joint days look like twice
the independence reference \(20\times20/200=2\). Holding the cutoffs fixed
and adding the independence references computed separately by regime gives
\(0+20\times20/100=4\), matching what happened.

A shared regime can explain a pooled excess even when joint counts match
the reference within each regime. This is not a statistical independence
test, a causal explanation of market data, or a reason to recalculate the
decile separately within each regime.
"""

import sys

import lab
import pandas as pd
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


def regime_case():
    """Keep tail cutoffs fixed and change only the independence reference."""
    regime = pd.Series(["Calm"] * 100 + ["Stressed"] * 100)
    returns = pd.DataFrame(0.01, index=regime.index, columns=["A", "B"])
    returns.loc[100:119, "A"] = -0.02
    returns.loc[116:135, "B"] = -0.02
    low = returns.le(returns.quantile(0.10))

    def tally(label, marks):
        count_a, count_b = marks.sum()
        observed = (marks.A & marks.B).sum()
        return (
            label,
            len(marks),
            count_a,
            count_b,
            observed,
            count_a * count_b / len(marks),
        )

    rows = [tally("Pooled", low)]
    by_regime = [tally(label, marks) for label, marks in low.groupby(regime, sort=True)]
    rows += by_regime
    rows.append(("Sum by regime", *map(sum, zip(*(row[1:] for row in by_regime)))))
    report = pd.DataFrame(
        rows,
        columns=[
            "Scope",
            "Sessions",
            "A tail days",
            "B tail days",
            "Joint days",
            "Independent joint days",
        ],
    )
    reference = report["Independent joint days"]
    report["Joint vs independent"] = report["Joint days"] / reference.where(
        reference > 0
    )
    return report


if __name__ == "__main__":
    if sys.argv[1:] == ["--regime-case"]:
        print("Original synthetic data: tail cutoffs held fixed across regimes.")
        print(regime_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
