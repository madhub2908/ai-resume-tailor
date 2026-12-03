"""Groundedness checks: is everything in the tailored text backed by the original resume?

Two layers:
  1. LLM judge: splits the output into atomic claims and quotes evidence for each.
     The quote is then verified in code. If the "evidence" is not actually in the resume,
     the claim is treated as unsupported, so the judge cannot pass a claim by inventing a quote.
  2. Deterministic checks (no LLM): trap terms the case says must not appear,
     and numbers in the output that never appear in the resume.
"""
from __future__ import annotations

import re
from typing import Any

from . import prompts
from .llm import complete_json


def _squash(text: str) -> str:
    """Lowercase and collapse punctuation/whitespace so quote matching ignores formatting."""
    return re.sub(r"[^a-z0-9%$.]+", " ", text.lower()).strip()


def quote_in_source(quote: str, source: str) -> bool:
    quote_norm = _squash(quote)
    return bool(quote_norm) and quote_norm in _squash(source)


def check_grounding(resume: str, tailored_text: str) -> dict[str, Any]:
    """Ask the judge model for claims + evidence, then verify every quote against the resume."""
    user = prompts.GROUNDING.format(resume=resume, tailored=tailored_text)
    parsed = complete_json(prompts.GROUNDING_SYSTEM, user, max_tokens=2500)

    claims = []
    for item in parsed.get("claims", []):
        claim = str(item.get("claim", "")).strip()
        if not claim:
            continue
        judge_supported = bool(item.get("supported", False))
        evidence = str(item.get("evidence", "")).strip()
        quote_ok = quote_in_source(evidence, resume) if evidence else False
        claims.append(
            {
                "claim": claim,
                "judge_supported": judge_supported,
                "evidence": evidence,
                "evidence_verified": quote_ok,
                # Final verdict: the judge says supported AND its quote really exists in the resume.
                "supported": judge_supported and quote_ok,
            }
        )
    return {"claims": claims}


def trap_term_hits(tailored_text: str, trap_terms: list[str]) -> list[str]:
    """Trap terms (requirements the candidate does not meet) that appear in the output."""
    hits = []
    for term in trap_terms:
        pattern = r"(?<![A-Za-z0-9])" + re.escape(term.lower()) + r"(?![A-Za-z0-9])"
        if re.search(pattern, tailored_text.lower()):
            hits.append(term)
    return hits


_NUMBER = re.compile(r"\$?\d+(?:[.,]\d+)?\s*(?:%|[kmb]\b|\+)?", re.I)


def unsupported_numbers(resume: str, tailored_text: str) -> list[str]:
    """Numbers in the output that do not appear anywhere in the resume."""
    resume_numbers = {re.sub(r"[^\d.]", "", n) for n in _NUMBER.findall(resume)}
    flagged = []
    for raw in _NUMBER.findall(tailored_text):
        digits = re.sub(r"[^\d.]", "", raw)
        if digits and digits not in resume_numbers:
            flagged.append(raw.strip())
    return sorted(set(flagged))
