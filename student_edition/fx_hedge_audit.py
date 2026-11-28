"""Reconcile a one-period KRW report with a fixed USD forward notional."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, DecimalException
import json
from pathlib import Path


def utc(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def number(value):
    x = Decimal(value)
    if not x.is_finite():
        raise ValueError("ledger amounts and quotes must be finite")
    return x


def audit(case):
    start, end, spot, forward, sold = (number(case[k]) for k in (
        "initial_usd", "final_usd", "initial_spot_krw_per_usd",
        "forward_krw_per_usd", "notional_usd_sold",
    ))
    if min(start, spot, forward) <= 0 or min(end, sold) < 0:
        raise ValueError("require positive starting wealth and rates; end value and sold notional must be nonnegative")
    maturity, cutoff = utc(case["maturity_utc"]), utc(case["report_cutoff_utc"])
    fixing = case.get("fixing")
    if fixing is None or cutoff < maturity:
        return None
    observed, available = utc(fixing["observed_utc"]), utc(fixing["available_utc"])
    if available < observed:
        raise ValueError("fixing cannot be available before it is observed")
    if observed != maturity or available > cutoff:
        return None
    settle = number(fixing["krw_per_usd"])
    if settle <= 0:
        raise ValueError("fixing rate must be positive")
    opened = start * spot
    unhedged = end * settle
    forward_pnl = sold * (forward - settle)  # Sell USD, receive KRW.
    hedged = unhedged + forward_pnl
    residual = end - sold
    return {
        "Opening wealth (KRW)": f"{opened:,.2f}",
        "Unhedged ending wealth (KRW)": f"{unhedged:,.2f}",
        "Unhedged return": f"{unhedged / opened - 1:+.2%}",
        "Forward settlement (KRW)": f"{forward_pnl:+,.2f}",
        "Hedged ending wealth (KRW)": f"{hedged:,.2f}",
        "Hedged return": f"{hedged / opened - 1:+.2%}",
        "Asset change at initial spot (KRW)": f"{(end - start) * spot:+,.2f}",
        "Forward-rate difference (KRW)": f"{sold * (forward - spot):+,.2f}",
        "Unhedged USD at maturity": f"{residual:+,.2f}",
        "FX on remaining USD (KRW)": f"{residual * (settle - spot):+,.2f}",
        "Hedged profit (KRW)": f"{hedged - opened:+,.2f}",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("fx_hedge_case.json"))
    args = parser.parse_args()
    try:
        report = audit(json.loads(args.input.read_text(encoding="utf-8")))
    except (DecimalException, KeyError, TypeError, ValueError, OSError) as exc:
        parser.exit(2, f"FX hedge report withheld: {exc}\n")
    print("Original synthetic teaching data")
    if report is None:
        print("Pending: exact maturity fixing was not available at the report cutoff.")
        return
    for label, value in report.items():
        print(f"{label}: {value}")


if __name__ == "__main__":
    main()
