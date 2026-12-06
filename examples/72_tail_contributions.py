r"""Which holding pays for the portfolio’s worst days?

A bond fund has losses of its own. Does it add to or absorb losses on the days a 60% SPY / 40% TLT portfolio suffers most?

Stand at the close before the first observed 2024 session. Use 125 previous paired returns and rank days by portfolio loss, not by either ETF alone.
Average each sleeve’s loss across the same worst 5% of scenario mass. Multiply by its capital weight, then compare with selecting each sleeve’s worst days separately.

Add the two Component ES pp entries. Now add the Weighted standalone pp entries. Which sum recovers portfolio expected shortfall? Why might a positive-weight holding have a negative contribution? Run --reweight-case to see why two tied tail scenarios need not stay tied after a small allocation change.

These are fixed one-session exposures before costs, not the drifted weights of a buy-and-hold account. A short window leaves only a few observations in the tail; it cannot represent every possible crisis.

Theory
------
To find which holding hurt in the portfolio's worst periods, sort days by the loss of the whole
portfolio, not by each holding's separate worst day. Expected shortfall (ES) averages the portfolio
losses in the chosen tail. With 125 equally weighted days, 5% amounts to 6.25 days of probability
weight: six full observations and a quarter of the next if there are no ties. If dates tie at the
boundary, split the remaining weight equally between them.

Now use those same tail dates and weights for stocks and bonds, including a gain if a holding helped
on a bad portfolio day. Multiply each holding's average loss there by its capital weight. The pieces
add back to the portfolio ES because you're averaging parts of the very same losses.

For example, on a portfolio-tail day when stocks lose 8% and bonds gain 2%, a 60/40 mix loses
4%: +4.8 points of stock loss and −0.8 points of bond loss. A bond can offset portfolio tail
risk even though its own worst days show a loss. Selecting its worst days separately breaks
that reconciliation.

A component describes the current portfolio under a chosen tie convention. It is not the
change in ES from reallocating capital. For a fictional tape of 20 equally likely sessions,
let one session lose 10% in SPY only and another lose 15% in TLT only; the other losses are
zero. At 60/40 both scenarios lose 6% and half of each enters the one-session tail.
The component contributions are 3 percentage points each. Near these weights, with
SPY capital fraction \(w\), one full observation fits in the tail, so
\[
\operatorname{ES}_{5\%}(w)=\max\{10w,15(1-w)\}\quad\text{in percentage points}.
\]
Shift one percentage point of capital to SPY and ES rises to 6.10%; shift it to TLT
and ES rises to 6.15%. The worst scenario switches, and there is no single derivative
at the tie. Re-rank losses at proposed allocations instead of carrying over the baseline
tail weights. Equal sharing at the cutoff gives a reproducible attribution, not a unique
way to assign risk when scenarios tie.
"""

import sys

import lab
import pandas as pd
import quant_input as q
import tail_risk as risk

CAPABILITY = (
    "yf.download + historical ES attribution",
    "Asset contributions on common portfolio tail dates",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def attribute(losses):
    var, es, mass = risk.empirical_tail(losses @ risk.WEIGHTS)
    conditional = (
        losses.T @ mass
    )  # average signed loss per sleeve on PORTFOLIO tail days
    standalone = losses.apply(lambda asset: risk.empirical_tail(asset)[1])
    return q.by_asset(
        {
            "Weight %": 100 * risk.WEIGHTS,
            "Loss in portfolio tail %": conditional,
            "Component ES pp": risk.WEIGHTS * conditional,
            "Weighted standalone pp": risk.WEIGHTS * standalone,
            "Portfolio VaR %": var,
            "Portfolio ES %": es,
        }
    )


def reweight_case():
    """Trace the same fictional scenarios across a tied portfolio loss cutoff."""
    losses = pd.DataFrame(
        {"SPY": [10.0, 0.0] + [0.0] * 18, "TLT": [0.0, 15.0] + [0.0] * 18}
    )
    base = risk.WEIGHTS
    rows = []
    for name, shift in [("More TLT", -0.01), ("Baseline", 0.0), ("More SPY", 0.01)]:
        weights = base + pd.Series({"SPY": shift, "TLT": -shift})
        portfolio = losses @ weights
        _, es, mass = risk.empirical_tail(portfolio)
        contributions = weights * (losses.T @ mass)
        rows.append(
            {
                "Allocation": name,
                "SPY weight %": 100 * weights.SPY,
                "SPY-only tail weight %": 100 * mass[0],
                "TLT-only tail weight %": 100 * mass[1],
                "SPY component pp": contributions.SPY,
                "TLT component pp": contributions.TLT,
                "Portfolio ES %": es,
            }
        )
    return pd.DataFrame(rows)


def explore(frame, *, expected_sessions=None):
    losses = risk.asset_losses(frame, expected_sessions=expected_sessions)
    first = risk.evaluation_dates(losses.index)[0]
    history = losses.iloc[first - risk.WINDOW : first]
    return attribute(history).assign(
        **{
            "Window start": history.index[0],
            "As of": history.index[-1],
            "Outcome date": losses.index[first],
            "Scenarios": len(history),
            "Tail mass (days)": len(history) * risk.ALPHA,
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--reweight-case"]:
        print("Original synthetic teaching data | equal scenarios, same 5% tail mass")
        print(reweight_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
