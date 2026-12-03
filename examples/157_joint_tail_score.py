r"""Which forecast priced the severity of a breach better?

Two models can call exactly the same breaches yet disagree about the losses beyond the limit. How can a risk desk compare both promises on the same sessions?

Score each day’s VaR and ES together against the realized 60/40 loss. Use the loss-positive form of FZ0 on every day, not just when the limit was exceeded. Lower average score is better.
Subtract the raw score from the filtered score by outcome date. Resample those paired differences in circular blocks of 1, 5 and 20 sessions; compare the uncertainty about the same mean.

Hold VaR fixed and make ES twice as large. A bigger ES softens the penalty on a severe breach; which term makes that promise costly even on quiet days? Check whether any apparent lead survives the five-day interval. Run --attribution-case to see how one shared breach can reverse the ranking on quiet days.

The score is not a return and the interval is not a probability of future victory. Resampling the observed score differences assumes enough stability across blocks; it neither refits the models nor creates an unseen crisis.

Theory
------
A desk forecasts two things: where the worst losses begin (value at risk, or VaR) and how bad they
average beyond that point (expected shortfall, or ES). Count breaches alone and a tiny miss looks
the same as a disaster. This score grades the two forecasts together on the same realized losses; a
lower average score is better.

Write L for realized loss, v for forecast VaR, e for positive forecast ES and α for the fraction of
outcomes in the tail. The score is \(\frac{\max(L-v,0)}{\alpha e}+\frac ve+\log(e)-1\). The first
term charges for the amount by which loss exceeded the cutoff. Raising e would soften that charge,
but the log term makes a permanently inflated ES costly. Compare models using identical dates and
the same loss units throughout.

Suppose nineteen losses are below a 2% VaR and the twentieth is 6%, with \(\alpha=0.05\). Holding
VaR fixed, ES forecasts of 3% and 6% both have one breach. Using percentage-point units their
mean scores are about 2.099 and 1.792: the lower score rewards the better severity estimate.
On the replay, subtract scores on the same outcome date before resampling blocks so a
difficult session always enters both sides of the comparison.

For model B minus model A, let \(d_t\) be the paired score difference and \(G\) a group
of dates defined by whether neither, one or both models breached. Its contribution to
the overall mean is \(\frac{1}{n}\sum_{t\in G}d_t\), not its own group mean.
Use every date as the denominator so the contributions add back to the full score difference.

In the fictional attribution case, there are 19 zero losses and one 6% loss. Model A
reports 2% VaR and 3% ES; model B reports 1% VaR and 2% ES. Both breach once. The 19
quiet dates contribute −0.544 to B minus A, but the shared breach contributes +1.138.
The overall difference is +0.595, so B scores worse despite winning on 19 dates.
The groups are known only after the outcomes. They explain the result but do not
replace the score on all dates or its paired uncertainty interval.

A shorter replay can still report the same paired mean even when one block
length is too long for an interval. For each block length, require at least
two complete blocks of paired dates. With 20 outcomes, the 1- and 5-session
intervals are computed and the 20-session interval is blank. Keep all 20
dates in each point estimate; do not shorten the block or silently change
the dates to get a result. Two blocks is this helper's minimum, not evidence
that an interval is reliable in a short sample.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q
import tail_risk as risk

CAPABILITY = (
    "yf.download + paired FZ0 scoring",
    "Joint VaR/ES score difference and paired block intervals",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def fz0(loss, var, es):
    """Patton–Ziegel–Chen, eq. 6, sign-transformed from returns to loss percent."""
    loss, var, es = np.broadcast_arrays(loss, var, es)
    if (
        not all(np.isfinite(x).all() for x in (loss, var, es))
        or (es <= 0).any()
        or (es < var).any()
    ):
        raise ValueError(
            "FZ0 requires finite losses, ES > 0 and ES >= VaR; do not clip forecasts"
        )
    return np.maximum(loss - var, 0.0) / (risk.ALPHA * es) + var / es + np.log(es) - 1


def score_case():
    """Reconcile a paired FZ0 spread on an original 20-date loss tape."""
    loss = np.array([0.0] * 19 + [6.0])
    var_a, es_a = 2.0, 3.0
    var_b, es_b = 1.0, 2.0
    difference = fz0(loss, var_b, es_b) - fz0(loss, var_a, es_a)
    breaches = (loss > var_a).astype(int) + (loss > var_b).astype(int)
    rows = []
    for category, count in [
        ("Neither breaches", 0),
        ("One breaches", 1),
        ("Both breach", 2),
        ("All dates", None),
    ]:
        group = difference if count is None else difference[breaches == count]
        rows.append(
            {
                "Outcome group": category,
                "Dates": len(group),
                "Group mean B minus A": group.mean() if group.size else np.nan,
                "Contribution to full mean": group.sum() / len(difference),
            }
        )
    return pd.DataFrame(rows)


def explore(frame, *, expected_sessions=None):
    tape = risk.forecasts(frame, expected_sessions=expected_sessions)
    raw = fz0(tape["Loss %"], tape["Raw VaR %"], tape["Raw ES %"])
    filtered = fz0(tape["Loss %"], tape["Filtered VaR %"], tape["Filtered ES %"])
    difference = filtered - raw  # one paired observation per outcome date
    sessions = len(tape)
    rows = []
    for block in (1, 5, 20):
        lo, hi = (
            q.paired_interval(difference, block)
            if sessions >= 2 * block
            else (np.nan, np.nan)
        )
        rows.append(
            {
                "Block (days)": block,
                "Sessions": sessions,
                "Raw mean FZ0": raw.mean(),
                "Filtered mean FZ0": filtered.mean(),
                "Mean difference": difference.mean(),
                "Lower 95%": lo,
                "Upper 95%": hi,
                "First outcome": tape["Outcome date"].iloc[0],
                "Last outcome": tape["Outcome date"].iloc[-1],
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--attribution-case"]:
        print("Original synthetic teaching data | lower FZ0 is better")
        print(
            score_case().to_string(
                index=False, na_rep="n/a", float_format="{:.5f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
