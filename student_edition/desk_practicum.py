"""Two offline desk exercises. Rule selection uses classroom bars; auction cases are invented."""

import csv
import runpy
import sys
from math import comb
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent / "examples"
sys.path[:0] = [
    str(HERE.parent),
    str(EXAMPLES),
]  # numbered scripts also use sibling imports
from examples.lab_ids import new_id  # noqa: E402
from examples.practice_data import (  # noqa: E402 - direct ZIP execution
    PROVIDER,
    SCENARIO,
    practice_frame,
)
from examples.trade_replay import START_USD, account  # noqa: E402

# Fixed before either period is scored. Numeric order also breaks ties in selection.
RULES = {
    new_id(136): "162_mean_reversion_zscore.py",
    new_id(137): "163_rsi2_reversal.py",
    new_id(138): "164_three_down_closes.py",
}
DEV_SIGNAL, DEV_LAST = "2025-01-03", "2025-06-27"
LATER_SIGNAL, LATER_LAST = "2025-07-01", "2025-12-31"


def sign_p(wins, losses):
    """One-sided binomial tail conditional on non-ties, assuming independent fair signs."""
    n = wins + losses
    return sum(comb(n, k) for k in range(wins, n + 1)) / 2**n


def holm(raw):
    """Adjust all registered p-values, then restore the original rule labels."""
    ordered = raw.sort_values(kind="stable")
    remaining = pd.Series(range(len(raw), 0, -1), index=ordered.index)
    return (ordered * remaining).cummax().clip(upper=1).reindex(raw.index)


def fresh_book(rows, first_signal, last_trade):
    """Verify the fictional weekday clock, then restart both accounts in cash, including no-fills."""
    dates = pd.bdate_range(first_signal, last_trade).strftime("%Y-%m-%d").tolist()
    period = rows.loc[rows["Trade date"].between(dates[1], dates[-1])]
    if (
        period["Signal date"].tolist() != dates[:-1]
        or period["Trade date"].tolist() != dates[1:]
    ):
        raise ValueError(
            "need every signal date and its next trade date in the classroom calendar"
        )
    days = period.set_index("Signal date")[
        ["Trade date", "Signal close USD", "Open USD", "Close USD", "Allocation"]
    ]
    rule = account(days, days.Allocation)
    daily = account(days, [1.0] * len(days))
    return (
        days.join(rule)
        .assign(**{"Daily entry USD": daily["Equity USD"], "Cash USD": START_USD})
        .reset_index()
    )


def strategy_drill(frame):
    """Select on the development prefix; only the frozen rule gets a later account."""
    prefix = frame.loc[frame.Date <= DEV_LAST]
    records, weekly = [], []
    for number, filename in RULES.items():
        rows = runpy.run_path(str(EXAMPLES / filename))["explore"](prefix)
        book = fresh_book(rows, DEV_SIGNAL, DEV_LAST)
        ends = book.iloc[4::5].reset_index(drop=True)
        week = pd.DataFrame(
            {
                "Lab": number,
                "Week start": book["Trade date"].iloc[::5].to_list(),
                "Week end": ends["Trade date"],
                "Rule start USD": ends["Equity USD"].shift(fill_value=START_USD),
                "Rule end USD": ends["Equity USD"],
                "Daily start USD": ends["Daily entry USD"].shift(fill_value=START_USD),
                "Daily end USD": ends["Daily entry USD"],
            }
        )
        # Compare compounded weeks, including idle days, not just completed trades.
        rule_growth = (
            week["Rule end USD"].to_numpy() / week["Rule start USD"].to_numpy()
        )
        daily_growth = (
            week["Daily end USD"].to_numpy() / week["Daily start USD"].to_numpy()
        )
        edge_bp = 10_000 * (rule_growth - daily_growth)
        weekly.append(week.assign(**{"Active bp": edge_bp}))
        wins, losses = int((edge_bp > 1e-9).sum()), int((edge_bp < -1e-9).sum())
        records.append(
            {
                "Lab": number,
                "First trade": book["Trade date"].iloc[0],
                "Last trade": book["Trade date"].iloc[-1],
                "Wins": wins,
                "Losses": losses,
                "Ties": len(ends) - wins - losses,
                "Mean active bp/week": edge_bp.mean(),
                "Raw p": sign_p(wins, losses),
            }
        )
    trials = pd.DataFrame(records).set_index("Lab")
    trials["Holm p"] = holm(trials["Raw p"])
    chosen = min(RULES, key=lambda number: trials.at[number, "Raw p"])
    trials["Selected"] = trials.index == chosen
    rows = runpy.run_path(str(EXAMPLES / RULES[chosen]))["explore"](frame)
    later = fresh_book(rows, LATER_SIGNAL, LATER_LAST)
    return (
        trials.reset_index(),
        pd.concat(weekly, ignore_index=True),
        later.assign(Lab=chosen),
    )


