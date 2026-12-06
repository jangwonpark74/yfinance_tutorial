"""Read a Korean stock and ETF in local units

How do you retain leading zeros, the .KS suffix and KRW units in a report?

Request Samsung Electronics and the KODEX 200 ETF as separate .KS listings.
Keep the exact Yahoo identifiers when converting the close panel to a long table.
Label the quoted currency and compare the latest date and price for each series.

Change the ETF to another independently verified Korean listing. What would converting the numeric part to an integer lose?

These are KRW price levels for two known listings, not USD returns. Suffixes and share classes are meaningful.

Theory
------
A Korean stock price is won per share of a particular listing on a particular trading day. Keep the
whole symbol, including leading zeros and the exchange suffix; a company name alone doesn't identify
that price. A fund trading at fewer won per unit isn't necessarily cheaper: splitting every unit in
two would halve the price without changing anyone's investment. Compare changes in the same listing
over time, not the sticker prices of different units.

Require one price row per real session date and one column per exact symbol before reshaping.
Otherwise the long table could give two closes for one listing on one date. Do not resolve a
conflict by keeping the first row or choosing the larger price.

The optional synthetic case turns the long table into a close-of-session
position report. On the requested date, two shares with a valid 100,000 KRW
close contribute 200,000 KRW. The fund has no usable close that day. Its three
units have a last observed mark of 40,000 KRW each from the prior session.
A mixed-date reference adds to 320,000 KRW, but the same-session portfolio
value is unknown, not 200,000 KRW or 320,000 KRW. Report quote dates and
coverage alongside the reference, and never take a later close to repair an
earlier report. The position input must have one quantity per listing. If a book
keeps several lots, reconcile their quantities upstream and pass the total for that
listing; a duplicated row may be a copying error, not another lot. Count only
nonzero positions in the valuation coverage. Zero units contribute zero even
without a price; an unknown quantity is not a zero position. The close date
is a session label; it does not prove when the provider delivered the record or
whether it was executable.

Run `uv run --offline --no-sync python examples/11_korean_listings.py --mark-case`
and reconcile the known subtotal, strict total and mixed-date reference.

"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("yf.download", "KRW close observations", 3)


def fetch():
    symbols = ["005930.KS", "069500.KS"]
    raw = yf.download(
        symbols,
        period="5d",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Close"].reindex(columns=symbols))


def listing_panel(frame):
    """Require a unique listing/session key before reshaping or valuing."""
    if not frame.columns.is_unique:
        raise ValueError("need one column per Yahoo symbol")
    return lab.daily_panel(frame)


def explore(frame):
    return (
        listing_panel(frame)
        .reset_index()
        .melt(id_vars="Date", var_name="Yahoo symbol", value_name="Close KRW")
        .sort_values(["Date", "Yahoo symbol"], ascending=[False, True])
    )


def closing_snapshot(frame, holdings, session):
    """Separate same-session valuation from a last-known, potentially stale reference."""
    if not lab.valid_session_dates(pd.Series([session])).iloc[0]:
        raise ValueError("session must be an ISO YYYY-MM-DD date")
    if not holdings.index.is_unique:
        raise ValueError("need one position quantity per Yahoo symbol")
    holdings = pd.to_numeric(
        holdings.mask(holdings.map(pd.api.types.is_bool)), errors="coerce"
    )
    if not np.isfinite(holdings.to_numpy(dtype=float, na_value=np.nan)).all():
        raise ValueError("need a finite position quantity per Yahoo symbol")
    held = holdings.ne(0)
    panel = listing_panel(frame).reindex(columns=holdings.index)
    eligible = panel.loc[:session].apply(pd.to_numeric, errors="coerce")
    usable = lab.usable_prices(eligible)
    current = usable.reindex([session]).iloc[0]
    last_dates = usable.apply(pd.Series.last_valid_index)
    last_close = usable.apply(
        lambda column: (
            column.dropna().iloc[-1] if column.notna().any() else float("nan")
        )
    )
    rows = pd.DataFrame(
        {
            "Units held": holdings,
            "Close on requested session KRW": current,
            "Same-session value KRW": (holdings * current).where(held, 0),
            "Last valid session": last_dates,
            "Last valid close KRW": last_close,
            "Last-mark value KRW": (holdings * last_close).where(held, 0),
        }
    ).rename_axis("Yahoo symbol")
    values = rows.loc[held, "Same-session value KRW"]
    count = len(values)
    totals = pd.Series(
        {
            "Listings with same-session marks": values.count(),
            "Listings held": count,
            "Known same-session subtotal KRW": values.sum(min_count=min(1, count)),
            "Same-session portfolio value KRW": values.sum(min_count=count),
            "Mixed-date last-mark reference KRW": rows.loc[
                held, "Last-mark value KRW"
            ].sum(min_count=count),
        }
    )
    return rows, totals


def mark_case():
    """Fictional prices and holdings; familiar symbols only for labeling."""
    frame = pd.DataFrame(
        {
            "Date": ["2025-02-11", "2025-02-12", "2025-02-13"],
            "005930.KS": [98_000, 100_000, 110_000],
            "069500.KS": [40_000, None, 42_000],
        }
    )
    return closing_snapshot(
        frame, pd.Series({"005930.KS": 2, "069500.KS": 3}), "2025-02-12"
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--mark-case"]:
        print(
            "Original synthetic data: KRW marks for the requested 2025-02-12 session."
        )
        marks, totals = mark_case()
        print(marks.to_string(float_format="{:,.0f}".format, na_rep="Withheld"))
        print()
        print(totals.to_string(float_format="{:,.0f}".format, na_rep="Withheld"))
    else:
        lab.run(__file__, fetch, explore)
