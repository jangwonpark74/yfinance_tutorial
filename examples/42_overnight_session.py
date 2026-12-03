r"""Reconcile opening gaps and session moves

How does an opening gap combine with the open-to-close move?

Fetch SPY ordinary opens and closes and order the observed daily bars by date.
Show the prior close date and the number of calendar days to the current open. Divide the open by that prior observed close, and the close by the same day's open.
Multiply the two gross factors. Compare the resulting move with the direct close-to-close price change.

Run --schedule-case with identical observed closes and opens. Which calendar warrants calling the gap overnight, and what evidence survives when it does not? Then run --stop-case. Can the same opening trade trigger both orders without filling either at that trade?

The close-to-open leg is an overnight return only if the two bars are consecutive trading sessions. Calendar days reveal the span, not whether an exchange holiday or an omitted bar explains it. These price moves exclude dividends, spreads and execution costs. A daily open is a mark, not evidence of an executable fill.

Theory
------
Who owned the share when the price moved? If a dollar invested at yesterday's close gains 10%
overnight, it's worth $1.10 at the open. A 10% drop during the session then leaves
\(1.10\times0.90=0.99\) dollars. Someone buying at the open experienced only the drop.

Multiply the overnight factor \(\frac O{C_{t-1}}\) by the session factor \(\frac{C_t}O\). Today's
open appears once above and once below the line and cancels, leaving today's close divided by the
prior close. This reconciles price changes; it does not include cash dividends.

The optional example uses fictional calendar labels. The same Tuesday close at $100
and Thursday open at $105 give a 5% move across two calendar days. If Wednesday was
closed, these are consecutive scheduled sessions and the overnight gap is 5%.
If Wednesday was a session whose bar is missing, keep the observed 5% multi-session
bridge but withhold a Thursday overnight return. The Thursday open-to-close return
still uses only Thursday prices. Supply a complete schedule from an independent source;
the bars themselves cannot distinguish these calendars.

In the separate synthetic stop-order replay, hold 100 shares bought at the prior
$100 close. A $98 sell stop implies a $200 loss only if all shares fill at $98;
that is not a loss cap. The $95 opening trade triggers both orders and marks
the position down $500, but is not a fill. The first subsequent bid is $94.80
for 150 shares. The stop-market fills 100 shares there for a $520 realized loss.
The stop-limit will not sell below its $97 limit. No later bid in this replay
meets that floor, so it retains 100 shares and has a $600 unrealized loss at
the $94 close. Neither branch includes fees.

Replay each order separately. Only last-sale events trigger orders in this
model; only later bid events can fill them. Assume the bid size is accessible
with no queue or routing delay. This artificial event tape is not reconstructed
from yfinance bars. Real brokers can use different trigger rules, and displayed
depth does not guarantee execution. SEC investor bulletin:
https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-15
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = (
    "history + return decomposition",
    "Dated close-to-open and session legs",
    2,
)


def fetch():
    bars = yf.Ticker("SPY").history(period="1mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Open", "Close"]])


def explore(frame, expected_sessions=None):
    frame = lab.daily_panel(frame).reset_index()
    opening, close = lab.usable_prices(frame["Open"]), lab.usable_prices(frame["Close"])
    gap = opening / close.shift()
    session = close / opening
    result = frame[["Date"]].assign(
        **{
            "From close date": frame["Date"].shift(),
            "Calendar days": pd.to_datetime(frame["Date"])
            .diff()
            .dt.days.astype("Int64"),
            "Close to open %": (gap - 1) * 100,
            "Session %": (session - 1) * 100,
            "Compounded %": (gap * session - 1) * 100,
            "Close move %": close.pct_change(fill_method=None) * 100,
        }
    )
    if expected_sessions is not None:
        schedule = lab.daily_panel(pd.DataFrame({"Date": expected_sessions})).index
        positions = frame["Date"].map({label: i for i, label in enumerate(schedule)})
        if positions.isna().any():
            raise ValueError("observed bar lies outside the supplied session schedule")
        skipped = positions.diff().sub(1).astype("Int64")
        result["Skipped scheduled sessions"] = skipped
        result["Overnight on consecutive sessions %"] = result["Close to open %"].where(
            skipped.eq(0)
        )
    return result.tail(6)


def schedule_case():
    """Hold observed prices fixed and change only the independent fictional calendar."""
    dates = ["2025-01-07", "2025-01-09"]
    bars = pd.DataFrame({"Date": dates, "Open": [100, 105], "Close": [100, 110.25]})
    rows = []
    for label, calendar in (
        ("Closed Wednesday", dates),
        ("Missing Wednesday bar", [dates[0], "2025-01-08", dates[1]]),
    ):
        last = explore(bars, expected_sessions=calendar).iloc[-1].to_dict()
        rows.append({"Calendar": label, **last})
    return pd.DataFrame(rows)


def replay_stop(events, *, shares, cost, stop, limit, close):
    """Chronological (time, last/bid, price in cents, accessible bid shares) events."""
    remaining, realized = shares, 0
    trigger = None
    fills = []
    for time, kind, price, size in events:
        if trigger is None:
            if kind == "last" and price <= stop:
                trigger = time, price
        elif kind == "bid" and (limit is None or price >= limit):
            quantity = min(remaining, size)
            if quantity:
                fills.append((time, price, quantity))
                remaining -= quantity
                realized += (price - cost) * quantity
            if remaining == 0:
                break
    return trigger, fills, remaining, realized, (close - cost) * remaining


def stop_case():
    shares, cost, stop, close = 100, 10_000, 9_800, 9_400
    tape = (
        ("09:30:00", "last", 9_500, 0),
        ("09:30:01", "bid", 9_480, 150),
        ("10:00:00", "bid", 9_600, 200),
        ("15:59:59", "bid", 9_390, 100),
    )
    rows = []
    for name, limit in (("Stop-market", None), ("Stop-limit", 9_700)):
        trigger, fills, remaining, realized, unrealized = replay_stop(
            tape,
            shares=shares,
            cost=cost,
            stop=stop,
            limit=limit,
            close=close,
        )
        rows.append(
            {
                "Order": name,
                "Trigger": f"{trigger[0]} @ ${trigger[1] / 100:.2f}",
                "Fills": ", ".join(
                    f"{time} @ ${price / 100:.2f}" for time, price, _ in fills
                )
                or "None",
                "Sold": shares - remaining,
                "Held": remaining,
                "Realized $": realized / 100,
                "Unrealized $": unrealized / 100,
            }
        )
    print(
        f"Illustrative P&L at the stop: ${(stop - cost) * shares / 100:,.2f} (not a loss cap)"
    )
    print(f"Opening mark: ${(tape[0][2] - cost) * shares / 100:,.2f} (not a fill)")
    print(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:.2f}"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--schedule-case"]:
        print(schedule_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    elif sys.argv[1:] == ["--stop-case"]:
        stop_case()
    else:
        lab.run(__file__, fetch, explore)
