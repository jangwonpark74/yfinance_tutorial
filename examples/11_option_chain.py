r"""Inspect an option-chain snapshot

Which call strikes sit closest to the underlying quote, and do they have a usable spread?

List SPY expirations, select the first available expiry and request its option chain. Read the underlying quote from the same response.
Keep only positive, finite strikes, then take up to five calls nearest that quote. A usable strike can still have a missing bid or ask.
Calculate a midpoint only for positive, non-crossed quotes. Show provider implied volatility as a percentage, not as a historical volatility estimate.

Compare bid, ask and midpoint. Which columns would stop you from mistaking this snapshot for an executable trading price?

A contract can have stale or missing quotes. Its midpoint is not an execution price, and one chain snapshot cannot tell you what the option was worth on earlier dates.

Theory
------
Would you pay the same price in these two markets? With a $1 bid and $3 ask, the midpoint is $2.
With a $1.90 bid and $2.10 ask, it is also $2. But an immediate buyer looking at the displayed
offers sees $3 in the first market and $2.10 in the second. The midpoint is a reference, not a
promised fill.

Implied volatility (IV) works backward: what level of price variability would make a pricing model
reproduce an option premium? Checking the bid and ask doesn't independently verify the provider's
IV.

A True/False flag is neither a dollar quote nor an implied volatility. If a $6 ask has a bid
recorded as True, leave the midpoint blank rather than inventing a $1 bid and $3.50 midpoint. A
valid IV can still be shown when the premium quote is unusable.

**Worked case: test the offer, not just the midpoint.** Run `--intrinsic-case` with synthetic
quotes for an immediately exercisable American call with a $95 strike. At a
synchronized spot of $100, intrinsic value is $5. A $3 bid and $6 ask give a
$4.50 midpoint below intrinsic value, but the offer is $1 above it.

\[
I_{\mathrm{call}}=\max(S-K,0),\qquad
\text{offer less intrinsic}=a-I_{\mathrm{call}} .
\]

Pairing the same option quote with a stale $104 spot instead suggests $9 of
intrinsic value, an apparent $3 shortfall at the ask. The check withholds that
diagnostic because the two marks are not synchronized. For comparison, a
synchronized $4 ask is flagged as $1 below intrinsic, which warrants checking
the quote, exercise terms and timestamps, not calling the difference a tradable
profit. Underlying execution, fees, quote depth and access are not modeled.
The live response alone does not establish that every mark has the same timestamp.
"""

import sys

import lab
import pandas as pd
import yfinance as yf
from chain_input import iv_percentages, numeric_field


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    chain = stock.option_chain(expiries[0])
    spot = (chain.underlying or {}).get("regularMarketPrice")
    if pd.api.types.is_bool(spot) or not spot or not 0 < spot < float("inf"):
        raise ValueError("missing underlying quote")
    fields = ["contractSymbol", "strike", "bid", "ask", "impliedVolatility"]
    calls = lab.check(chain.calls).reindex(columns=fields).reset_index(drop=True)
    strikes = lab.usable_prices(numeric_field(calls["strike"])).dropna()
    if strikes.empty:
        raise ValueError(f"no valid call strikes for {expiries[0]}")
    nearest = (strikes - spot).abs().nsmallest(5).index
    return (
        calls.assign(strike=strikes).loc[nearest].assign(Expiry=expiries[0], Spot=spot)
    )


def explore(frame):
    rows = frame.copy()
    rows[["bid", "ask"]] = rows[["bid", "ask"]].apply(numeric_field)
    bid, ask = rows["bid"], rows["ask"]
    valid = bid.gt(0) & ask.ge(bid) & ask.lt(float("inf"))
    rows["Mid USD"] = (0.5 * bid + 0.5 * ask).where(valid)
    iv = rows.pop("impliedVolatility")
    rows["Quoted IV %"], rows["Screened IV %"] = iv_percentages(iv)
    return rows.sort_values("strike")


def intrinsic_case():
    """Audit three hypothetical marks for the same immediately exercisable call."""
    chain = pd.DataFrame(
        {
            "Case": ["Mid below intrinsic", "Stale underlying", "Ask below intrinsic"],
            "strike": 95,
            "bid": 3,
            "ask": [6, 6, 4],
            "Spot": [100, 104, 100],
            "Synchronized": [True, False, True],
            "impliedVolatility": float("nan"),
        }
    )
    rows = explore(chain)
    rows["Marked intrinsic USD"] = (rows["Spot"] - rows["strike"]).clip(lower=0)
    rows["Mid less marked intrinsic USD"] = (
        rows["Mid USD"] - rows["Marked intrinsic USD"]
    )
    rows["Ask less marked intrinsic USD"] = rows["ask"] - rows["Marked intrinsic USD"]
    comparable = rows["Synchronized"] & rows["Mid USD"].notna()
    rows["Usable ask gap USD"] = rows["Ask less marked intrinsic USD"].where(comparable)
    return rows.drop(columns=["Quoted IV %", "Screened IV %"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--intrinsic-case"]:
        print("Original synthetic data: compare midpoint and offer to intrinsic value.")
        print(
            intrinsic_case().to_string(
                index=False, float_format=lambda x: f"{x:.2f}", na_rep="Withheld"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
