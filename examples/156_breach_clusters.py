r"""Can a risk limit fail on the right number of days but at the wrong times?

A desk expects its 95% loss limit to be exceeded about once in twenty sessions. Does a breach make another breach more likely the very next session?

Turn each walk-forward forecast into a hit only when the actual portfolio loss strictly exceeds its VaR. Compare the observed hit rate with the nominal 5% using a likelihood ratio.
Count quiet→quiet, quiet→hit, hit→quiet and hit→hit transitions. Compare the fit of one common next-hit probability with two probabilities that depend on the previous state.

Reorder the same hits into one run. Which statistic stays exactly the same? Which transition cells change? Run --adjacency-case to compare the two patterns with exact frequencies under random ordering.

A single year contains few breaches. An unavailable transition probability is not zero. These are likelihood diagnostics, not regulatory pass marks; neither uses the size of a loss beyond the limit.

Theory
------
Coverage asks how many forecasts were breached; independence asks how the breaches were
ordered. Mark a breach 1 and a non-breach 0. The sequences 01010 and 01100 both have two hits
in five sessions. In the first, no hit is followed by another; in the second, one of two hit
predecessors is followed by a hit. The coverage likelihood is identical, but the transition
counts differ.

The independence statistic compares one pooled next-hit rate with separate rates after quiet
days and after hits, using the same adjacent pairs for both fits. The first session has no
predecessor. If a predecessor state was never observed, the corresponding conditional rate is
unknown, not zero. Neither diagnostic measures how far a loss went beyond its limit.

For a count-conditional reference, fix \(n\) sessions and \(k>0\) hits and
make all \(\binom{n}{k}\) placements equally likely. With \(r\) runs of hits
there are \(A=k-r\) adjacent hit pairs. Choose the positive lengths of the
\(r\) runs and then choose \(r\) distinct gaps among the quiet sessions:
\[
\Pr(A=k-r\mid n,k)=
\frac{\binom{k-1}{r-1}\binom{n-k+1}{r}}{\binom{n}{k}}.
\]
The one-sided clustering reference counts all arrangements with at least as
many adjacent pairs as observed. The probability of exactly zero pairs is
a separate number, not that upper tail.

With four hits in 20 sessions, zero adjacent pairs occurs in 49.12% of
random placements, while three pairs occur in just 0.35%. Both fictional
paths have the same coverage. The saved raw and filtered replays had
13 and 14 hits in 252 sessions, respectively, with zero adjacent pairs.
The conditional reference gives a 52.19% and 46.68% chance of zero pairs,
respectively. No observed adjacent pair provides little evidence by
itself; this reference assumes exchangeable hit positions, does not
test the stated 5% coverage and does not measure loss severity or
all forms of dependence.
"""
import sys
from math import comb

import numpy as np
import pandas as pd

import lab
import quant_input as q
import tail_risk as risk

CAPABILITY = ('yf.download + VaR hit transitions', 'Coverage, four transition counts and clustering diagnostics', 3)


def fetch():
    return q.adjusted('SPY', 'TLT')


def bernoulli_ll(quiet, hits, probability=None):
    """If no probability is supplied, evaluate the fitted Bernoulli likelihood."""
    p = hits / (quiet + hits) if probability is None else probability
    return (quiet * np.log1p(-p) if quiet else 0.) + (hits * np.log(p) if hits else 0.)


def diagnostics(hits):
    h = np.asarray(hits)
    if h.ndim != 1 or len(h) < 2 or not np.isin(h, [0, 1]).all():
        raise ValueError('need at least two ordered binary breach indicators')
    h = h.astype(int)
    n, k = len(h), h.sum()
    coverage = 2 * (bernoulli_ll(n - k, k) - bernoulli_ll(n - k, k, risk.ALPHA))
    n00, n01, n10, n11 = np.bincount(2 * h[:-1] + h[1:], minlength=4)
    quiet, hit = n00 + n01, n10 + n11  # number of predecessors of each kind
    independence = np.nan
    if min(quiet, hit, n00 + n10, n01 + n11) > 0:  # both states appear on each side
        pooled = bernoulli_ll(n00 + n10, n01 + n11)  # first day has no predecessor
        two_rates = bernoulli_ll(n00, n01) + bernoulli_ll(n10, n11)
        independence = 2 * (two_rates - pooled)
    return {'Sessions': n, 'Hits': k, 'Expected hits': risk.ALPHA * n, 'Hit rate %': 100 * k / n,
            'n00': n00, 'n01': n01, 'n10': n10, 'n11': n11,
            'Hit after quiet %': 100 * n01 / quiet if quiet else np.nan,
            'Hit after hit %': 100 * n11 / hit if hit else np.nan,
            'Coverage LR': coverage, 'Independence LR': independence}


def adjacency_counts(sessions, hits):
    """Map adjacent-pair count to exact number of placements at fixed hit count."""
    if sessions < 1 or not 0 <= hits <= sessions:
        raise ValueError("need positive sessions and hits between zero and sessions")
    if hits == 0:
        return {0: 1}
    return {
        hits - runs: comb(hits - 1, runs - 1) * comb(sessions - hits + 1, runs)
        for runs in range(1, min(hits, sessions - hits + 1) + 1)
    }


def adjacency_case():
    """Compare two original hit tapes at the same coverage."""
    rows = []
    for pattern, tape in (("Spaced", [0, 0, 1, 0, 0] * 4),
                          ("Bunched", [0] * 6 + [1] * 4 + [0] * 10)):
        stats = diagnostics(tape)
        a = stats["n11"]
        counts = adjacency_counts(stats["Sessions"], stats["Hits"])
        total = sum(counts.values())
        rows.append((pattern, stats["Sessions"], stats["Hits"], a, counts.get(a, 0), total,
                     100 * counts.get(a, 0) / total,
                     100 * sum(n for pairs, n in counts.items() if pairs >= a) / total))
    return pd.DataFrame(rows, columns=["Pattern", "Sessions", "Hits", "Adjacent pairs",
                                       "Placements at count", "Total placements",
                                       "Exact count %", "At least this many %"])


def explore(frame):
    tape = risk.forecasts(frame)
    return pd.DataFrame([{'Model': model, **diagnostics(tape['Loss %'] > tape[f'{model} VaR %'])}
                         for model in ('Raw', 'Filtered')])


if __name__ == '__main__':
    if sys.argv[1:] == ["--adjacency-case"]:
        print("Original synthetic teaching data | order randomized conditional on hit count")
        print(adjacency_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
