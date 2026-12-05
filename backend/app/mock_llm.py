"""Offline stand-in for a real model (LLM_PROVIDER=mock).

Only used to test that the app and eval pipeline run end to end without an API key.
Its outputs are deliberately simple and say nothing about real model quality.
"""
from __future__ import annotations

import re
from typing import Any


def _section(user: str, header: str) -> str:
    match = re.search(rf"{header}:\s*\n(.*?)(?:\n\n[A-Z][A-Za-z ]+:\s*\n|\Z)", user, re.S)
    return match.group(1).strip() if match else ""


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def respond(system: str, user: str) -> dict[str, Any]:
    if "\nCLAIMS:\n" in user:  # verify a fixed list of claims
        resume = user.split("ORIGINAL RESUME:")[1].split("CLAIMS:")[0].strip()
        claims = [re.sub(r"^\d+\.\s*", "", l) for l in user.split("CLAIMS:")[1].strip().splitlines() if l.strip()]
        first = _sentences(resume)[0] if resume else ""
        return {"verdicts": [{"n": i, "supported": i % 2 == 1, "evidence": first} for i, _ in enumerate(claims, 1)]}
    if "TAILORED TEXT:" in user:  # grounding judge
        resume = user.split("ORIGINAL RESUME:")[1].split("TAILORED TEXT:")[0].strip()
        tailored = user.split("TAILORED TEXT:")[1].strip()
        claims = []
        for line in [l for l in tailored.splitlines() if l.strip()]:
            supported = line.strip().rstrip(".") in resume
            claims.append({"claim": line.strip(), "supported": supported, "evidence": line.strip() if supported else ""})
        return {"claims": claims}

    resume = _section(user, "Resume") or _section(user, "Original resume")
    sentences = _sentences(resume)
    summary = " ".join(sentences[:2])
    capabilities = [s.rstrip(".") for s in sentences[2:5]]
    # Mimic the classic failure mode for the baseline prompt only: borrow one JD requirement.
    if "You are an expert resume editor.\n" in user and "careful about truthfulness" not in user:
        jd = _section(user, "Job Description")
        borrowed = _sentences(jd)[-1:] if jd else []
        capabilities += [b.rstrip(".") for b in borrowed]
    return {"tailored_summary": summary, "tailored_core_capabilities": capabilities, "notes": "mock output"}
