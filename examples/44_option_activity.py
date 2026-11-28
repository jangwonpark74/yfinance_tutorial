"""Separate trading volume from open interest

Can today’s trading volume exceed outstanding open interest?

Keep the same near-spot strike neighbourhood for calls and puts.
Reject duplicate contract keys, then sum volume and open interest by expiry and side, tracking the number of nonmissing fields.
Compare volume to open interest only for complete sides and a positive denominator.

Duplicate one option row with a different volume/open-interest ratio from its peers. Why would counting it again change the aggregate? Then set one volume to missing and observe why the ratio is withheld.

Volume is turnover and open interest is a stock of contracts, often on a different refresh clock. Their ratio is not net buying or closing flow. Completeness checks apply to returned contracts; they cannot prove that no strike was omitted.

Theory
------
Volume counts transactions during a period; open interest counts outstanding contracts at a
reference time. A contract can change hands repeatedly without creating a new open position,
so volume divided by open interest can exceed one. The lab divides the group totals, not the
average of strike-level ratios: a small strike should not get the same influence as a large
one merely because each occupies one row. Neither count tells you whether buyers or sellers
initiated the trades.

Within this single-underlying slice, expiry, side and strike identify a
contract. Count it only once. An exact repeat and a conflicting repeat are
both ambiguous without separate evidence about which record is authoritative.
Reject the tape rather than deduplicating by row order or losing rows with a
missing expiry or side in the aggregation.
"""

import pandas as pd
import yfinance as yf
import lab
from chain_input import near_strikes

CAPABILITY = ("option_chain + aggregation", "Volume vs open interest", 2)
KEY = ["Expiry", "Side", "strike"]


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0])


def explore(frame):
    if not set(KEY).issubset(frame.columns):
        raise ValueError("need expiry, side and strike to identify each contract")
    strike = pd.to_numeric(frame["strike"], errors="coerce")
    valid = (lab.valid_session_dates(frame["Expiry"]) & frame["Side"].isin(["call", "put"])
             & strike.gt(0) & strike.lt(float("inf")))
    if not valid.all():
        raise ValueError("invalid expiry, side or strike; cannot identify contract")
    normalized_keys = frame[KEY].assign(strike=strike)
    if normalized_keys.duplicated().any():
        raise ValueError("duplicate contract key (expiry, side, strike)")
    rows = []
    for (expiry, side), g in frame.groupby(["Expiry", "Side"]):
        g = lab.whole_counts(g[["volume", "openInterest"]])
        n = len(g)
        volume = g["volume"].sum(min_count=n)
        oi = g["openInterest"].sum(min_count=n)
        rows.append(
            {
                "Expiry": expiry,
                "Side": side,
                "Contracts": n,
                "Volume fields": g["volume"].count(),
                "OI fields": g["openInterest"].count(),
                "Volume": volume,
                "Open interest": oi,
                "Volume / OI": volume / oi if oi > 0 else None,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
