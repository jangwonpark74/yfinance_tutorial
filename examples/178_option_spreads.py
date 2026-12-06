r"""Compare spreads on a common scale

How wide is each near-the-money call spread relative to its own midpoint?

At the first listed expiry, choose up to seven listed call strikes closest to the underlying price.
Check both sides for missing or nonfinite prices, a nonpositive bid, and a crossed market.
Divide ask minus bid by the midpoint. The student tape also screens both quote timestamps against a stated decision time.

First replay the timestamp checks. Then run --depth-case: if three books have the same best quotes, what changes when you ask to buy ten contracts?

Historical and live inputs do not establish when either side was available. Even a timestamp-qualified spread does not establish displayed size, quote persistence or a fill.

Theory
------
A twenty-cent gap between the bid and ask is much more expensive on a cheap option. Around a $2
midpoint it is 10% of the midpoint; around $0.50 it is 40%. The lab divides the full gap by the
midpoint: \((a-b)/(b+(a-b)/2)\), where a is the ask and b the bid.

A buyer paying the ask pays half the spread above the midpoint. Selling immediately at the unchanged
bid would cost the other half. This compares quoted prices; it doesn't guarantee either side has
enough contracts for the order.

Choose the call strikes before checking quote quality. A strike listed
only for puts cannot take the place of a call in this sample. An unusable
bid or ask stays visible at the chosen strike rather than being replaced
by a quote farther from the underlying.

The fictional tape supplies the times when each side was visible to the desk;
the last trade time is not a bid or ask timestamp. The classroom policy keeps
a quote only if both sides were available by the decision, neither is older
than 60 seconds, and the timestamps are no more than 10 seconds apart.
These thresholds are not a venue rule. Report price and time failures
separately: quotes can be recent but crossed. Keep raw prices and failure
reasons even when the spread is withheld. Equal positive quotes are locked,
not crossed, and the price arithmetic yields zero. With no side timestamps the historical and
live examples show arithmetic on displayed prices only, not a freshness test.

The optional depth case gives three fictional books the same $4.90 bid and $5.10
ask. A ten-contract buy could average $5.10 or $5.24 if it can fill from the
shown offers. When only five contracts are shown within the $5.30 limit, the
exercise reports five unfilled; it does not assume the rest trade at the last
known offer. Premium dollars use a 100-share multiplier in this fixture.
This is a displayed-depth replay with no queue or changing quotes, not permission
to infer available size from a yfinance chain or a guarantee of an actual fill.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf
from chain_input import near_strikes

CAPABILITY = ("option_chain + bid/ask", "Relative quote spreads", 2)
CLOCKS = ("Bid available", "Ask available", "Decision time")
MAX_AGE_S = 60
MAX_SKEW_S = 10


def fetch():
    stock = yf.Ticker("SPY")
    expiries = stock.options
    if not expiries:
        raise ValueError("no expirations available")
    return near_strikes(stock, expiries[0], reference_side="call")


def explore(frame):
    supplied = set(CLOCKS).intersection(frame.columns)
    if supplied and supplied != set(CLOCKS):
        raise ValueError("provide all three quote clocks or none")
    cols = ["Expiry", "strike", "bid", "ask", *(CLOCKS if supplied else ())]
    rows = frame.loc[frame["Side"].eq("call"), cols].copy()
    bid, ask = rows["bid"], rows["ask"]
    price_status = pd.Series("Valid displayed prices", index=rows.index)
    price_status.loc[ask.lt(bid).fillna(False)] = "Crossed quote"
    price_status.loc[bid.le(0).fillna(False)] = "Nonpositive bid"
    price_status.loc[~(np.isfinite(bid) & np.isfinite(ask)).fillna(False)] = (
        "Nonfinite side"
    )
    price_status.loc[bid.isna() | ask.isna()] = "Missing side"
    rows["Quote price status"] = price_status
    valid = price_status.eq("Valid displayed prices")
    if supplied:
        bid_at, ask_at, decision = (
            lab.exchange_times(rows[name], "UTC") for name in CLOCKS
        )
        bid_age = (decision - bid_at).dt.total_seconds()
        ask_age = (decision - ask_at).dt.total_seconds()
        skew = (bid_at - ask_at).abs().dt.total_seconds()
        status = pd.Series("Within time limits", index=rows.index)
        status.loc[skew.gt(MAX_SKEW_S)] = "Side timestamps too far apart"
        status.loc[bid_age.gt(MAX_AGE_S) | ask_age.gt(MAX_AGE_S)] = "Stale side"
        status.loc[bid_age.lt(0) | ask_age.lt(0)] = "Side not yet available"
        status.loc[bid_age.isna() | ask_age.isna()] = "Missing quote clock"
        rows["Oldest side age s"] = pd.concat([bid_age, ask_age], axis=1).max(
            axis=1, skipna=False
        )
        rows["Side timestamp skew s"] = skew
        rows["Quote time status"] = status
        valid &= status.eq("Within time limits")
    usable_bid, usable_ask = bid.where(valid), ask.where(valid)
    width = usable_ask - usable_bid
    mid = usable_bid + width / 2
    rows["Usable quote"] = valid
    rows["Spread / mid %"] = 100 * (width / mid)
    return rows.sort_values("strike")


def depth_case():
    """Replay ten contracts against fictional offers at or below 530 cents."""
    order_size, limit_cents, multiplier = 10, 530, 100
    rows = []
    for label, levels in (
        ("At top", [(510, 10)]),
        ("Sweep within limit", [(510, 3), (530, 7)]),
        ("Insufficient within limit", [(510, 3), (530, 2), (540, 20)]),
    ):
        remaining = order_size
        premium_cents = 0
        for price, available in levels:
            if price > limit_cents:
                break
            quantity = min(remaining, available)
            premium_cents += price * quantity
            remaining -= quantity
        filled = order_size - remaining
        average = premium_cents / (100 * filled) if filled else None
        rows.append(
            (
                label,
                4.90,
                5.10,
                order_size,
                filled,
                remaining,
                average,
                premium_cents * multiplier // 100,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Book",
            "Bid",
            "Ask",
            "Requested",
            "Filled",
            "Unfilled",
            "Average filled price",
            "Premium paid USD",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--depth-case"]:
        print(depth_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
