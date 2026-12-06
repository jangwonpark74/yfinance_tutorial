r"""Translate a won-denominated close to dollars

When USD/KRW rises, what happens to the USD value of a fixed KRW stock price?

Fetch the Korean share close and KRW=X, quoted as won per US dollar.
Align by date label only; do not fill FX or equity holidays from another session.
Divide the KRW close by positive KRW per USD to obtain an indicative USD price.

Run --dividend-fx-case. The dividend amount in won is fixed. Why can its dollar value change between the ex-date and payment?

The equity and FX daily closes are not simultaneous. This translation is illustrative, not an executable FX hedge.

Theory
------
How many dollars would buy one Korean share? If it costs ₩70,000 and one dollar buys ₩1,400, divide
to get $50 per share. If a dollar later buys only ₩1,250, the same share is worth $56 even with no
local price change. The units show why you divide:
\(\frac{\mathrm{KRW}/\mathrm{share}}{\mathrm{KRW}/\mathrm{USD}}=\mathrm{USD}/\mathrm{share}\).

Across dates, divide the share's local growth factor by the growth factor of the won-per-dollar
quote. This translates value; it does not establish a trading price. A Korean closing price and an
exchange rate labeled with the same date need not have been available at the same instant.

The separate fictional dividend case keeps a 1,400 KRW per-share entitlement fixed.
It is worth $1.00 at the ex-date translation rate of 1,400 KRW/USD. If the payment
rate is 1,250, the same cash translates to $1.12; at 1,600 it translates to $0.875.
The difference is currency revaluation of the receivable, not a second dividend.
Without a payment-date FX mark, the KRW entitlement and ex-date valuation are still
known, but the USD payment valuation and revaluation are withheld. These are reporting
translations, not actual conversion proceeds, and omit taxes and fees.

**Worked case: a local gain becomes a dollar loss.** Run `--return-case`. The synthetic
stock rises from 70,000 to 73,500 KRW per share, while the FX quote rises from
1,400 to 1,500 KRW per USD. Its marked value falls from $50 to $49. Use the
return on the won in dollars, not the percentage change in the quoted inverse.

\[
r_{\mathrm{FX}}=\frac{X_0}{X_1}-1,\qquad
r_{\mathrm{USD}}=(1+r_{\mathrm{KRW}})(1+r_{\mathrm{FX}})-1
=r_{\mathrm{KRW}}+r_{\mathrm{FX}}+r_{\mathrm{KRW}}r_{\mathrm{FX}} .
\]

Here \(X_t\) is KRW per USD. The exact bridge is +5.00 points from local
price, −6.67 from the won, and −0.33 from their interaction, for −2.00%.
Adding only the first two effects gives −1.67%. The comparison uses two
fictional synchronized equity and FX marks, with no dividends, hedge, or
conversion costs; it is a price return, not the result of an executed conversion.

**Worked case: the same date is not the same information.** Run `--cutoff-case`.
At a fictional 15:30 Seoul reporting cutoff, the latest FX quote received by the
reporting desk is 1,400 KRW/USD, so a 70,000 KRW close is marked at $50. The
15:29 quote of 1,500 only arrives at 15:31 and cannot be used. A later quote
of 1,250 shares the same date but would mark the same equity close at $56.
Pick the latest quote time among quotes received by the cutoff, and show both
times. With no eligible FX quote, withhold the USD mark. The case uses a
single fictional feed and does not model quote staleness or authorize a trade.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("yf.download + FX cross", "Indicative USD translation", 3)


def fetch():
    symbols = ["005930.KS", "KRW=X"]
    raw = yf.download(
        symbols,
        period="1mo",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Close"].reindex(columns=symbols))


def translated_usd(won, krw_per_usd):
    return lab.usable_prices(won) / lab.usable_prices(krw_per_usd)


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    return frame.assign(
        **{"Indicative USD": translated_usd(frame["005930.KS"], frame["KRW=X"])}
    ).tail(8)


def dividend_fx_case():
    """Translate the same fictional cash entitlement at two valuation marks."""
    rows = pd.DataFrame(
        {
            "Case": [
                "Stronger won at payment",
                "Weaker won at payment",
                "Missing FX at payment",
            ],
            "Dividend KRW": 1400,
            "Ex-date KRW per USD": 1400,
            "Payment-date KRW per USD": [1250, 1600, None],
        }
    )
    rows["Ex-date value USD"] = translated_usd(
        rows["Dividend KRW"], rows["Ex-date KRW per USD"]
    )
    rows["Payment value USD"] = translated_usd(
        rows["Dividend KRW"], rows["Payment-date KRW per USD"]
    )
    rows["FX revaluation USD"] = rows["Payment value USD"] - rows["Ex-date value USD"]
    return rows


def return_case():
    """Return two synchronized synthetic marks and an exact base-currency bridge."""
    marks = pd.DataFrame(
        {
            "Mark": ["Start", "End"],
            "Close KRW": [70000, 73500],
            "KRW per USD": [1400, 1500],
        }
    )
    marks["Value USD"] = translated_usd(marks["Close KRW"], marks["KRW per USD"])
    start, end = marks.iloc[0], marks.iloc[1]
    local = end["Close KRW"] / start["Close KRW"] - 1
    currency = start["KRW per USD"] / end["KRW per USD"] - 1
    bridge = pd.Series(
        {
            "Local price contribution pp": 100 * local,
            "Currency contribution pp": 100 * currency,
            "Interaction contribution pp": 100 * local * currency,
            "Additive approximation %": 100 * (local + currency),
            "USD price return %": 100 * (end["Value USD"] / start["Value USD"] - 1),
        }
    )
    return marks, bridge


def cutoff_mark(won, quotes, cutoff):
    """Select a usable mark from one fictional feed with known receipt times."""
    quote_time = lab.exchange_times(quotes["Quote time"], "Asia/Seoul")
    received = lab.exchange_times(quotes["Received at"], "Asia/Seoul")
    limit = lab.exchange_times(pd.Series([cutoff]), "Asia/Seoul").iloc[0]
    if (
        pd.isna(limit)
        or quote_time.isna().any()
        or received.isna().any()
        or not quote_time.is_unique
        or received.lt(quote_time).any()
    ):
        raise ValueError(
            "need a dated cutoff and unique FX quotes with receipt no earlier than quote"
        )
    eligible = quotes.assign(**{"Quote time": quote_time, "Received at": received})
    eligible = eligible.loc[
        received.le(limit) & lab.usable_prices(quotes["KRW per USD"]).notna()
    ]
    if eligible.empty:
        return pd.Series(
            {
                "Quote time": pd.NaT,
                "Received at": pd.NaT,
                "KRW per USD": float("nan"),
                "Indicative USD": float("nan"),
            }
        )
    mark = eligible.sort_values("Quote time").iloc[-1].copy()
    mark["Indicative USD"] = won / mark["KRW per USD"]
    return mark


def cutoff_case():
    quotes = pd.DataFrame(
        {
            "Quote time": [
                "2025-02-12T15:20+09:00",
                "2025-02-12T15:29+09:00",
                "2025-02-12T23:00+09:00",
            ],
            "Received at": [
                "2025-02-12T15:21+09:00",
                "2025-02-12T15:31+09:00",
                "2025-02-12T23:01+09:00",
            ],
            "KRW per USD": [1400, 1500, 1250],
        }
    )
    cutoffs = ["2025-02-12T15:30+09:00", "2025-02-12T23:01+09:00"]
    marks = pd.DataFrame([cutoff_mark(70_000, quotes, cutoff) for cutoff in cutoffs])
    marks.insert(0, "Reporting cutoff", cutoffs)
    return marks.reset_index(drop=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--dividend-fx-case"]:
        print(
            dividend_fx_case().to_string(index=False, float_format=lambda x: f"{x:.4f}")
        )
    elif sys.argv[1:] == ["--return-case"]:
        print("Original synthetic data: a local price gain, measured in dollars.")
        marks, bridge = return_case()
        print(marks.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
        print(bridge.to_string(float_format=lambda x: f"{x:+.2f}"))
    elif sys.argv[1:] == ["--cutoff-case"]:
        print("Original synthetic data: one KRW close, two FX reporting cutoffs.")
        print(cutoff_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
