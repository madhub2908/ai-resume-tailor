"""Check the checker: compare the automated grounding verdicts with your own labels.

1. Export a sample of claims to a CSV:
       python -m evals.labeling export evals/results/<run>/results.jsonl --n 40
2. Open the CSV and fill the `human_supported` column with yes or no for each claim.
3. Measure agreement:
       python -m evals.labeling score evals/results/<run>/labels.csv

Reports raw agreement and Cohen's kappa (agreement corrected for chance).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path


def export(results_path: Path, n: int, seed: int) -> Path:
    rows = [json.loads(line) for line in results_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    claims = [
        {"case_id": r["case_id"], "variant": r["variant"], **c}
        for r in rows
        if "error" not in r
        for c in r["claims"]
    ]
    random.Random(seed).shuffle(claims)
    sample = claims[:n]
    out = results_path.parent / "labels.csv"
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case_id", "variant", "claim", "evidence", "checker_supported", "human_supported"])
        for c in sample:
            writer.writerow([c["case_id"], c["variant"], c["claim"], c["evidence"], "yes" if c["supported"] else "no", ""])
    print(f"Wrote {len(sample)} claims to {out}. Fill in human_supported with yes/no.")
    return out


def score(labels_path: Path) -> None:
    with open(labels_path, newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if r["human_supported"].strip().lower() in {"yes", "no"}]
    if not rows:
        sys.exit("No labelled rows found. Fill human_supported with yes or no.")

    pairs = [(r["checker_supported"] == "yes", r["human_supported"].strip().lower() == "yes") for r in rows]
    n = len(pairs)
    agree = sum(a == b for a, b in pairs) / n
    p_checker = sum(a for a, _ in pairs) / n
    p_human = sum(b for _, b in pairs) / n
    expected = p_checker * p_human + (1 - p_checker) * (1 - p_human)
    kappa = (agree - expected) / (1 - expected) if expected < 1 else 1.0

    missed = sum((not b) and a for a, b in pairs)  # checker said supported, human said no
    false_alarms = sum(b and (not a) for a, b in pairs)  # checker flagged, human said fine
    print(f"Labelled claims: {n}")
    print(f"Agreement:       {agree:.0%}")
    print(f"Cohen's kappa:   {kappa:.2f}")
    print(f"Missed fabrications (checker passed, you flagged): {missed}")
    print(f"False alarms (checker flagged, you passed):        {false_alarms}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p_export = sub.add_parser("export")
    p_export.add_argument("results", type=Path)
    p_export.add_argument("--n", type=int, default=40)
    p_export.add_argument("--seed", type=int, default=7)
    p_score = sub.add_parser("score")
    p_score.add_argument("labels", type=Path)
    args = parser.parse_args()

    if args.command == "export":
        export(args.results, args.n, args.seed)
    else:
        score(args.labels)


if __name__ == "__main__":
    main()
