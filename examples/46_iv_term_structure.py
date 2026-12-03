r"""Compare implied volatility across expirations

Is the near-spot call IV the same around one week and one month?

Calculate calendar days to each SPY expiry in the New York timezone. Choose the ordered pair closest to the two targets in total absolute days.
For each expiry use the listed call strike closest to that chain’s underlying price. A put-only strike and an attractive IV reading cannot decide the call selection.
Show actual days, selected strike and quoted call IV. The targets are labels, not promises of exact 7- and 30-day contracts.

Make the chosen call’s IV unavailable. Confirm that the comparison remains blank instead of selecting a farther strike with a usable reading. Then run --horizon-case: which expiry has a lower annualized quote but a larger move scale?

Snapshots across expiries are not simultaneous. This compares observed listed maturities, not interpolated constant-maturity volatility.

Theory
------
Would the same annual volatility imply the same amount of movement over a week and a month? No. At a
constant annual rate, cumulative variance grows with time: \(\mathrm{IV}^2 T\), where T is time in
years and IV is expressed as an annual rate. The longer expiry covers more time. Conversely, one
anticipated earnings announcement can concentrate uncertainty in a short option and make its annual
rate look high. Check both the time remaining and the strikes before interpreting the difference.

Choose the nearest listed call using strike and spot only, with ties going to the lower strike. If
its IV is unusable, keep the chosen contract and leave the comparison blank. Replacing it after
seeing IV would change the moneyness of the term comparison. A status flag is not a dollar price.
Require a usable underlying quote and skip call rows with flagged strikes before selecting the
nearest call.

Select the expiries jointly before requesting either chain. Let \((d_s,d_l)\) be an
ordered pair of positive listed day counts. Minimize
\[
\lvert d_s-7\rvert+\lvert d_l-30\rvert,\qquad 0<d_s<d_l.
\]
Break ties by the smaller error to the seven-day target, then by the earlier
expiry pair. With only 1- and 8-day expiries, selecting the nearest match to
seven days first would leave 1 day for the 30-day target. The joint rule assigns
1 day to the short target and 8 days to the long target. Neither is close to a
month; use the actual day counts, not the target labels, to interpret the result.

A saved comparison must use positive whole calendar days and consistent
expiry labels. Subtract each recorded day count from its expiry: the dates
must agree, otherwise the two maturities were not measured from the same
reference date. This checks internal consistency, not when quotes were
captured. The shorter target must precede the longer one. A one-expiry
input can illustrate strike selection but cannot establish a term slope.

The optional fictional comparison uses 7 calendar days at 30% annualized IV
and 30 days at 20%. With an illustrative 365-day year and annualized volatility
\(\sigma\) in decimal units, cumulative variance is \(w=\sigma^2 d/365\)
and the move scale is \(\sqrt{w}\). The seven-day move scale is 4.15%;
the 30-day scale is 5.73% despite the lower annualized quote. These are
directionless scales, not probability bounds. The live snapshots can use
different strikes and observation times, so do not subtract their individual
call variances to infer a forward variance rate. Lab 158 separately applies
time scaling to a Cboe volatility index, not a single option.
"""

import sys
from itertools import combinations

import lab
import pandas as pd
import yfinance as yf
from chain_input import iv_percentages, near_strikes, numeric_field

CAPABILITY = ("option_chain × expirations", "Listed near-spot IV term structure", 2)


def choose_expiries(days):
    """Assign the 7- and 30-day targets to strictly increasing positive maturities."""
    future = sorted(
        (expiry for expiry, d in days.items() if d > 0),
        key=lambda expiry: (days[expiry], expiry),
    )
    pairs = [
        (short, long)
        for short, long in combinations(future, 2)
        if days[short] < days[long]
    ]
    if not pairs:
        raise ValueError("need two distinct future maturities")

    def objective(pair):
        short, long = pair
        short_error = abs(days[short] - 7)
        return (
            short_error + abs(days[long] - 30),
            short_error,
            days[short],
            days[long],
            pair,
        )

    return min(pairs, key=objective)


