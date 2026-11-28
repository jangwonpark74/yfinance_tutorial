"""Isolate selection leakage: same training fit window, different selection window."""
import argparse
import csv
from datetime import date
from math import isfinite
from pathlib import Path
from statistics import correlation, linear_regression, mean

FEATURES = ("A", "B")
TRAIN_THROUGH = date(2025, 1, 8)


def read_tape(path):
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["date", *FEATURES, "outcome"]:
            raise ValueError("unexpected tape columns")
        tape = []
        for row in reader:
            if None in row or not all(row.values()):
                raise ValueError("every dated score and outcome is required")
            day = date.fromisoformat(row["date"])
            values = {field: float(row[field]) for field in (*FEATURES, "outcome")}
            if not all(isfinite(value) for value in values.values()):
                raise ValueError("scores and outcomes must be finite")
            if tape and day <= tape[-1][0]:
                raise ValueError("dates must strictly increase")
            tape.append((day, values))
    return tape


def column(rows, key):
    return [row[key] for _, row in rows]


def select(rows):
    """Score magnitudes, with a deterministic A-before-B tie break."""
    scores = {f: correlation(column(rows, f), column(rows, "outcome")) for f in FEATURES}
    return max(FEATURES, key=lambda f: abs(scores[f])), scores


def evaluate(train, test, feature):
    slope, intercept = linear_regression(column(train, feature), column(train, "outcome"))
    preds = [intercept + slope * x for x in column(test, feature)]
    mse = mean((pred - y) ** 2 for pred, y in zip(preds, column(test, "outcome")))
    return slope, intercept, preds, mse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("feature_selection_case.csv"))
    args = parser.parse_args()
    try:
        tape = read_tape(args.input)
        train = [row for row in tape if row[0] <= TRAIN_THROUGH]
        test = [row for row in tape if row[0] > TRAIN_THROUGH]
        if len(train) < 3 or not test:
            raise ValueError("need at least three training rows and a nonempty holdout")
        lawful, training_scores = select(train)
        clean_fit = evaluate(train, test, lawful)
        hindsight, full_scores = select(tape)
        biased_fit = evaluate(train, test, hindsight)
        zero = mean(y ** 2 for y in column(test, "outcome"))
    except (OSError, ValueError, OverflowError, csv.Error) as exc:
        parser.exit(2, f"Selection illustration withheld: {exc}\n")

    print("Original synthetic teaching data")
    print(f"Training through {TRAIN_THROUGH}: {len(train)} rows; holdout: {len(test)} rows")
    for name, scores in [("Training correlations", training_scores),
                         ("Full-tape correlations (leaked)", full_scores)]:
        print(f"{name}: " + ", ".join(f"{f}={score:+.2f}" for f, score in scores.items()))
    for name, feature, fit in [("Train-only", lawful, clean_fit),
                               ("Hindsight (invalid)", hindsight, biased_fit)]:
        slope, intercept, preds, mse = fit
        print(f"{name}: {feature}; training slope {slope:+.2f}, intercept {intercept:+.2f}; later MSE {mse:.2f}")
        print(f"{name} predictions: " + ", ".join(f"{x:+.2f}" for x in preds))
    print(f"Zero-forecast later MSE: {zero:.2f}")


if __name__ == "__main__":
    main()
