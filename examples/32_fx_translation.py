"""Translate a won-denominated close to dollars

When USD/KRW rises, what happens to the USD value of a fixed KRW stock price?

Fetch the Korean share close and KRW=X, quoted as won per US dollar.
Align by date label only; do not fill FX or equity holidays from another session.
Divide the KRW close by positive KRW per USD to obtain an indicative USD price.

Keep the share price fixed and raise KRW per USD by 10%. Which direction does the USD value move?

The equity and FX daily closes are not simultaneous. This translation is illustrative, not an executable FX hedge.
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
    fx = frame["KRW=X"]
    return frame.assign(
        **{"Indicative USD": frame["005930.KS"] / fx.where(fx > 0)}
    ).tail(8)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
