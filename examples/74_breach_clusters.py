r"""Can a risk limit fail on the right number of days but at the wrong times?

When losses have a continuous distribution, a calibrated 95% loss limit is exceeded about once in twenty sessions. Does a breach make another more likely the next session?

Turn each walk-forward forecast into a hit only when the actual portfolio loss strictly exceeds its VaR. Compare the observed hit rate with the nominal 5% using a likelihood ratio.
Count quiet→quiet, quiet→hit, hit→quiet and hit→hit transitions. Compare the fit of one common next-hit probability with two probabilities that depend on the previous state.

Reorder the same hits into one run. Which statistic stays exactly the same? Which transition cells change? Run --adjacency-case to compare the two patterns with exact frequencies under random ordering. Use --cutoff-case to check what happens when losses tie at VaR. Run --missing-session-case to see how one absent bar can manufacture a cluster.

A single year contains few breaches. An unavailable transition probability is not zero. These are likelihood diagnostics, not regulatory pass marks; neither uses the size of a loss beyond the limit.

Theory
------
Two risk forecasts can miss equally often but fail in different ways. Call a breach a day when loss
exceeds the forecast cutoff, and mark it 1; mark other days 0. The sequences 01010 and 01100 each
have two breaches in five sessions. Only the second includes a breach immediately after a breach.
Counting misses tests coverage; comparing what happened after a breach with what happened after a
quiet day asks whether misses cluster. The total alone can't answer both questions.

Two breaches on Tuesday and Thursday are not consecutive if Wednesday was a trading
session. In the synthetic missing-session case, removing a flat Wednesday close
turns zero adjacent pairs into one, for both models. The Thursday loss still looks
like 5%, but now spans two sessions, and the forecast is stamped Tuesday rather
than Wednesday. Pass an independent expected_sessions calendar to explore to stop
before computing returns if any scheduled close is absent. Include the warm-up
dates, not just the scored dates. The default run uses observed closes and cannot
detect an entirely missing row on its own.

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

In the fictional cutoff case, 40 outcomes are equally likely. One loss is 8%,
two are 6%, and the rest are zero. The 5% tail contains two outcomes' worth of
probability: the 8% loss and half the weight of each 6% loss. VaR is 6% and ES
is 7%. Counting only strict breaches gives 2.5%; counting all ties gives 7.5%.
Both rates can differ from the 5% tail mass even when the distribution is known.

For a loss cutoff \(q\) at tail probability \(\alpha\), the strict and inclusive
probabilities bracket the nominal tail when there is mass at the boundary:
\[
\Pr(L>q)\le \alpha\le \Pr(L\ge q).
\]
Fractional cutoff weights define the ES average. They are not fractional or
random hits in this backtest; the published diagnostic still uses strict hits
and the stated 5% reference.
"""

import sys
from math import comb

import lab
import numpy as np
import pandas as pd
import quant_input as q
import tail_risk as risk

