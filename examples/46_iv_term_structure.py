r"""Compare implied volatility across expirations

Is the near-spot call IV the same around one week and one month?

Calculate calendar days to each SPY expiry in the New York timezone; choose distinct expirations nearest the two target horizons.
For each expiry use the listed call strike closest to that chain’s underlying price. A put-only strike and an attractive IV reading cannot decide the call selection.
Show actual days, selected strike and quoted call IV. The targets are labels, not promises of exact 7- and 30-day contracts.

Make the chosen call’s IV unavailable. Confirm that the comparison remains blank instead of selecting a farther strike with a usable reading. Then run --horizon-case: which expiry has a lower annualized quote but a larger move scale?

Snapshots across expiries are not simultaneous. This compares observed listed maturities, not interpolated constant-maturity volatility.

Theory
------
Volatility is quoted at an annual rate; time to expiry determines how much uncertainty can
accumulate. Under a constant-variance illustration, cumulative variance scales as \(\mathrm{IV}^2 T\). Thus two expiries can show identical annualized IV while the longer option spans
more potential price movement. Conversely, a high near-term IV may reflect a single event
concentrated into fewer days. Compare the actual days and strikes before attributing a slope
to the passage of time.
Choose the nearest listed call using strike and spot only, with ties going to
the lower strike. If its IV is unusable, keep the chosen contract and leave
the comparison blank. Replacing it after seeing IV would change the
moneyness of the term comparison.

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

import pandas as pd
import yfinance as yf
import lab
from chain_input import iv_percentages, near_strikes

CAPABILITY = ("option_chain × expirations", "Listed near-spot IV term structure", 2)


def fetch():
    stock = yf.Ticker("SPY")
    today = pd.Timestamp.now(tz="America/New_York").date()
    days = {e: (pd.Timestamp(e).date() - today).days for e in stock.options}
    available = [e for e in days if days[e] > 0]
    if len(available) < 2:
        raise ValueError("need two future expirations")
    frames = []
    for target in (7, 30):
        expiry = min(available, key=lambda e: (abs(days[e] - target), e))
        available.remove(expiry)
        frames.append(
            near_strikes(stock, expiry, width=1, reference_side="call").assign(
                Days=days[expiry], Target=target
            )
        )
    return pd.concat(frames, ignore_index=True)


def explore(frame):
    chosen = []
    for expiry, chain in frame.groupby("Expiry", dropna=False, sort=True):
        if pd.isna(expiry) or any(chain[key].nunique(dropna=False) != 1 for key in ("Spot", "Days", "Target")):
            raise ValueError("need one spot, day count and target per recorded expiry")
        spot = chain["Spot"].iloc[0]
        if not 0 < spot < float("inf"):
            raise ValueError(f"need a positive finite spot for {expiry}")
        calls = chain.loc[chain["Side"].eq("call")]
        strikes = calls["strike"]
        calls = calls.loc[strikes.gt(0) & strikes.lt(float("inf"))]
        if calls.empty:
            raise ValueError(f"no eligible listed call strike for {expiry}")
        ordered = calls.assign(distance=(calls["strike"] - spot).abs()).sort_values(["distance", "strike"])
        selected = ordered.loc[ordered["strike"].eq(ordered["strike"].iloc[0])]
        if len(selected) != 1:
            raise ValueError(f"duplicate call at the chosen strike for {expiry}")
        chosen.append(selected)
    calls = pd.concat(chosen, ignore_index=True)
    calls["Strike vs spot %"] = 100 * (calls["strike"] / calls["Spot"] - 1)
    calls["Call IV %"], calls["Screened IV %"] = iv_percentages(calls["impliedVolatility"])
    return calls[
        ["Target", "Days", "Expiry", "Spot", "strike", "Strike vs spot %", "Call IV %", "Screened IV %"]
    ].sort_values(["Days", "Expiry"]).reset_index(drop=True)


def horizon_case():
    """Compare total move scales under two fictional annualized volatility quotes."""
    days = pd.Series([7, 30])
    iv = pd.Series([0.30, 0.20])
    variance = iv.pow(2) * days / 365
    return pd.DataFrame({
        "Calendar days": days,
        "Annualized IV %": 100 * iv,
        "Cumulative variance (decimal squared)": variance,
        "Horizon move scale %": 100 * variance.pow(0.5),
    })


if __name__ == "__main__":
    if sys.argv[1:] == ["--horizon-case"]:
        print(horizon_case().to_string(index=False, float_format="{:.6f}".format))
    else:
        lab.run(__file__, fetch, explore)
