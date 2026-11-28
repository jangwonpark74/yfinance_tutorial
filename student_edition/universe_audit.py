"""Show how a later membership list can reverse a synthetic rank IC."""
import argparse
from datetime import datetime
from itertools import groupby
import json
from math import isfinite
from pathlib import Path
from statistics import correlation


def instant(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def membership_at(events, asof):
    """Use only published, effective events; a later publication can revise an event."""
    latest = {}
    seen = set()
    for event in events:
        asset, member = event["asset"], event["member"]
        known, effective = instant(event["known_utc"]), instant(event["effective_utc"])
        key = (effective, known)
        if not isinstance(asset, str) or not asset or type(member) is not bool:
            raise ValueError("membership events require a stable ID and a boolean member flag")
        if (asset, key) in seen:
            raise ValueError(f"ambiguous membership events for {asset}")
        seen.add((asset, key))
        if known <= asof and effective <= asof and (
            asset not in latest or key > latest[asset][0]
        ):
            latest[asset] = (key, member)
    return tuple(sorted(asset for asset, (_, member) in latest.items() if member))


def ranks(values):
    """Average rank within ties; preserve asset ordering for the correlation."""
    out = [0.0] * len(values)
    start = 1
    for _, indices in groupby(sorted(range(len(values)), key=values.__getitem__), values.__getitem__):
        group = list(indices)
        for i in group:
            out[i] = start + (len(group) - 1) / 2
        start += len(group)
    return out


def complete_rank_ic(assets, scores, outcomes):
    columns = []
    for label, data in (("score", scores), ("outcome", outcomes)):
        missing = [
            asset for asset in assets
            if type(data.get(asset)) not in (int, float) or not isfinite(data[asset])
        ]
        if missing:
            raise ValueError(f"missing or unusable {label}: {', '.join(missing)}")
        columns.append([data[asset] for asset in assets])
    if len(assets) < 3 or any(len(set(values)) < 2 for values in columns):
        raise ValueError("need three eligible assets and nonconstant ranks (classroom rule)")
    return correlation(*(ranks(values) for values in columns))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("universe_case.json"))
    args = parser.parse_args()
    try:
        case = json.loads(args.input.read_text(encoding="utf-8"))
        signal, outcome, later = (
            instant(case[key]) for key in ("signal_utc", "outcome_utc", "later_snapshot_utc")
        )
        if not signal < outcome < later:
            raise ValueError("expected signal, outcome, then later snapshot")
        events = case["membership_events"]
        eligible = membership_at(events, signal)
        revised = membership_at(events, later)
        scores, outcomes = case["scores"], case["forward_returns"]
        exact = complete_rank_ic(eligible, scores, outcomes)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
        parser.exit(2, f"Point-in-time rank IC withheld: {exc}\n")

    print("Original synthetic teaching data")
    print(f"Eligible at signal: {', '.join(eligible)}")
    print(f"Point-in-time rank IC: {exact:+.2f}")
    print(f"Later membership: {', '.join(revised)}")
    try:
        biased = complete_rank_ic(revised, scores, outcomes)
    except (ValueError, OverflowError) as exc:
        print(f"Hindsight illustration unavailable: {exc}")
    else:
        print(f"Hindsight rank IC (invalid): {biased:+.2f}")


if __name__ == "__main__":
    main()
