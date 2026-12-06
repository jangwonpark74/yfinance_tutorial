r"""What does the daily range miss about KOSPI volatility?

Could a Korean equity index have a flat intraday range every day and still expose an overnight holder to risk? Compare two backward-looking measures on the broad KOSPI Composite.

Download daily high, low and close levels for the KOSPI Composite (^KS11), not the KOSPI 200 or its volatility index.
Compare 20 close-to-close log returns with Parkinson’s estimator from the corresponding 20 high–low ranges. Annualize both on a 252-session convention.

Make every high and low equal to that day’s close, but alternate closes between 100 and 110. Predict each estimate before replaying your altered input. Run --path-case to see the opposite: flat closes but visible intraday movement. Run --calendar-case to see why a missing bar and a market closure are not the same.

Intraday ranges do not observe a jump between yesterday’s close and today’s open. Neither historical estimator is the option-implied VKOSPI, which refers to a different underlying, the KOSPI 200.

Theory
------
An index can swing widely during the day and finish almost where it started. A measure that uses
closing prices won't see that daytime journey. Here we first measure the daily change from one KOSPI
Composite close to the next as a log return, \(r_t=\log\!\left(\frac{P_t}{P_{t-1}}\right)\). Twenty
such changes need twenty-one closes. Their standard deviation, put on an annual percentage scale, is
\(100\sqrt{252}\,\operatorname{sd}(r)\). Compare it with a measure based on each day's high and low:
that sees movement within the session but not the gap from yesterday's close to today's open.

Parkinson’s diffusion model relates the expected squared log high/low ratio to 4 log(2) times the session variance. Average the squared log ranges before taking a square root. An overnight jump with no subsequent trading range contributes zero to this estimator but still changes the holder’s close-to-close return. Its efficiency argument assumes a continuously observed, driftless diffusion: holidays, discrete index marks and overnight news are reasons to compare the two estimates, not to declare the smaller one correct.

In the fictional path comparison, one tape alternates closes at 100 and 101 with
no intraday range. The other closes at 100 every day but ranges from 99.5 to 100.5.
The close-based estimate is positive only in the first tape. The range-based estimate
is positive only in the second. For \(n=20\) ranges its full expression is
\[
100\sqrt{\frac{252}{4n\log(2)}
          \sum_{t=1}^n \left[\log\!\left(H_t/L_t\right)\right]^2}.
\]
A close investor sees the between-session jumps; an intraday risk limit must also
account for moves that reverse before the close. Neither estimate tells you the
order in which that day's high and low occurred, and their difference is not a
separate estimate of overnight variance.

Without an independent trading calendar, the replay uses observed dates. A bar
omitted entirely can make a two-session price change look like a one-session return.
In the fictional calendar case the observations are identical. If the omitted date
was a scheduled session, keep the blank row: two adjacent close returns and one
high–low range are unavailable. If the market was scheduled to be closed, no bar
was due; the next available close is the next session's close. For an audit, supply
all exchange session dates for the analysis span, including the preceding close.
Do not build that list from the received bars.
"""

import sys

import lab
import numpy as np
import pandas as pd
import volatility_input as vol
import yfinance as yf

CAPABILITY = (
    "Ticker.history + Parkinson range",
    "Two annualized KOSPI Composite volatility estimates",
    2,
)


def fetch():
    bars = yf.Ticker("^KS11").history(
        start=vol.START, end=vol.END, auto_adjust=False, timeout=15
    )
    return vol.captured_window(lab.dated(lab.check(bars)), "High", "Low", "Close")


def explore(frame, *, expected_sessions=None):
    p = vol.levels(frame, "High", "Low", "Close")
    if expected_sessions is not None:
        sessions = lab.daily_panel(pd.DataFrame({"Date": expected_sessions})).index
        if not p.index.isin(sessions).all():
            raise ValueError("observed bar outside the supplied session calendar")
        p = p.reindex(sessions)
    if len(p) < 21 or ((p.High < p.Low) | (p.High < p.Close) | (p.Close < p.Low)).any():
        raise ValueError(
            "need at least 21 session rows and consistent reported high, low and close levels"
        )
    close_r = np.log(p.Close).diff()
    range_var = np.log(p.High / p.Low).pow(2) / (4 * np.log(2))
    estimates = pd.DataFrame(
        {
            "Close vol %": 100 * np.sqrt(252) * close_r.rolling(20).std(ddof=1),
            "Range vol %": 100 * np.sqrt(252 * range_var.rolling(20).mean()),
        }
    )
    estimates["Close minus range pp"] = (
        estimates["Close vol %"] - estimates["Range vol %"]
    )
    return estimates.iloc[20:].reset_index()


def path_case():
    """Two fictional tapes with variation visible to different measurements."""
    dates = pd.bdate_range("2024-06-03", periods=21).strftime("%Y-%m-%d")
    jumping_close = np.resize([100.0, 101.0], len(dates))
    tapes = [
        (
            "Between-session jumps",
            pd.DataFrame(
                {
                    "Date": dates,
                    "Close": jumping_close,
                    "High": jumping_close,
                    "Low": jumping_close,
                }
            ),
        ),
        (
            "Intraday swings",
            pd.DataFrame({"Date": dates, "Close": 100.0, "High": 100.5, "Low": 99.5}),
        ),
    ]
    return pd.concat(
        [explore(tape).assign(Path=label) for label, tape in tapes], ignore_index=True
    )[["Path", "Close vol %", "Range vol %", "Close minus range pp"]]


def calendar_case():
    """Identical bars interpreted against two different fictional calendars."""
    dates = pd.bdate_range("2024-06-03", periods=22).strftime("%Y-%m-%d")
    close = np.resize([100.0, 101.0], len(dates))
    bars = pd.DataFrame(
        {"Date": dates, "High": close * 1.01, "Low": close * 0.99, "Close": close}
    ).drop(index=5)
    scenarios = [
        ("Missing scheduled bar", dates),
        ("Scheduled closure", dates.delete(5)),
    ]
    return pd.concat(
        [
            explore(bars, expected_sessions=sessions).tail(1).assign(Calendar=label)
            for label, sessions in scenarios
        ],
        ignore_index=True,
    )[["Calendar", "Date", "Close vol %", "Range vol %", "Close minus range pp"]]


if __name__ == "__main__":
    if sys.argv[1:] == ["--path-case"]:
        print("Original synthetic teaching data | two fictional OHLC tapes")
        print(path_case().to_string(index=False, float_format="{:.3f}".format))
    elif sys.argv[1:] == ["--calendar-case"]:
        print(
            "Original synthetic teaching data | identical bars, different fictional calendars"
        )
        print(
            calendar_case().to_string(
                index=False, na_rep="unavailable", float_format="{:.3f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
