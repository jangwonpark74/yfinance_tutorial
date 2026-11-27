"""Separate trading volume from open interest

Can today’s trading volume exceed outstanding open interest?

Keep the same near-spot strike neighbourhood for calls and puts.
Sum the returned volume and open interest separately by expiry and side, tracking the number of nonmissing fields.
Compare volume to open interest only for complete sides and a positive denominator.

Set one volume to missing. Why should the ratio be suppressed instead of treating the contract as untraded?

Volume is turnover and open interest is a stock of contracts, often on a different refresh clock. Their ratio is not net buying or closing flow.
"""

import pandas as pd
import yfinance as yf
import lab
from chain_input import near_strikes

CAPABILITY = ("option_chain + aggregation", "Volume vs open interest", 2)


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0])


def explore(frame):
    rows = []
    for (expiry, side), g in frame.groupby(["Expiry", "Side"]):
        fields = g[["volume", "openInterest"]]
        g = fields.where(fields.ge(0) & fields.lt(float("inf")))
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
