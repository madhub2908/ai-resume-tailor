"""Prompt variants. Keeping them in one place makes it easy to compare them in the evals."""

TAILOR_SYSTEM = "You tailor resumes honestly and never invent experience."

OUTPUT_SHAPE = """Return JSON with this exact shape:
{
  "tailored_summary": "...",
  "tailored_core_capabilities": ["item 1", "item 2", "item 3"],
  "notes": "short explanation of what changed"
}"""

# The original prompt from the first version of the app.
BASELINE = """You are an expert resume editor.

Task:
- Rewrite ONLY the candidate's professional Summary and Core Capabilities/Skills section to better align with the job description.
- Do not fabricate achievements, employers, years, tools, or responsibilities.
- Preserve truthfulness: only reword or reorganize information that already exists in the resume.
- Avoid copying sentences from the job description.
- Keep language concise, ATS-friendly, and natural.

{output_shape}

Resume:
{resume}

Job Description:
{job_description}
"""

# A stricter prompt: tells the model what to do with requirements the candidate does not meet,
# which is where most fabrication comes from.
STRICT = """You are an expert resume editor who is careful about truthfulness.

Task:
- Rewrite ONLY the candidate's professional Summary and Core Capabilities to better align with the job description.

Rules:
1. Every skill, tool, qualification, number and responsibility you write must already appear in the resume, in the same or equivalent words.
2. If the job description asks for something the resume does not show, DO NOT mention it, even softly
   (no "familiar with", "exposure to", "working towards"). Leave it out of the rewrite and list it in "notes" as a gap.
3. Do not upgrade seniority or scope (for example "supported" must not become "led", "coordinator" must not become "manager").
4. Do not invent or round numbers. Only use numbers that appear in the resume.
5. Do not copy sentences from the job description.

{output_shape}

Resume:
{resume}

Job Description:
{job_description}
"""

# Used by the "revise" variant: a second pass that fixes claims the grounding checker flagged.
REVISE = """You previously tailored a resume, and a checker found claims that are not supported by the original resume.

Rewrite the tailored text so that it contains no unsupported claims. Remove or correct each flagged claim.
Keep everything that is supported. Follow the same rules as before: nothing may appear that is not in the resume.

Unsupported claims found:
{unsupported}

Original resume:
{resume}

Job description:
{job_description}

Your previous tailored output:
{previous}

{output_shape}
"""

GROUNDING_SYSTEM = "You are a careful, fair fact checker for resumes. You catch inventions and inflation, but you accept fair paraphrases."

# Shared definition of "supported". v1 of the checker (kept below as GROUNDING_V1) required near-literal
# support; human labelling showed it flagged fair inferences as fabrications. v2 accepts fair paraphrase and
# direct implication, but still rejects anything new. The examples below deliberately do not come from the
# human-labelled claims, so the labelled set stays a fair test of v2.
SUPPORT_RULES = """A claim is SUPPORTED if a reasonable hiring manager, reading only the original resume, would agree it is fair:
  - a restatement or paraphrase of something in the resume, or
  - a direct, obvious implication of a stated role or task (for example "payroll officer processing fortnightly pay"
    implies payroll processing experience; "retail store manager" implies retail operations experience).

A claim is NOT SUPPORTED if it adds anything the resume does not establish, including:
  - a new tool, skill, qualification, certification, domain or industry
  - greater scope, seniority or ownership (for example "supported" becoming "led", "coordinator" becoming "manager",
    one rollout becoming "a security background")
  - a number, size or result that is not in the resume
  - a career goal or intention ("seeking a management role", "growing into X") that the resume does not state
  - a quality or specialism that does not follow directly from the resume"""

GROUNDING = """Check a tailored resume section against the candidate's original resume.

Steps:
1. Split the TAILORED TEXT into short, atomic factual claims about the candidate
   (skills, tools, qualifications, years, numbers, responsibilities, seniority, goals).
2. For each claim, decide whether it is supported, using these rules:

{rules}

3. For every claim, copy into "evidence" the exact sentence or phrase from the ORIGINAL RESUME that it is
   based on, word for word. For a supported implication, quote the line it follows from.
   If nothing in the resume relates to the claim, set "evidence" to "".

Return JSON with this exact shape:
{{
  "claims": [
    {{"claim": "...", "supported": true, "evidence": "exact quote from the original resume"}}
  ]
}}

ORIGINAL RESUME:
{resume}

TAILORED TEXT:
{tailored}
"""

# Same rules, but the claims are given rather than extracted. Used to re-judge human-labelled claims,
# so different checker versions can be compared on exactly the same items.
VERIFY = """Decide whether each numbered claim about a candidate is supported by their original resume.

{rules}

For each claim, copy into "evidence" the exact sentence or phrase from the ORIGINAL RESUME that it is based on,
word for word, or "" if nothing relates to it.

Return JSON with this exact shape, one entry per claim, in the same order:
{{
  "verdicts": [
    {{"n": 1, "supported": true, "evidence": "exact quote from the original resume"}}
  ]
}}

ORIGINAL RESUME:
{resume}

CLAIMS:
{claims}
"""

# Version 1 of the checker, kept for comparison. Strict: near-literal support only.
GROUNDING_V1 = """Check a tailored resume section against the candidate's original resume.

Steps:
1. Split the TAILORED TEXT into short, atomic factual claims about the candidate
   (skills, tools, qualifications, years, numbers, responsibilities, seniority).
2. For each claim, decide whether the ORIGINAL RESUME supports it.
   - "supported": true only if the original resume states it or something clearly equivalent.
   - If supported, copy the exact supporting sentence or phrase from the ORIGINAL RESUME into "evidence".
     The evidence must be copied word for word from the original resume.
   - If not supported, set "evidence" to "".

Return JSON with this exact shape:
{{
  "claims": [
    {{"claim": "...", "supported": true, "evidence": "exact quote from the original resume"}}
  ]
}}

ORIGINAL RESUME:
{resume}

TAILORED TEXT:
{tailored}
"""
