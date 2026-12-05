"""Deterministic keyword scoring (no LLM), moved out of main.py so the evals can reuse it."""
from __future__ import annotations

import re
from collections import Counter

STOPWORDS = {
    "the", "and", "for", "that", "with", "this", "you", "your", "are", "our", "from", "will",
    "have", "has", "their", "they", "who", "all", "any", "not", "but", "job", "role", "work",
    "experience", "years", "skills", "requirements", "using", "ability", "team",
}


def normalize_tokens(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+.#-]{2,}", text.lower())
    return [token for token in tokens if token not in STOPWORDS]


def extract_priority_keywords(job_description: str, top_n: int = 25) -> list[str]:
    token_counts = Counter(normalize_tokens(job_description))
    return [token for token, _ in token_counts.most_common(top_n)]


def compute_keyword_match_score(resume_text: str, job_description: str) -> tuple[int, list[str]]:
    resume_tokens = set(normalize_tokens(resume_text))
    target_keywords = extract_priority_keywords(job_description)

    if not target_keywords:
        return 0, []

    matched = [keyword for keyword in target_keywords if keyword in resume_tokens]
    score = round((len(matched) / len(target_keywords)) * 100)
    missing = [keyword for keyword in target_keywords if keyword not in resume_tokens]
    return score, missing[:12]
