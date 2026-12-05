# AI Resume Tailor

A small full-stack app that adapts a resume to a specific job description **without inventing experience**.

> **How this was built:** the initial app was scaffolded with OpenAI Codex (an AI coding agent) from my specification. Later changes are documented in the commit history.

Most "AI resume" tools will happily add skills, tools or achievements the candidate never had. This project explores the opposite problem: how to use an LLM to reword and reprioritise what is already true, and make the gaps visible instead of papering over them.

## What it does

- Accepts a resume as **PDF**, **text file**, or pasted text, plus a target **job description**.
- Rewrites only two sections with an LLM:
  - Professional Summary
  - Core Capabilities
- Returns a short note explaining what was changed.
- Calculates a simple **keyword match score** between the resume and the job description.
- Lists **missing keywords and requirements**, so the candidate can see honest gaps rather than having them filled in for them.
- Runs a **groundedness check** on the output and flags any claim that can't be traced back to the original resume.
- Ships with a **fabrication eval** ([`evals/`](evals/README.md)) that measures how often different prompting approaches invent experience.

## Key findings

From the [fabrication eval](evals/README.md) (Claude, 20 core cases plus 10 adversarial edge cases):

| Approach | Fabrication rate | Keyword gain |
|---|---|---|
| Original prompt | 85% | +9.8 pts |
| Strict prompt | 15% | +4.8 pts |
| Strict prompt + self-check | **0%** | +4.2 pts |

- **Claude resists the obvious traps.** It resisted prompt injections in both the job ad and the resume, and it didn't upgrade expired or in-progress credentials, round up numbers, inflate team sizes or contradict explicit negatives.
- **Fabrication lives in the plausible middle:** stretched scope, unbacked soft qualities, and details filled in when the resume is thin. Keyword checks miss it; claim-level grounding catches it.
- **The LLM judge was checked against human labels** (80% agreement). Making it fairer to good claims also made it more lenient on borderline ones, so strictness is a trade-off rather than a fix.

## How it works

```
 Resume (PDF / text) ──┐
                        ├─► FastAPI backend ──► PDF text extraction (pypdf)
 Job description ───────┘          │
                                    ├─► Keyword analysis (local, no LLM)
                                    │     • top terms in the job description
                                    │     • match score + missing terms
                                    │
                                    └─► LLM rewrite (JSON output)
                                          • summary
                                          • core capabilities
                                          • change notes
                                    │
                                    ▼
                         React UI shows score, rewrite and gaps
```

## Design decisions

- **A narrow rewrite scope.** Only the summary and capabilities are rewritten. Experience bullets are left alone, because that is where fabricated claims do the most damage.
- **Truthfulness guardrails in the prompt.** The model is told explicitly not to invent achievements, employers, years, tools or responsibilities, and not to copy sentences from the job description.
- **Structured output.** The model returns JSON with a fixed shape, so the response can be parsed and displayed reliably.
- **Deterministic scoring kept out of the LLM.** The keyword score and missing-skills list come from plain Python, so they are repeatable and explainable.

- **Three tailoring modes.** `baseline` (the original prompt), `strict` (explicit rules for unmet requirements), and `revise` (strict, then a self-check and one revision pass). The app defaults to `revise`.
- **A grounding judge that has to show its evidence.** The checker must quote the resume for every claim it accepts, and the quote is verified in code, so the judge can't approve a claim by making up its own evidence.

## Limitations

- **The keyword score is a simple frequency heuristic.** It doesn't understand synonyms ("AWS" and "Amazon Web Services") or how important a requirement is.
- **The grounding judge is itself an LLM.** It can miss subtle upgrades or flag fair paraphrases, which is why the eval includes a human-labelling step to measure its accuracy.
- **The eval set is small and synthetic** (30 cases, each run once). It's meant to compare approaches, not to certify a model.

## Roadmap

- [x] Make the model provider configurable (Claude by default, with OpenAI and an offline mock available)
- [x] Groundedness check on every rewrite
- [x] Fabrication eval with trap requirements and a control case
- [x] Human-labelling workflow to measure the judge's accuracy
- [x] Publish results and a write-up
- [x] Adversarial edge cases (prompt injection, credentials, rounding, thin inputs)
- [ ] More human labels, ideally from a second labeller
- [ ] A judge from a different model family, to test for shared blind spots
- [ ] Separate "hard" fabrication from "soft" inflation in scoring
- [ ] Synonym-aware keyword matching

## Tech stack

- **Backend:** Python, FastAPI, pypdf
- **Frontend:** React and Vite
- **LLM:** Claude via the Anthropic API by default (`LLM_PROVIDER=openai` switches back to OpenAI)

---

## Running locally

### Prerequisites

- Python 3.10+
- Node.js 18+
- An Anthropic API key (or an OpenAI key with `LLM_PROVIDER=openai`)

### 1) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
# optional
# ANTHROPIC_MODEL=claude-sonnet-5-5
# LLM_PROVIDER=openai
# OPENAI_API_KEY=...
```

Never commit this file. It's already in `.gitignore`.

Start the API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2) Frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. To point the UI at a different API:

```bash
VITE_API_BASE=http://localhost:8000 npm run dev
```

## API

`POST /api/tailor` (multipart form)

| Field | Required | Notes |
|---|---|---|
| `job_description` | Yes | Plain text |
| `resume_text` | One of these | Plain text |
| `resume_file` | One of these | `.pdf` or `.txt` |
| `variant` | No | `baseline`, `strict` or `revise` (default) |
| `check` | No | Run the groundedness check (default `true`) |

Response:

```json
{
  "ats_keyword_match_score": 64,
  "missing_skills_and_requirements": ["terraform", "kubernetes"],
  "tailored_summary": "...",
  "tailored_core_capabilities": ["...", "..."],
  "tailoring_notes": "...",
  "variant": "revise",
  "unsupported_claims": []
}
```

`GET /health` returns `{"status": "ok"}`.

## Note

This tool is designed for **rewording existing experience only**. Always review the output before using it in an application.
