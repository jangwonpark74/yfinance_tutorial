"""Compare implied volatility across expirations

Is the near-spot call IV the same around one week and one month?

Calculate calendar days to each SPY expiry in the New York timezone; choose distinct expirations nearest the two target horizons.
For each expiry use the strike closest to the underlying price from that chain, before looking at IV.
Show actual days, selected strike and quoted call IV. The targets are labels, not promises of exact 7- and 30-day contracts.

Swap the 7-day target for 14. Does the slope change if the nearest available contract is a different expiry?

Snapshots across expiries are not simultaneous. This compares observed listed maturities, not interpolated constant-maturity volatility.

Theory
------
Volatility is quoted at an annual rate; time to expiry determines how much uncertainty can
accumulate. Under a constant-variance illustration, cumulative variance scales as IV² × time
in years. Thus two expiries can show identical annualized IV while the longer option spans
more potential price movement. Conversely, a high near-term IV may reflect a single event
concentrated into fewer days. Compare the actual days and strikes before attributing a slope
to the passage of time.
"""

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
            near_strikes(stock, expiry, width=1).assign(
                Days=days[expiry], Target=target
            )
        )
    return pd.concat(frames, ignore_index=True)


def explore(frame):
    calls = frame.loc[frame["Side"].eq("call")].copy()
    calls["Call IV %"], calls["Screened IV %"] = iv_percentages(calls["impliedVolatility"])
    return calls[
        ["Target", "Days", "Expiry", "Spot", "strike", "Call IV %", "Screened IV %"]
    ].sort_values("Days")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
