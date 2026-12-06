r"""Trade a breakout after a narrow-range day

Does a quiet session followed by a confirmed upside break give a useful entry signal?

Yesterday must have the smallest high-minus-low range of the seven sessions ending yesterday (ties count). Today must close strictly above yesterday’s high. Only then may the next-session opening order be submitted.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --confirmation-case. Identify the three dates and compare the move into confirmation, the overnight gap and the return the simulated account can earn.

This tests an end-of-day confirmation rule. A daily high crossing the level without a closing confirmation is not a signal.

Theory
------
Tell the story in two days. Yesterday was quiet: its high minus its low was the smallest width in
the seven sessions ending yesterday, with ties allowed. Today supplied the direction: its close had
to finish above yesterday's high. A narrow day on its own says nothing about which way price will
break. Using today's width to label the setup, or today's high instead of its close to confirm it,
would count a different pattern.

Write the daily width as \(W_t=H_t-L_t\). The setup condition is
\(W_{t-1}=\min(W_{t-7},\ldots,W_{t-1})\); the confirmation condition
is \(C_t>H_{t-1}\). A tied minimum width qualifies, but a close exactly
at the setup high does not. Ranges of $100.00 to $100.51 and $100.01
to $100.52 are both $0.51 wide in decimal prices. The width comparison
allows only subtraction roundoff, scaled to the largest high in the
lookback, so this tie counts but a one-cent-wider setup does not.

In the fictional case, two bars tie for the narrowest width. The setup
high is $101 and the confirmation bar's high is $104 in both branches.
A $101 close touches the level without a signal; a $103 close confirms.
The previous close was $100, but the simulated order cannot earn that
3% advance or the move from $103 to the next $105 open. It enters at
$105, below the $105.06 limit, and exits at $104. The gross return on
entry notional is \(104/105-1\), about −0.95% before fees. A rising
confirmation and positive opening gap can precede a losing fill. These
independent fictional branches do not validate a trading edge.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + narrow range release",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Break above prior high %"


def fetch():
    return tr.bars("SPY")


def decide(b):
    width = b.High - b.Low
    prior_width = width.shift()
    minimum = prior_width.rolling(7).min()
    prior_high = b.High.shift()
    widest_price_scale = prior_high.rolling(7).max()
    narrow = sr.at_most_with_roundoff(prior_width, minimum, scale=widest_price_scale)
    margin = 100 * (b.Close / prior_high - 1)
    return sr.signal(
        narrow & b.Close.gt(prior_high),
        **{SCORE: margin, "Prior range USD": prior_width, "7d min range USD": minimum},
    )


def explore(frame, *, expected_sessions=None):
    return sr.replay(frame, decide, expected_sessions=expected_sessions)


def confirmation_case():
    """Use identical setup widths and compare two possible confirmation closes."""
    dates = pd.bdate_range("2025-01-06", periods=9).strftime("%Y-%m-%d")
    rows = []
    for name, close in (("Touches at close", 101), ("Confirms at close", 103)):
        bars = pd.DataFrame(
            {
                "Date": dates,
                "Ticker": "DEMO",
                "Open": [100] * 8 + [105],
                "High": [102, 102, 101, 102, 102, 102, 101, 104, 106],
                "Low": [98, 98, 99, 98, 98, 98, 99, 99, 103],
                "Close": [100] * 7 + [close, 104],
                "Adj Close": [100] * 7 + [close, 104],
                "Volume": 1000,
            }
        )
        trade = explore(bars).iloc[-1]
        rows.append(
            (
                name,
                dates[-3],
                trade["Signal date"],
                trade["Trade date"],
                trade["Rule state"],
                100 * (close / 100 - 1),
                100 * (trade["Open USD"] / close - 1),
                (
                    100 * (trade["Close USD"] / trade["Open USD"] - 1)
                    if trade.Shares
                    else float("nan")
                ),
                trade.Shares,
                trade["Net USD"],
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Setup date",
            "Confirmation date",
            "Trade date",
            "Rule state",
            "Into confirmation %",
            "Before entry %",
            "Filled gross return %",
            "Shares",
            "Net USD",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--confirmation-case"]:
        print(
            "Original synthetic teaching data | setup, confirmation and execution are separate"
        )
        print(confirmation_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
