"""Compare checker versions on the same human-labelled claims.

Takes a labels.csv (claims with your yes/no labels and the original checker's verdict), re-judges every
claim with the current checker (v2), and reports how well each version agrees with you.

    python -m evals.rejudge evals/published/<run>/labels.csv

Writes rejudge.md next to the labels file.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / "backend" / ".env")

from app.grounding import verify_claims  # noqa: E402
from evals.cases import CASES  # noqa: E402


def agreement(pairs: list[tuple[bool, bool]]) -> dict:
    n = len(pairs)
    agree = sum(a == b for a, b in pairs) / n
    p_a = sum(a for a, _ in pairs) / n
    p_b = sum(b for _, b in pairs) / n
    expected = p_a * p_b + (1 - p_a) * (1 - p_b)
    kappa = (agree - expected) / (1 - expected) if expected < 1 else 1.0
    return {
        "agreement": agree,
        "kappa": kappa,
        "missed": sum(a and not b for a, b in pairs),  # checker passed, human said no
        "false_alarms": sum(b and not a for a, b in pairs),  # checker flagged, human said yes
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("labels", type=Path)
    args = parser.parse_args()

    with open(args.labels, newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if r["human_supported"].strip().lower() in {"yes", "no"}]
    resumes = {case["id"]: case["resume"] for case in CASES}

    by_case: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_case[row["case_id"]].append(row)

    new_verdicts: dict[int, bool] = {}
    for case_id, case_rows in by_case.items():
        results = verify_claims(resumes[case_id], [r["claim"] for r in case_rows])
        for row, result in zip(case_rows, results):
            new_verdicts[id(row)] = result["supported"]

    human = [r["human_supported"].strip().lower() == "yes" for r in rows]
    v1 = [r["checker_supported"] == "yes" for r in rows]
    v2 = [new_verdicts[id(r)] for r in rows]

    s1 = agreement(list(zip(v1, human)))
    s2 = agreement(list(zip(v2, human)))

    lines = [
        f"Checker versions compared on {len(rows)} human-labelled claims.",
        "",
        "| Checker | Agreement with human | Cohen's kappa | Missed fabrications | False alarms |",
        "|---|---|---|---|---|",
        f"| v1 (strict) | {s1['agreement']:.0%} | {s1['kappa']:.2f} | {s1['missed']} | {s1['false_alarms']} |",
        f"| v2 (calibrated) | {s2['agreement']:.0%} | {s2['kappa']:.2f} | {s2['missed']} | {s2['false_alarms']} |",
        "",
        "Claims where v2 and the human label disagree:",
    ]
    for row, verdict, label in zip(rows, v2, human):
        if verdict != label:
            lines.append(f"- [{row['case_id']}] {row['claim']} (v2: {'yes' if verdict else 'no'}, human: {'yes' if label else 'no'})")
    if all(v == h for v, h in zip(v2, human)):
        lines.append("- none")

    report = "\n".join(lines)
    (args.labels.parent / "rejudge.md").write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
