"""Collect a small, symmetric-underlying-reference slice from one live option chain."""
import pandas as pd

import lab


def near_strikes(stock, expiry, width=7):
    """Use the SAME strikes for calls and puts, near this response's underlying quote."""
    chain = stock.option_chain(expiry)
    spot = (chain.underlying or {}).get("regularMarketPrice")
    if not spot or not (0 < spot < float("inf")):
        raise ValueError("missing positive underlying quote")
    fields = ["strike", "bid", "ask", "volume", "openInterest", "impliedVolatility"]
    sides = []
    for name, table in (("call", chain.calls), ("put", chain.puts)):
        part = lab.check(table).reindex(columns=fields).copy()
        part["Side"] = name
        sides.append(part)
    rows = pd.concat(sides, ignore_index=True)
    strikes = rows["strike"].dropna().drop_duplicates().sort_values()
    nearest = strikes.loc[(strikes - spot).abs().nsmallest(width).index]
    return rows.loc[rows["strike"].isin(nearest)].assign(Expiry=expiry, Spot=spot)