def execution_drill(path=HERE / "auction_cases.csv"):
    """Mark one independent buy intent per row. Integer cents keep the cash check exact."""
    initial, decision, limit, fee = (
        5_000_000,
        10_000,
        10_050,
        1,
    )  # cents; fee per executed share
    records = []
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            case = row.pop("case")
            x = {key: int(value) for key, value in row.items()}
            intent, price, mark = (
                x["intent_shares"],
                x["auction_cents"],
                x["mark_cents"],
            )
            if min(x.values()) < 0 or min(intent, price, mark) <= 0:
                raise ValueError(
                    f"{case}: need positive intent and prices, nonnegative quantities and cash"
                )
            # Before auction: neither its future trading price nor its offered size is known.
            submitted = min(
                intent, x["prior_auction_shares"] // 10, initial // (limit + fee)
            )
            filled = min(submitted, x["available_shares"]) if price <= limit else 0
            execution, fees, missed = (
                filled * (price - decision),
                filled * fee,
                (intent - filled) * (mark - decision),
            )
            shortfall = execution + fees + missed
            cash = initial - filled * (price + fee)
            dq, dc = filled - x["statement_shares"], cash - x["statement_cash_cents"]
            records.append(
                {
                    "Case": case,
                    "Intent": intent,
                    "Submitted": submitted,
                    "Filled": filled,
                    "Execution USD": execution / 100,
                    "Fees USD": fees / 100,
                    "Missed USD": missed / 100,
                    "Shortfall USD": shortfall / 100,
                    "Shortfall bp": 10_000 * shortfall / (intent * decision),
                    "Ideal P/L USD": intent * (mark - decision) / 100,
                    "Marked P/L USD": (cash + filled * mark - initial) / 100,
                    "Cash USD": cash / 100,
                    "Share difference": dq,
                    "Cash difference USD": dc / 100,
                    "Control": "HALT" if dq or dc else "MATCH",
                }
            )
    return pd.DataFrame(records)


