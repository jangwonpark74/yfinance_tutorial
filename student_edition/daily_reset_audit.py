"""Compare a constant daily leverage target with a naive period multiple."""
import argparse
from decimal import Decimal, DecimalException
import json
from pathlib import Path


def number(value):
    x = Decimal(value)
    if not x.is_finite():
        raise ValueError("inputs must be finite")
    return x


def replay(closes, leverage, fee_bps):
    """Model a fixed fee on opening NAV before each daily return."""
    if len(closes) < 2 or any(close <= 0 for close in closes):
        raise ValueError("need at least two positive benchmark closes")
    cumulative = closes[-1] / closes[0] - 1
    gross = net = Decimal(1)
    fee_factor = 1 - fee_bps / 10_000
    for day, (prior, close) in enumerate(zip(closes, closes[1:]), start=1):
        factor = 1 + leverage * (close / prior - 1)
        if factor <= 0:
            raise ValueError(f"nonpositive daily factor on session {day}")
        gross *= factor
        net *= fee_factor * factor
    return cumulative, leverage * cumulative + Decimal(0), gross - 1, net - 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("daily_reset_cases.json"))
    args = parser.parse_args()
    try:
        tape = json.loads(args.input.read_text(encoding="utf-8"))
        fee = number(tape["cost_bps_per_session"])
        if not 0 <= fee < 10_000:
            raise ValueError("session fee must be in [0, 10000) basis points")
        cases = [(row["name"], [number(close) for close in row["benchmark_closes"]]) for row in tape["cases"]]
    except (DecimalException, TypeError, ValueError, KeyError, OSError) as exc:
        parser.exit(2, f"Daily-reset audit withheld: {exc}\n")
    print("Original synthetic teaching data")
    print("Case | Target | Benchmark | Naive period multiple | Daily-reset gross | Daily-reset net")
    for label, closes in cases:
        for side in (2, -2):
            try:
                benchmark, naive, gross, net = replay(closes, side, fee)
            except (ValueError, DecimalException) as exc:
                print(f"{label} | {side:+}x | Withheld: {exc}")
                continue
            print(f"{label} | {side:+}x | {benchmark:+.4%} | {naive:+.4%} | {gross:+.4%} | {net:+.4%}")


if __name__ == "__main__":
    main()
