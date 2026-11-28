"""Translate a won-denominated close to dollars

When USD/KRW rises, what happens to the USD value of a fixed KRW stock price?

Fetch the Korean share close and KRW=X, quoted as won per US dollar.
Align by date label only; do not fill FX or equity holidays from another session.
Divide the KRW close by positive KRW per USD to obtain an indicative USD price.

Keep the share price fixed and raise KRW per USD by 10%. Which direction does the USD value move?

The equity and FX daily closes are not simultaneous. This translation is illustrative, not an executable FX hedge.

Theory
------
Write the units before choosing between multiplication and division: (KRW/share) ÷ (KRW/USD)
= USD/share. A ₩70,000 share is $50 at ₩1,400 per dollar but $56 at ₩1,250, even if its
Korean price never moves. Across two dates the dollar growth factor equals the local
share-price factor divided by the exchange-rate factor. Matching date labels gives an
indicative translation; it does not establish that the FX and equity quotes were executable
at the same instant.
"""

import yfinance as yf
import lab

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


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    prices = lab.usable_prices(frame[["005930.KS", "KRW=X"]])
    return frame.assign(
        **{"Indicative USD": prices["005930.KS"] / prices["KRW=X"]}
    ).tail(8)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