def render_memo(trials, weeks, later, tickets):
    """Describe the frozen classroom decision without changing its evidence tables."""
    selected = trials.loc[trials["Selected"]]
    if len(selected) != 1 or later.empty:
        raise ValueError("memo needs one selected trial and a later ledger")
    winner = selected.iloc[0]
    if not later.Lab.eq(winner["Lab"]).all():
        raise ValueError("memo later ledger does not match the selected lab")
    chosen_weeks = weeks.loc[weeks.Lab.eq(winner["Lab"])]
    if chosen_weeks.empty:
        raise ValueError("memo needs a development week for the selected lab")
    week, ending = chosen_weeks.iloc[0], later.iloc[-1]
    filled = later.loc[later.Shares.gt(0)]
    requested = later.loc[later.Requested.gt(0)]
    if not filled.empty:
        kind, decision = "Filled order", filled.iloc[0]
    elif not requested.empty:
        kind, decision = "Unfilled request", requested.iloc[0]
    else:
        kind, decision = "Idle cash row", later.iloc[0]
    trial_rows = "".join(
        f"| Lab {int(row['Lab'])} | {int(row['Wins'])}/{int(row['Wins'] + row['Losses'])} | "
        f"{row['Raw p']:.3f} | {row['Holm p']:.3f} | {'yes' if row['Selected'] else 'no'} |\n"
        for _, row in trials.iterrows()
    )
    halts = tickets.loc[tickets.Control.eq("HALT")]
    halt_rows = (
        "\n".join(
            f"- {row['Case']}: share difference {int(row['Share difference']):+d}; "
            f"cash difference {row['Cash difference USD']:+.2f} USD (local minus statement)."
            for _, row in halts.iterrows()
        )
        or "No operational HALTs in these independent fictional auction cases."
    )
    return (
        "# Worked classroom decision memo\n\n"
        f"Source: {PROVIDER} ({SCENARIO}); not an observed SPY market tape.\n\n"
        "## Search and selection — [trials.csv](trials.csv)\n\n"
        "| Trial | Wins / non-tied weeks | Raw p | Holm p | Selected |\n"
        "|---|---:|---:|---:|---|\n"
        f"{trial_rows}\n"
        f"Selected Lab {int(winner['Lab'])}; development trades {winner['First trade']} to "
        f"{winner['Last trade']}; raw p {winner['Raw p']:.3f}, Holm p {winner['Holm p']:.3f}. "
        f"The registered family {'cleared' if winner['Holm p'] < 0.05 else 'did not clear'} "
        "the 5% adjusted threshold. The one-sided sign test assumes independent weekly signs; "
        "neither p-value is a probability of profit.\n\n"
        "## One development week — [development_weeks.csv](development_weeks.csv)\n\n"
        f"Lab {int(winner['Lab'])}, {week['Week start']} to {week['Week end']}: "
        f"rule ${week['Rule start USD']:,.2f} → ${week['Rule end USD']:,.2f}; "
        f"daily entry ${week['Daily start USD']:,.2f} → ${week['Daily end USD']:,.2f}; "
        f"active {week['Active bp']:+.3f} bp. This is relative weekly growth, not dollar profit.\n\n"
        "## Later funded account — [later_ledger.csv](later_ledger.csv)\n\n"
        f"Later trade dates {later['Trade date'].iloc[0]} to {ending['Trade date']}; "
        f"first signal {later['Signal date'].iloc[0]}. "
        f"{kind}: signal {decision['Signal date']} → trade {decision['Trade date']}; "
        f"Allocation {decision['Allocation']:.3f}, Requested {int(decision['Requested'])}, "
        f"Shares {int(decision['Shares'])}; Gross ${decision['Gross USD']:,.2f}, "
        f"Costs ${decision['Costs USD']:,.2f}, Net ${decision['Net USD']:,.2f}, "
        f"Equity ${decision['Equity USD']:,.2f}.\n\n"
        f"Final rule equity ${ending['Equity USD']:,.2f}; cash ${ending['Cash USD']:,.2f}; "
        f"daily entry ${ending['Daily entry USD']:,.2f}. "
        f"Difference vs cash {ending['Equity USD'] - ending['Cash USD']:+,.2f} USD; "
        f"vs daily entry {ending['Equity USD'] - ending['Daily entry USD']:+,.2f} USD. "
        "Relative outperformance can coexist with an absolute loss.\n\n"
        "## Operational controls — [tickets.csv](tickets.csv)\n\n"
        f"{halt_rows}\n\n"
        "These auction cases are independent of the dated strategy ledger, not extra trading costs.\n\n"
        "**Decision: collect new evidence; no live-trading approval.** The later classroom "
        "tape is publicly visible, not a sealed market holdout. The separate revenue-vintage "
        "drill teaches release and receipt clocks; it supplies no SPY strategy feature. "
        "Prospective, rights-cleared observations and independently reviewed controls are still missing.\n"
    )


if __name__ == "__main__":
    trials, weeks, later = strategy_drill(practice_frame(new_id(136)))
    tickets = execution_drill()
    memo = render_memo(trials, weeks, later, tickets)
    out = Path("output/desk_practicum")
    out.mkdir(parents=True, exist_ok=True)
    for name, table in [
        ("trials", trials),
        ("development_weeks", weeks),
        ("later_ledger", later),
        ("tickets", tickets),
    ]:
        table.assign(Scenario=SCENARIO).to_csv(out / f"{name}.csv", index=False)
    (out / "decision_memo.md").write_text(memo, encoding="utf-8")
    print(f"{PROVIDER} | {SCENARIO} | wrote four CSVs and decision_memo.md to {out}")
    print(trials.to_string(index=False, float_format="{:.3f}".format))
    print("\nLast later session (USD, not live results):")
    print(
        later[["Lab", "Trade date", "Equity USD", "Daily entry USD", "Cash USD"]]
        .tail(1)
        .to_string(index=False, float_format="{:.2f}".format)
    )
    print("\nIndependent fictional buy tickets:")
    print(
        tickets[
            [
                "Case",
                "Intent",
                "Submitted",
                "Filled",
                "Shortfall USD",
                "Shortfall bp",
                "Control",
            ]
        ].to_string(index=False)
    )
