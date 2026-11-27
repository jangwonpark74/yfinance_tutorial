"""Inspect an option-chain snapshot

Which call strikes sit closest to the underlying quote, and do they have a usable spread?

List SPY expirations, select the first available expiry and request its option chain. Read the underlying quote from the same response.
Take the five call strikes nearest that quote. Keep the contract identifier, expiry, bid, ask and reported implied volatility.
Calculate a midpoint only for positive, non-crossed quotes. Show provider implied volatility as a percentage, not as a historical volatility estimate.

Compare bid, ask and midpoint. Which columns would stop you from mistaking this snapshot for an executable trading price?

Some contracts have stale or empty quotes; midpoint is not an execution price. The chain is a contemporary snapshot, not historical options data.
"""

import yfinance as yf
import lab
from chain_input import iv_percentages


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    chain = stock.option_chain(expiries[0])
    spot = (chain.underlying or {}).get("regularMarketPrice")
    if not spot or not 0 < spot < float("inf"):
        raise ValueError("missing underlying quote")
    calls = lab.check(chain.calls)
    nearest = (calls["strike"] - spot).abs().nsmallest(5).index
    fields = ["contractSymbol", "strike", "bid", "ask", "impliedVolatility"]
    return calls.loc[nearest, fields].assign(Expiry=expiries[0], Spot=spot)


def explore(frame):
    valid = frame["bid"].gt(0) & frame["ask"].ge(frame["bid"]) & frame["ask"].lt(float("inf"))
    frame["Mid USD"] = ((frame["bid"] + frame["ask"]) / 2).where(valid)
    frame["Quoted IV %"], frame["Screened IV %"] = iv_percentages(frame.pop("impliedVolatility"))
    return frame.sort_values("strike")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
