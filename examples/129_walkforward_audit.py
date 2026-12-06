r"""Capstone: audit a walk-forward ETF allocation

Can you compare a forecast-driven allocation with a fair baseline after costs, without using future prices?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
After a 63-return warm-up, form inverse-volatility targets every 21 sessions and compare them with equal weights on exactly the same dates.

Export the scorecard, or use --rebalance-ledger to trace both books' target weights, trades and fees on each rebalance date.

Two years of four US-listed ETFs is a teaching sample, not evidence of robust alpha. Bps fees are assumed, adjusted prices can be revised, and no taxes, impact or funding yield are modeled.

Theory
------
Follow a single rebalance before judging the final balance. For the return labeled row i, the risk
estimates use 63 returns ending at \(i-2\). The most recent row, \(i-1\), is deliberately left out
so the allocation is decided before it earns the return. After the rebalance, prices move the
weights away from their targets until the next trade.

Equal weight is a fairer comparison when it trades on the same dates at the same fee per dollar. It
need not pay the same total fees because its orders can be larger or smaller. Compare what remains
after fees and measure declines from a wealth history that includes the starting cash.

In the saved replay, the first 63-return window ends on April 4, 2023. The return
ending April 5 is skipped, and the target applies to the return ending April 6.
The inverse-volatility target is 27.52% SPY, 20.70% QQQ, 24.23% TLT and 27.55%
GLD, rounded. Both books start in cash, so each trades 100 per 100 starting
wealth and pays 0.10 at the default 10 bp. Equal weight uses the same schedule
but does not estimate volatility. The return-end date is not a claimed fill
date or price. The ledger includes scheduled rebalances only, not every daily
mark or a final liquidation.

Run `uv run --offline --no-sync python examples/129_walkforward_audit.py --rebalance-ledger --csv rebalance-ledger.csv`.
Sum traded notional and fees by policy to recover the scorecard. The CSV
records the replay source, and the ordinary `--csv` still exports the
two-row scorecard when the ledger flag is absent.

**Funding check.** Run `python examples/129_walkforward_audit.py --funding-audit`
to compare the usual fee approximation with a cash-balanced replay of the
same policies. At a 100 bp fee, starting with $100 in cash and buying a
fully invested book cannot mean both a $100 order and a separately funded
$1 fee. The funded purchase is about $99.0099 and the fee is about $0.9901.
Let \(w\) be the risky weights before the trade, \(t\) the target weights
after paying fees, \(c\) the fee rate, and \(k\) the fraction of opening
wealth left after fees. The cash-balanced replay solves
\[
k+c\sum_j\left|k t_j-w_j\right|=1.
\]
The equation works for mixed buys and sells, not just first purchases.
The left side increases with \(k\) under the long-only, unlevered model,
so bisection finds the unique solution. Orders are still fractional,
fully filled at the model mark and subject only to the stated fee, not
spread, slippage, capacity or settlement limits.

A missing close can hide both a price jump and its reversal. It can also move the
21-session rebalance clock. In a synthetic check, removing a scheduled spike from
one ETF makes it look calmer. Its first target rises from 41.60% to 74.82%,
and the first effective return end moves from April 2 to April 3. Equal
weight is still 50% per ETF, but it trades on the shifted schedule too.
For local research, pass an independent exchange-session list as expected_sessions
to explore or rebalance_ledger. Include the full input span and the warm-up closes.
The check rejects missing or unexpected dates before forming returns. The default
CLI uses observed closes and cannot identify a row absent from its input.

The sum of traded fractions uses a different wealth base on each trade date; it is
not the amount traded per 100 starting wealth. Multiply each fraction by the net
account’s opening wealth before that trade’s fee, then add those notionals. Selling
100% of a 150-unit book trades 150 units; selling 100% of a 50-unit book trades 50.
At 10 bp the fees on those exits are 0.15 and 0.05, respectively. The sum of paid
fees is not the terminal return drag: that difference also includes the return
that would have accrued on the cash used to pay fees.

The scorecard ends at the last close with holdings marked to market. It does not sell
them or charge a liquidation fee. Run the optional fictional case to audit an alternative
endpoint: start with 100, allocate half to one risky asset, and let that asset gain 50%.
A 100 bp fee on the initial risky purchase costs 0.50. After the gain, wealth is 124.375,
of which 74.625 is risky. A hypothetical liquidation at the final mark charges the same
rate on the risky value, not on the original allocation or on the cash already held:
\[
W_{\mathrm{cash}}=W_{\mathrm{mark}}-c\,V_{\mathrm{risky}}
=124.375-0.01(74.625)=123.62875.
\]
The extra ledger row processes the sale at unchanged prices; it is not an extra market
return. The final mark is an assumed fill for this comparison, not a claim that a sell
order could be placed after observing that close or filled there without market impact.
"""

import sys

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + walkforward audit",
    "Capstone: audit a walk-forward ETF allocation",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def traded_notional(wealth, traded):
    """Modeled risky buys plus sells on a common scale of 100 starting units."""
    opening_wealth = 100 * wealth.shift(fill_value=1.0)
    return (opening_wealth * traded).sum()


