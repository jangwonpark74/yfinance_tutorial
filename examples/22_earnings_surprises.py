"""Reconstruct an earnings surprise

By how much did reported GAAP EPS differ from its estimate?

Request earnings history on an explicit GAAP basis.
Subtract consensus EPS from actual EPS for each quarter. In the synthetic archive, choose only a consensus available by the stated decision time.
Divide the difference by the absolute estimate to keep the beat direction interpretable for negative forecasts.

In the synthetic input, move the delayed consensus availability to before the cutoff. Does the same actual turn a beat into a miss? Then try an estimate of zero.

The quarter label is not the release timestamp. Live and saved Yahoo rows lack a verified pre-release consensus timestamp. Even with an archive, the actual EPS is an outcome known after the decision, not an input to a strategy.

Theory
------
Can a company lose money and still beat expectations? Yes: if analysts expected a $1.00 loss per
share and the actual loss is $0.80, the company earned $0.20 per share more than expected. Divide by
the size of the expected loss, $1.00, to get a positive 20% surprise. An estimate of exactly zero
still lets you calculate the dollar difference, but not the percentage.

If the feed omits actuals or estimates entirely, keep any finite EPS it did supply and leave both
surprise fields blank on incomplete quarters, including when replaying local inputs. An invalid EPS
cell is also unknown. No missing EPS is treated as zero.

The fictional archive separates when the consensus describes the market
(Consensus observed) from when the researcher could obtain it (Consensus
available). The decision must precede the earnings release. Among records
available by the decision, use the latest observation; if it was corrected
before the cutoff, use its latest eligible version. Do not substitute a
later estimate for a quarter without an eligible record. If the latest
eligible estimate is missing, leave the surprise blank. These rules assume
a common GAAP USD-per-share basis; the exercise cannot audit an actual feed.

The actual EPS is a separate outcome. It only needs to appear once for a
quarter, even if it is attached to a consensus row too late for the decision.
For example, if $1.00 is the last eligible estimate and the later row pairs
a $1.30 estimate with the $1.20 actual, use $1.00 and $1.20: a $0.20 beat,
or 20%. Do not use the late $1.30 estimate. If no finite actual is supplied,
keep the eligible estimate and leave both surprises blank. Conflicting finite
actuals require reconciliation before scoring.
"""

from numbers import Real

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("get_earnings_history", "EPS surprise in dollars and percent", 2)
CLOCKS = ("Consensus observed", "Consensus available", "Decision time", "Release time")


def fetch():
    data = yf.Ticker("MSFT").get_earnings_history(methodology="gaap")
    # A whole EPS field can be absent from the provider frame, not just one cell.
    eps = usable_eps(lab.check(data))
    if eps.isna().all().all():
        raise ValueError("no finite actual or estimated EPS in GAAP earnings history")
    return lab.dated(eps).rename(columns={"Date": "Quarter"})


def finite_eps(value):
    return (
        isinstance(value, Real) and not isinstance(value, bool) and np.isfinite(value)
    )


def usable_eps(frame):
    """Keep finite EPS and represent a missing column or invalid cell as unknown."""
    fields = frame.reindex(columns=["epsActual", "epsEstimate"])
    return fields.apply(lambda series: series.where(series.map(finite_eps))).astype(
        float
    )


def select_vintages(frame):
    """Match each retrospective outcome to an estimate knowable before release."""
    if not lab.valid_session_dates(frame["Quarter"]).all():
        raise ValueError("expected ISO quarter-end dates")
    clocks = pd.DataFrame(
        {name: lab.exchange_times(frame[name], "UTC") for name in CLOCKS}
    )
    if clocks.isna().any().any():
        raise ValueError("all four archive clocks are required")
    if (clocks["Consensus observed"] > clocks["Consensus available"]).any():
        raise ValueError("consensus cannot be available before it was observed")
    if (clocks["Decision time"] >= clocks["Release time"]).any():
        raise ValueError("decision must precede the release")
    if (
        clocks.assign(Quarter=frame["Quarter"])
        .duplicated(["Quarter", "Consensus observed", "Consensus available"])
        .any()
    ):
        raise ValueError("duplicate consensus vintage")
    frame = frame.assign(**usable_eps(frame))
    rows = []
    for quarter, group in frame.groupby("Quarter"):
        timing = clocks.loc[group.index]
        if any(
            timing[name].nunique() != 1 for name in ("Decision time", "Release time")
        ):
            raise ValueError(f"{quarter}: conflicting decision or release times")
        outcomes = group["epsActual"].dropna().unique()
        if len(outcomes) > 1:
            raise ValueError(f"{quarter}: conflicting actual EPS")
        actual = outcomes[0] if len(outcomes) else np.nan
        eligible = timing.loc[timing["Consensus available"] <= timing["Decision time"]]
        selected = group.iloc[0].to_dict()
        if eligible.empty:
            selected.update(
                {
                    "epsEstimate": np.nan,
                    "Consensus observed": None,
                    "Consensus available": None,
                }
            )
            selected["Vintage status"] = "No consensus available by decision"
        else:
            order = eligible.sort_values(["Consensus observed", "Consensus available"])
            selected = group.loc[order.index[-1]].to_dict()
            if pd.isna(selected["epsEstimate"]):
                selected["Vintage status"] = "Selected vintage has no estimate"
            else:
                selected["Vintage status"] = "Consensus available by decision"
        selected["epsActual"] = actual
        rows.append(selected)
    return pd.DataFrame(rows).reset_index(drop=True)


def explore(frame):
    supplied = set(CLOCKS).intersection(frame.columns)
    if supplied:
        if supplied != set(CLOCKS):
            raise ValueError("provide all four archive clocks")
        frame = select_vintages(lab.check(frame).reset_index(drop=True))
    eps = usable_eps(frame)
    diff = eps["epsActual"] - eps["epsEstimate"]
    base = eps["epsEstimate"].abs()
    return frame.assign(
        epsActual=eps["epsActual"],
        epsEstimate=eps["epsEstimate"],
        **{"EPS surprise": diff, "Surprise %": 100 * diff / base.where(base > 0)},
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