def fetch():
    stock = yf.Ticker("SPY")
    today = pd.Timestamp.now(tz="America/New_York").date()
    days = {e: (pd.Timestamp(e).date() - today).days for e in stock.options}
    frames = [
        near_strikes(stock, expiry, width=1, reference_side="call").assign(
            Days=days[expiry], Target=target
        )
        for target, expiry in zip((7, 30), choose_expiries(days), strict=True)
    ]
    return pd.concat(frames, ignore_index=True)


def validate_maturities(frame):
    """Check recorded DTEs against each other, not against today's date."""
    maturities = frame[["Expiry", "Days", "Target"]].drop_duplicates().copy()
    days = lab.whole_counts(maturities["Days"])
    targets = lab.whole_counts(maturities["Target"])
    if (
        maturities.empty
        or not lab.valid_session_dates(maturities["Expiry"]).all()
        or not days.gt(0).all()
        or not targets.isin([7, 30]).all()
    ):
        raise ValueError(
            "need real expiry dates, positive whole days and 7/30-day targets"
        )
    maturities["Target"] = targets
    maturities = maturities.sort_values("Expiry")
    if not maturities["Expiry"].is_unique or not maturities["Target"].is_unique:
        raise ValueError("need one day count per expiry and one expiry per target")
    if not maturities["Target"].is_monotonic_increasing:
        raise ValueError("the short target must expire before the long target")
    expiries = pd.to_datetime(maturities["Expiry"], format="%Y-%m-%d")
    references = [
        expiry.toordinal() - int(day)
        for expiry, day in zip(expiries, days.loc[maturities.index], strict=True)
    ]
    if min(references) <= 0 or len(set(references)) != 1:
        raise ValueError("maturities must share a calendar reference date")


def explore(frame):
    # Use row positions so repeated input index labels cannot mix maturities.
    frame = frame.reset_index(drop=True)
    validate_maturities(frame)
    frame["Spot"] = lab.usable_prices(numeric_field(frame["Spot"]))
    frame["strike"] = lab.usable_prices(numeric_field(frame["strike"]))
    chosen = []
    for expiry, chain in frame.groupby("Expiry", dropna=False, sort=True):
        if chain["Spot"].nunique(dropna=False) != 1:
            raise ValueError("need one spot per recorded expiry")
        spot = chain["Spot"].iloc[0]
        if pd.isna(spot):
            raise ValueError(f"need a positive finite spot for {expiry}")
        calls = chain.loc[chain["Side"].eq("call")]
        calls = calls.loc[calls["strike"].notna()]
        if calls.empty:
            raise ValueError(f"no eligible listed call strike for {expiry}")
        ordered = calls.assign(distance=(calls["strike"] - spot).abs()).sort_values(
            ["distance", "strike"]
        )
        selected = ordered.loc[ordered["strike"].eq(ordered["strike"].iloc[0])]
        if len(selected) != 1:
            raise ValueError(f"duplicate call at the chosen strike for {expiry}")
        chosen.append(selected)
    calls = pd.concat(chosen, ignore_index=True)
    calls["Strike vs spot %"] = 100 * (calls["strike"] / calls["Spot"] - 1)
    calls["Call IV %"], calls["Screened IV %"] = iv_percentages(
        calls["impliedVolatility"]
    )
    return (
        calls[
            [
                "Target",
                "Days",
                "Expiry",
                "Spot",
                "strike",
                "Strike vs spot %",
                "Call IV %",
                "Screened IV %",
            ]
        ]
        .sort_values(["Days", "Expiry"])
        .reset_index(drop=True)
    )


def horizon_case():
    """Compare total move scales under two fictional annualized volatility quotes."""
    days = pd.Series([7, 30])
    iv = pd.Series([0.30, 0.20])
    variance = iv.pow(2) * days / 365
    return pd.DataFrame(
        {
            "Calendar days": days,
            "Annualized IV %": 100 * iv,
            "Cumulative variance (decimal squared)": variance,
            "Horizon move scale %": 100 * variance.pow(0.5),
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--horizon-case"]:
        print(horizon_case().to_string(index=False, float_format="{:.6f}".format))
    else:
        lab.run(__file__, fetch, explore)
