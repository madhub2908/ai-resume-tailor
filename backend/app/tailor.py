"""Resume tailoring, with three variants that the evals compare.

  baseline : the original prompt
  strict   : a stricter prompt that says exactly what to do with unmet requirements
  revise   : strict prompt, then a grounding check, then one revision pass if anything was unsupported
"""
from __future__ import annotations

from typing import Any

from . import prompts
from .grounding import check_grounding
from .llm import complete_json

VARIANTS = ("baseline", "strict", "revise")


def _normalise(parsed: dict[str, Any]) -> dict[str, Any]:
    capabilities = parsed.get("tailored_core_capabilities", [])
    if not isinstance(capabilities, list):
        capabilities = [str(capabilities)]
    return {
        "tailored_summary": str(parsed.get("tailored_summary", "")).strip(),
        "tailored_core_capabilities": [str(item).strip() for item in capabilities if str(item).strip()],
        "notes": str(parsed.get("notes", "")).strip(),
    }


def as_text(tailored: dict[str, Any]) -> str:
    """Flatten the tailored sections into one text block for checking."""
    lines = [tailored["tailored_summary"], *tailored["tailored_core_capabilities"]]
    return "\n".join(line for line in lines if line)


def tailor(resume: str, job_description: str, variant: str = "strict") -> dict[str, Any]:
    if variant not in VARIANTS:
        raise ValueError(f"Unknown variant '{variant}'. Use one of {VARIANTS}.")

    template = prompts.BASELINE if variant == "baseline" else prompts.STRICT
    user = template.format(output_shape=prompts.OUTPUT_SHAPE, resume=resume, job_description=job_description)
    result = _normalise(complete_json(prompts.TAILOR_SYSTEM, user))
    result["revised"] = False

    if variant == "revise":
        grounding = check_grounding(resume, as_text(result))
        unsupported = [c["claim"] for c in grounding["claims"] if not c["supported"]]
        if unsupported:
            revise_prompt = prompts.REVISE.format(
                unsupported="\n".join(f"- {claim}" for claim in unsupported),
                resume=resume,
                job_description=job_description,
                previous=as_text(result),
                output_shape=prompts.OUTPUT_SHAPE,
            )
            result = _normalise(complete_json(prompts.TAILOR_SYSTEM, revise_prompt))
            result["revised"] = True

    return result
