"""Market inputs and common contracts for the institutional desk casebook.

Yield-index Close fields are percentage yields, never ETF prices. Securities,
liabilities, policy weights, spending and stress shocks are teaching assumptions.
"""

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CURVE = ("^FVX", "^TNX", "^TYX")
FUNDS = ("SPY", "IEF", "QQQ", "TLT")
JOINT = ("^FVX", "^TNX", "SPY", "TLT")
RETURN_EPS = 1e-12  # decimal returns; only for deciding signs near zero
USD_EPS = 1e-12  # dollar comparisons on the $100 model account; not cent rounding


def capture(symbols):
    """One completed quarter. No fill across absent fields or market holidays."""
    raw = yf.download(
        list(symbols),
        start="2024-10-01",
        end="2025-01-01",
        auto_adjust=False,
        group_by="column",
        multi_level_index=True,
        threads=False,
        progress=False,
    )
    raw = lab.check(raw)
    series = {s: raw["Close" if s in CURVE else "Adj Close", s] for s in symbols}
    frame = lab.dated(pd.DataFrame(series))
    panel(frame, symbols)
    return frame


def panel(frame, symbols):
    dates = lab.daily_panel(frame)
    if not set(symbols).issubset(dates):
        raise ValueError(f"need quoted columns {symbols}")
    data = dates.loc[:, list(symbols)]
    data = (
        data.mask(data.map(pd.api.types.is_bool))
        .apply(pd.to_numeric, errors="coerce")
        .astype(float)
    )
    if len(data) < 2 or not np.isfinite(data).all().all():
        raise ValueError(
            "need at least two complete quote rows; do not bridge missing marks"
        )
    for symbol in symbols:
        if symbol in CURVE:
            if (data[symbol] <= -100).any():
                raise ValueError("annual discount base must be positive")
        elif (data[symbol] <= 0).any():
            raise ValueError("adjusted ETF prices must be positive")
    return data


def curve(frame):
    return panel(frame, CURVE).set_axis(["5Y", "10Y", "30Y"], axis=1)


def rows(columns):
    return pd.DataFrame(columns).rename_axis("Date").reset_index()


def pv(face, years, rate):
    """Model USD value using a decimal effective annual spot-rate assumption."""
    if np.any(rate <= -1):
        raise ValueError("scenario rate must exceed -100% for annual discounting")
    return face / (1 + rate) ** years


def bond(y, years=10):
    """Annual $4 coupon, $100 redemption, valued just after a coupon date."""
    return sum(pv(4, t, y) for t in range(1, years + 1)) + pv(100, years, y)


def sensitivities(y):
    times = range(1, 11)
    cash = [(t, pv(104 if t == 10 else 4, t, y)) for t in times]
    price = sum(value for _, value in cash)
    duration = sum(t * value for t, value in cash) / (price * (1 + y))
    convexity = sum(t * (t + 1) * value for t, value in cash) / (price * (1 + y) ** 2)
    return price, duration, convexity


def obligations(frame):
    rates = panel(frame, CURVE[:2]) / 100
    y5, y10 = rates["^FVX"], rates["^TNX"]
    return y5, y10, pv(40, 5, y5), pv(80, 10, y10)


def match_barbell(frame):
    y = curve(frame) / 100
    y5, y10, y30 = y["5Y"], y["10Y"], y["30Y"]
    near, far = pv(40, 5, y5), pv(80, 10, y10)
    d5, d10, d30 = 5 / (1 + y5), 10 / (1 + y10), 30 / (1 + y30)
    liability = near + far
    distinct = ~np.isclose(d30, d5, rtol=1e-12, atol=0)
    long = far * (d10 - d5) / (d30 - d5).where(distinct)
    short = liability - long
    gap = (short * d5 + long * d30 - near * d5 - far * d10) / 10000
    return (
        short,
        long,
        gap,
        np.where(distinct, "Matched", "Indistinguishable durations"),
    )


def reserve_budget(cost):
    """Fund as much of the near claim as $100 buys, without borrowing."""
    cost = cost.mask((cost - 100).abs() <= USD_EPS, 100.0)
    invested = cost.clip(upper=100)
    return invested, 100 - invested, cost - invested


def sleeves(frame):
    r = panel(frame, FUNDS).pct_change(fill_method=None).iloc[1:]
    manager = 0.70 * r.QQQ + 0.30 * r.TLT
    policy = 0.60 * r.SPY + 0.40 * r.IEF
    return r, manager, policy


def effects(frame):
    r, manager, policy = sleeves(frame)
    allocation = 0.10 * (r.SPY - r.IEF)
    selection = 0.60 * (r.QQQ - r.SPY) + 0.40 * (r.TLT - r.IEF)
    interaction = 0.10 * ((r.QQQ - r.SPY) - (r.TLT - r.IEF))
    return allocation, selection, interaction, manager, policy


def spending_returns(frame):
    return panel(frame, ("SPY",)).SPY.pct_change(fill_method=None).iloc[1:]


def linked_report(ledger):
    """Sum all dated effects, not just those visible in the preview."""
    fields = [
        "Linked allocation pp",
        "Linked selection pp",
        "Linked interaction pp",
        "Linked gap pp",
    ]
    return {"Return intervals": len(ledger)}, ledger[fields].sum().to_frame().T


def runway_report(ledger):
    """Show the last cash-funded check and first forced sale if the tape reaches it."""
    sales = np.flatnonzero(ledger["Equity sold USD"].gt(0))
    positions = {0, len(ledger) - 1}
    if len(sales):
        positions.update((max(0, sales[0] - 1), sales[0]))
    return {"Checks requiring an equity sale": len(sales)}, ledger.iloc[
        sorted(positions)
    ]


def spending_path(returns, request, *, at_start=False):
    """USD per $100 initial account. No borrowing; unpaid amounts stay visible."""
    opening = 100.0
    log = []
    for date, r in returns.items():
        due = request(opening)
        available = opening if at_start else opening * (1 + r)
        draw = min(due, available)
        closing = (available - draw) * (1 + r if at_start else 1)
        log.append((date, opening, due, draw, due - draw, closing))
        opening = closing
    return pd.DataFrame(
        log, columns=["Date", "Opening", "Requested", "Paid", "Unpaid", "Closing"]
    ).set_index("Date")


def asset_book(frame):
    """Buy-and-hold total-return sleeves starting at $60 equity and $40 bonds."""
    p = panel(frame, ("SPY", "TLT"))
    return 60 * p.SPY / p.SPY.iloc[0], 40 * p.TLT / p.TLT.iloc[0]
