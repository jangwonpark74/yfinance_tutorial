"""Can a risk limit fail on the right number of days but at the wrong times?

A desk expects its 95% loss limit to be exceeded about once in twenty sessions. Does a breach make another breach more likely the very next session?

Turn each walk-forward forecast into a hit only when the actual portfolio loss strictly exceeds its VaR. Compare the observed hit rate with the nominal 5% using a likelihood ratio.
Count quiet→quiet, quiet→hit, hit→quiet and hit→hit transitions. Compare the fit of one common next-hit probability with two probabilities that depend on the previous state.

Reorder the same hits into one run. Which statistic stays exactly the same? Which transition cells tell you the new pattern could be more dangerous to a desk?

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
"""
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


def explore(frame):
    tape = risk.forecasts(frame)
    return pd.DataFrame([{'Model': model, **diagnostics(tape['Loss %'] > tape[f'{model} VaR %'])}
                         for model in ('Raw', 'Filtered')])


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
