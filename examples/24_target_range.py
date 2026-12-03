"""Put analyst targets on one scale

How far are high, median and low targets from the same quoted price?

Read the current price and target summary from a single MSFT response.
Reshape targets into named rows so mean and median are not confused.
Scale each target relative to current price. For the two synthetic snapshots, separate the effect of the share price from the effect of a changing target summary.

Find a target that rose while its distance from the share price fell. Can you reconcile the change from the two effects?

Target distance is not an expected return or a probability. A changing summary may reflect contributor changes rather than revisions by the same analysts; the live response is not a vintage archive.

Theory
------
A target is measured from today's price. If a share trades at $100, a $120 target sits 20% above it.
If the share then reaches $120, that gap vanishes even if no analyst changes an estimate. The low,
median, mean and high describe the targets on file. They are neither odds of reaching those prices
nor estimates of return including dividends.

The mean and median can be in either order, but both must lie inside the reported low and high for
the same snapshot. Reject contradictions rather than swapping labels. If one bound is missing, still
check the other; do not infer a missing number.

For two snapshots, use a price-first bridge. Hold the old target fixed and move
the price to its new level: the difference in distance is the quote effect.
Then change the target at the new price: that is the target-summary effect.
The two components add to the total distance change, in percentage points.
Order matters for attributing the interaction, so state the convention.
In the fictional median example, $120 on $100 becomes $126 on $110:
a higher target, but distance falls from 20% to about 14.55%. The quote
effect is about −10.91 points and the target effect is +5.45 points.
"""

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("get_analyst_price_targets", "Target distance from quote", 2)


def fetch():
    targets = yf.Ticker("MSFT").get_analyst_price_targets()
    values = pd.Series(targets).reindex(["low", "median", "mean", "high"])
    if values.dropna().empty:
        raise ValueError("no analyst targets")
    return (
        values.rename_axis("Statistic")
        .reset_index(name="Target")
        .assign(Current=targets.get("current"))
    )


def check_target_bounds(snapshot, target):
    observed = dict(zip(snapshot["Statistic"], target))
    low, high = observed.get("low"), observed.get("high")
    if pd.notna(low) and pd.notna(high) and low > high:
        raise ValueError("inconsistent target bounds: low exceeds high")
    for label in ("mean", "median"):
        value = observed.get(label)
        if pd.notna(value) and (
            (pd.notna(low) and value < low) or (pd.notna(high) and value > high)
        ):
            raise ValueError(
                f"inconsistent target bounds: {label} outside the reported range"
            )


def explore(frame):
    current = lab.usable_prices(pd.to_numeric(frame["Current"], errors="coerce"))
    target = lab.usable_prices(pd.to_numeric(frame["Target"], errors="coerce"))
    result = frame.assign(**{"Distance %": 100 * (target / current - 1)})
    if "Snapshot date" not in frame:
        check_target_bounds(frame, target)
        return result

    dates = frame["Snapshot date"]
    if not lab.valid_session_dates(dates).all() or dates.nunique() != 2:
        raise ValueError("need exactly two ISO snapshot dates")
    if not frame["Statistic"].isin(["low", "median", "mean", "high"]).all():
        raise ValueError("unknown target statistic")
    if frame.duplicated(["Snapshot date", "Statistic"]).any():
        raise ValueError("duplicate statistic within a snapshot")
    if current.groupby(dates).nunique().gt(1).any():
        raise ValueError("each snapshot must use one common share price")
    earlier, later = sorted(dates.unique())
    for day in (earlier, later):
        is_day = dates.eq(day)
        check_target_bounds(frame.loc[is_day], target.loc[is_day])
    old = (
        pd.DataFrame(
            {
                "Statistic": frame["Statistic"],
                "Prior target": target,
                "Prior current": current,
            }
        )
        .loc[dates.eq(earlier)]
        .set_index("Statistic")
    )
    prior_target = frame["Statistic"].map(old["Prior target"]).where(dates.eq(later))
    prior_current = frame["Statistic"].map(old["Prior current"]).where(dates.eq(later))
    complete = (
        prior_target.notna() & prior_current.notna() & target.notna() & current.notna()
    )
    quote_effect = 100 * (prior_target / current - prior_target / prior_current)
    target_effect = 100 * ((target - prior_target) / current)
    change = 100 * (target / current - prior_target / prior_current)
    return (
        result.assign(
            **{
                "Distance change pp": change.where(complete),
                "Quote effect pp": quote_effect.where(complete),
                "Target effect pp": target_effect.where(complete),
            }
        )
        .sort_values("Snapshot date", kind="stable")
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