CAPABILITY = (
    "yf.download + VaR hit transitions",
    "Coverage, four transition counts and clustering diagnostics",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def bernoulli_ll(quiet, hits, probability=None):
    """If no probability is supplied, evaluate the fitted Bernoulli likelihood."""
    p = hits / (quiet + hits) if probability is None else probability
    return (quiet * np.log1p(-p) if quiet else 0.0) + (
        hits * np.log(p) if hits else 0.0
    )


def diagnostics(hits):
    h = np.asarray(hits)
    if h.ndim != 1 or len(h) < 2 or not np.isin(h, [0, 1]).all():
        raise ValueError("need at least two ordered binary breach indicators")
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
    return {
        "Sessions": n,
        "Hits": k,
        "Expected hits": risk.ALPHA * n,
        "Hit rate %": 100 * k / n,
        "n00": n00,
        "n01": n01,
        "n10": n10,
        "n11": n11,
        "Hit after quiet %": 100 * n01 / quiet if quiet else np.nan,
        "Hit after hit %": 100 * n11 / hit if hit else np.nan,
        "Coverage LR": coverage,
        "Independence LR": independence,
    }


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
    for pattern, tape in (
        ("Spaced", [0, 0, 1, 0, 0] * 4),
        ("Bunched", [0] * 6 + [1] * 4 + [0] * 10),
    ):
        stats = diagnostics(tape)
        a = stats["n11"]
        counts = adjacency_counts(stats["Sessions"], stats["Hits"])
        total = sum(counts.values())
        rows.append(
            (
                pattern,
                stats["Sessions"],
                stats["Hits"],
                a,
                counts.get(a, 0),
                total,
                100 * counts.get(a, 0) / total,
                100 * sum(n for pairs, n in counts.items() if pairs >= a) / total,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Pattern",
            "Sessions",
            "Hits",
            "Adjacent pairs",
            "Placements at count",
            "Total placements",
            "Exact count %",
            "At least this many %",
        ],
    )


def cutoff_case():
    """Compare strict hits and tail probability on a known discrete distribution."""
    losses = np.array([8.0, 6.0, 6.0] + [0.0] * 37)
    var, es, weights = risk.empirical_tail(losses)
    tied = losses == var
    return pd.DataFrame(
        [
            {
                "VaR %": var,
                "ES %": es,
                "Strict hit %": 100 * (losses > var).mean(),
                "Inclusive hit %": 100 * (losses >= var).mean(),
                "Tail probability from ties %": 100 * risk.ALPHA * weights[tied].sum(),
                "Total tail probability %": 100 * risk.ALPHA * weights.sum(),
            }
        ]
    )


def missing_session_prices():
    """Invent a warm-up calendar and a four-session outcome tape."""
    warmup = pd.bdate_range(end="2023-12-29", periods=151).strftime("%Y-%m-%d").tolist()
    dates = warmup + ["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"]
    closes = [100, 101] * 75 + [100, 96, 96, 91.20, 91.20]
    return pd.DataFrame({"Date": dates, "SPY": closes, "TLT": closes}), dates


def missing_session_case():
    """Compare model hits before and after deleting a scheduled quiet close."""
    complete, schedule = missing_session_prices()
    gapped = complete.loc[complete.Date.ne("2024-01-03")]
    checked = risk.forecasts(complete, expected_sessions=schedule)
    unchecked = risk.forecasts(gapped)
    rows = []
    for label, tape in (
        ("Complete calendar", checked),
        ("Wednesday omitted", unchecked),
    ):
        for model in ("Raw", "Filtered"):
            hits = tape["Loss %"].gt(tape[f"{model} VaR %"])
            thursday = tape.loc[tape["Outcome date"].eq("2024-01-04")].iloc[0]
            rows.append(
                {
                    "Input": label,
                    "Model": model,
                    "Hit tape": "".join(hits.astype(int).astype(str)),
                    "Adjacent pairs": diagnostics(hits)["n11"],
                    "Thursday forecast as of": thursday["As of"],
                    "Thursday loss %": thursday["Loss %"],
                }
            )
    return pd.DataFrame(rows)


def explore(frame, *, expected_sessions=None):
    tape = risk.forecasts(frame, expected_sessions=expected_sessions)
    return pd.DataFrame(
        [
            {"Model": model, **diagnostics(tape["Loss %"] > tape[f"{model} VaR %"])}
            for model in ("Raw", "Filtered")
        ]
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--adjacency-case"]:
        print(
            "Original synthetic teaching data | order randomized conditional on hit count"
        )
        print(adjacency_case().to_string(index=False, float_format="{:.3f}".format))
    elif sys.argv[1:] == ["--cutoff-case"]:
        print("Original synthetic losses | 40 equally likely outcomes")
        print(cutoff_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--missing-session-case"]:
        print("Original synthetic closes | a missing Wednesday is not a market holiday")
        print(
            missing_session_case().to_string(index=False, float_format="{:.2f}".format)
        )
        complete, schedule = missing_session_prices()
        try:
            explore(
                complete.loc[complete.Date.ne("2024-01-03")], expected_sessions=schedule
            )
        except ValueError as error:
            print(f"Calendar check: {error}")
    else:
        lab.run(__file__, fetch, explore)
