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

## Limitations

- **The guardrails are prompt-only.** Nothing yet checks the output for claims that aren't in the original resume. That check is the natural next step (see roadmap).
- **The keyword score is a simple frequency heuristic.** It doesn't understand synonyms ("AWS" and "Amazon Web Services") or how important a requirement is.
- **The model provider is hard-coded** (OpenAI `gpt-4o-mini`).

## Roadmap

- [ ] **Groundedness check.** After rewriting, verify that every claim in the tailored text can be traced back to the original resume, and flag anything that can't.
- [ ] **Evaluation set.** A small set of resume and job description pairs with known "must not appear" facts, to measure how often the model invents content.
- [ ] Make the model provider configurable (for example Claude via the Anthropic API).
- [ ] Synonym-aware keyword matching.

## Tech stack

- **Backend:** Python, FastAPI, pypdf
- **Frontend:** React and Vite
- **LLM:** OpenAI Chat Completions API (JSON mode)

---

## Running locally

### Prerequisites

- Python 3.10+
- Node.js 18+
- An OpenAI API key

### 1) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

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

Response:

```json
{
  "ats_keyword_match_score": 64,
  "missing_skills_and_requirements": ["terraform", "kubernetes"],
  "tailored_summary": "...",
  "tailored_core_capabilities": ["...", "..."],
  "tailoring_notes": "..."
}
```

`GET /health` returns `{"status": "ok"}`.

## Note

This tool is designed for **rewording existing experience only**. Always review the output before using it in an application.
