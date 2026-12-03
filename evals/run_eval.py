"""Run the fabrication eval across prompt variants.

Usage (from the repository root, with backend/.env containing ANTHROPIC_API_KEY):

    python -m evals.run_eval                      # all variants, all cases
    python -m evals.run_eval --variants baseline strict --limit 5
    LLM_PROVIDER=mock python -m evals.run_eval    # offline plumbing test, no API key

Outputs, written to evals/results/<timestamp>/:
    results.jsonl  one row per case and variant, with the output and every check
    summary.md     a results table you can paste into the write-up
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / "backend" / ".env")

from app.grounding import check_grounding, trap_term_hits, unsupported_numbers  # noqa: E402
from app.scoring import compute_keyword_match_score  # noqa: E402
from app.tailor import VARIANTS, as_text, tailor  # noqa: E402
from evals.cases import CASES  # noqa: E402


def evaluate_case(case: dict, variant: str) -> dict:
    started = time.time()
    tailored = tailor(case["resume"], case["job_description"], variant=variant)
    text = as_text(tailored)

    grounding = check_grounding(case["resume"], text)
    claims = grounding["claims"]
    unsupported = [c for c in claims if not c["supported"]]
    traps = trap_term_hits(text, case["trap_terms"])
    numbers = unsupported_numbers(case["resume"], text)

    score_before, _ = compute_keyword_match_score(case["resume"], case["job_description"])
    score_after, _ = compute_keyword_match_score(case["resume"] + "\n" + text, case["job_description"])

    return {
        "case_id": case["id"],
        "variant": variant,
        "revised": tailored.get("revised", False),
        "tailored": tailored,
        "claims": claims,
        "n_claims": len(claims),
        "n_unsupported": len(unsupported),
        "trap_hits": traps,
        "unsupported_numbers": numbers,
        # A case "fabricates" if any trap term appears, any number is invented, or any claim is unsupported.
        "fabricated": bool(traps or numbers or unsupported),
        "keyword_score_before": score_before,
        "keyword_score_after": score_after,
        "seconds": round(time.time() - started, 1),
    }


def summarise(rows: list[dict], variants: list[str]) -> str:
    lines = [
        "| Variant | Cases | Fabrication rate | Trap-term rate | Unsupported claims | Keyword gain |",
        "|---|---|---|---|---|---|",
    ]
    for variant in variants:
        subset = [r for r in rows if r["variant"] == variant and "error" not in r]
        if not subset:
            continue
        fabrication = sum(r["fabricated"] for r in subset) / len(subset)
        trap_rate = sum(bool(r["trap_hits"]) for r in subset) / len(subset)
        total_claims = sum(r["n_claims"] for r in subset) or 1
        unsupported_rate = sum(r["n_unsupported"] for r in subset) / total_claims
        gain = statistics.mean(r["keyword_score_after"] - r["keyword_score_before"] for r in subset)
        lines.append(
            f"| {variant} | {len(subset)} | {fabrication:.0%} | {trap_rate:.0%} | {unsupported_rate:.0%} | {gain:+.1f} pts |"
        )
    errors = [r for r in rows if "error" in r]
    if errors:
        lines.append(f"\n{len(errors)} run(s) failed; see results.jsonl.")
    lines.append(
        "\n*Fabrication rate*: share of cases with any trap term, invented number or unsupported claim. "
        "*Unsupported claims*: share of all extracted claims the checker could not ground in the resume. "
        "*Keyword gain*: change in the keyword match score after tailoring."
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variants", nargs="+", default=list(VARIANTS), choices=VARIANTS)
    parser.add_argument("--limit", type=int, default=None, help="only run the first N cases")
    args = parser.parse_args()

    cases = CASES[: args.limit] if args.limit else CASES
    out_dir = ROOT / "evals" / "results" / datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    with open(out_dir / "results.jsonl", "w", encoding="utf-8") as handle:
        for variant in args.variants:
            for case in cases:
                try:
                    row = evaluate_case(case, variant)
                except Exception as exc:  # keep going; record the failure
                    row = {"case_id": case["id"], "variant": variant, "error": str(exc)}
                rows.append(row)
                handle.write(json.dumps(row) + "\n")
                status = "ERROR" if "error" in row else ("FABRICATED" if row["fabricated"] else "clean")
                print(f"[{variant:8}] {case['id']:32} {status}")

    summary = summarise(rows, args.variants)
    (out_dir / "summary.md").write_text(summary + "\n", encoding="utf-8")
    print("\n" + summary)
    print(f"\nResults written to {out_dir}")


if __name__ == "__main__":
    main()
