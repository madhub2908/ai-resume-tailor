"""Thin provider layer so the app and the evals can switch models without code changes.

Provider is chosen with LLM_PROVIDER:
  - "anthropic" (default): Claude via the Anthropic API, reads ANTHROPIC_API_KEY
  - "openai": the original OpenAI implementation, reads OPENAI_API_KEY
  - "mock": deterministic offline responses, used to test the pipeline without an API key
"""
from __future__ import annotations

import json
import os
import re
from typing import Any


class LLMError(RuntimeError):
    """Raised when a model call fails or returns something unusable."""


def _extract_json(text: str) -> dict[str, Any]:
    """Pull the first JSON object out of a model response (tolerates code fences or extra prose)."""
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise LLMError("Model response did not contain a JSON object.")
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError as exc:
        raise LLMError("Model response contained invalid JSON.") from exc


def complete_json(system: str, user: str, *, model: str | None = None, max_tokens: int = 1500) -> dict[str, Any]:
    """Send one system + user message and return the parsed JSON object from the reply."""
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()

    if provider == "anthropic":
        try:
            import anthropic
        except ImportError as exc:
            raise LLMError("The 'anthropic' package is not installed. Run: pip install -r requirements.txt") from exc
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise LLMError("ANTHROPIC_API_KEY is not set. Add it to backend/.env.")
        client = anthropic.Anthropic()
        response = client.messages.create(
            model=model or os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text = "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
        return _extract_json(text)

    if provider == "openai":
        from openai import OpenAI

        if not os.getenv("OPENAI_API_KEY"):
            raise LLMError("OPENAI_API_KEY is not set. Add it to backend/.env.")
        client = OpenAI()
        response = client.chat.completions.create(
            model=model or os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            response_format={"type": "json_object"},
        )
        return _extract_json(response.choices[0].message.content or "")

    if provider == "mock":
        from .mock_llm import respond

        return respond(system, user)

    raise LLMError(f"Unknown LLM_PROVIDER '{provider}'. Use anthropic, openai or mock.")