def rebalance_inputs(frame, *, expected_sessions=None):
    if expected_sessions is not None:
        lab.require_session_schedule(frame, expected_sessions)
    r = q.returns(frame)
    targets, timing = [], []
    for i in range(64, len(r), 21):
        history = r.iloc[i - 64 : i - 1]
        vol = history.std()
        if (vol <= 0).any():
            raise ValueError("undefined inverse-vol target")
        inv = 1 / vol
        targets.append(inv / inv.sum())
        timing.append((history.index[0], history.index[-1], r.index[i - 1], r.index[i]))
    if not timing:
        raise ValueError("need at least 65 return observations")
    schedule = pd.DataFrame(
        timing,
        columns=[
            "Window first return end",
            "Window last return end",
            "Skipped return end",
            "Effective return end",
        ],
    ).set_index("Effective return end")
    allocation = pd.DataFrame(targets, index=schedule.index)
    equal = pd.DataFrame(1 / len(r.columns), index=schedule.index, columns=r.columns)
    return schedule, r.loc[schedule.index[0] :], allocation, equal


def replay_books(frame, cost_bps, *, expected_sessions=None, exact_funding=False):
    schedule, returns, inverse, equal = rebalance_inputs(
        frame, expected_sessions=expected_sessions
    )
    for name, weights in [("Inverse volatility", inverse), ("Equal weight", equal)]:
        book = q.account(
            returns, weights, cost_bps=cost_bps, exact_funding=exact_funding
        )
        yield name, schedule, weights, book, (1 + book.Net).cumprod()


def explore(frame, *, cost_bps=10, expected_sessions=None, exact_funding=False):
    rows = []
    for name, schedule, _, book, wealth in replay_books(
        frame,
        cost_bps,
        expected_sessions=expected_sessions,
        exact_funding=exact_funding,
    ):
        notional = traded_notional(wealth, book.Traded)
        peak = wealth.cummax().clip(lower=1)
        drawdown = wealth / peak - 1
        rows.append(
            {
                "Policy": name,
                "From (return end)": book.index[0],
                "Through": book.index[-1],
                "Rebalances": len(schedule),
                "One-way fee bp": cost_bps,
                "Gross %": 100 * ((1 + book.Gross).prod() - 1),
                "Net %": 100 * (wealth.iloc[-1] - 1),
                "Worst drawdown %": 100 * drawdown.min(),
                "Sum of traded fractions": book.Traded.sum(),
                "Traded notional per 100": notional,
                "Fees paid per 100": notional * cost_bps / 10_000,
            }
        )
    return pd.DataFrame(rows)


def rebalance_ledger(
    frame, *, cost_bps=10, expected_sessions=None, exact_funding=False
):
    """Expose only the scheduled rebalances from the scorecard's net account."""
    ledgers = []
    for name, schedule, weights, book, wealth in replay_books(
        frame,
        cost_bps,
        expected_sessions=expected_sessions,
        exact_funding=exact_funding,
    ):
        dates = schedule.index
        opening = (100 * wealth.shift(fill_value=1.0)).loc[dates]
        traded = book.loc[dates, "Traded"]
        notional = opening * traded
        audit = pd.DataFrame(
            {
                "Opening wealth per 100": opening,
                "Traded fraction": traded,
                "Traded notional per 100": notional,
                "One-way fee bp": cost_bps,
                "Fee paid per 100": notional * cost_bps / 10_000,
            }
        )
        labels = schedule.copy()
        labels.insert(0, "Policy", name)
        target = weights.mul(100).add_prefix("Target ").add_suffix(" %")
        ledgers.append(labels.join([target, audit]).reset_index())
    return pd.concat(ledgers).sort_values(
        "Effective return end", kind="stable", ignore_index=True
    )


def funding_audit(frame, *, cost_bps=10, expected_sessions=None):
    """Compare matched policies using identical targets, dates and fee rates."""
    reports = []
    for label, exact in (
        ("Turnover approximation", False),
        ("Cash-balanced orders", True),
    ):
        summary = explore(
            frame,
            cost_bps=cost_bps,
            expected_sessions=expected_sessions,
            exact_funding=exact,
        )
        summary.insert(1, "Funding model", label)
        reports.append(summary)
    return pd.concat(reports, ignore_index=True).sort_values(
        "Policy", kind="stable", ignore_index=True
    )


def liquidation_case():
    """Compare the same synthetic path marked open and hypothetically sold at the mark."""
    returns = pd.DataFrame({"Risky": [0.5, 0.0]}, index=["Mark", "Settle"])
    target = pd.DataFrame({"Risky": [0.5]}, index=["Mark"])
    liquidate = pd.DataFrame({"Risky": [0.5, 0.0]}, index=returns.index)
    cost_bps = 100
    marked = q.account(returns.iloc[:1], target, cost_bps)
    closed = q.account(returns, liquidate, cost_bps, trade_legs=True)
    marked_wealth = 100 * (1 + marked.Net).prod()
    cash = 100 * (1 + closed.Net).prod()
    sale = marked_wealth * closed.Sold.at["Settle"]
    return pd.DataFrame(
        [
            ("Marked, still invested", marked_wealth, 0.0, 0.0),
            ("Sold at final mark", cash, sale, sale * cost_bps / 10_000),
        ],
        columns=[
            "Endpoint",
            "Ending wealth",
            "Terminal sale notional",
            "Terminal sale fee",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--liquidation-case"]:
        print("Original synthetic data: marked wealth versus cash after selling.")
        print(
            liquidation_case().to_string(index=False, float_format=lambda x: f"{x:.5f}")
        )
    elif sys.argv[1:2] in (["--rebalance-ledger"], ["--funding-audit"]):
        flag = sys.argv.pop(1)
        if {"--live", "--record"}.intersection(sys.argv[1:]):
            sys.exit(f"{flag} is offline; use the saved sample, --practice or --input.")
        lab.run(
            __file__,
            fetch,
            rebalance_ledger if flag == "--rebalance-ledger" else funding_audit,
        )
    else:
        lab.run(__file__, fetch, explore)
