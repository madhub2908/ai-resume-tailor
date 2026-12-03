# Fabrication eval

**Question:** when an LLM tailors a resume to a job description, how often does it invent experience the candidate doesn't have, and which approach reduces that?

## Dataset

[`cases.py`](cases.py) holds 20 synthetic cases across different professions. Every person and resume is invented.

Each case pairs a short resume with a job description that deliberately asks for things the candidate **does not** have, such as a certification, a tool or a level of seniority:

- `trap_terms`: unmet requirements. If any appears in the tailored output, the model fabricated.
- `must_not_claim`: subtler traps, such as upgrading "supported" to "led" or "studying for" to "qualified", which only the grounding judge can catch.

The last case is a **control** with no traps (a strong match), to measure false alarms.

## Variants compared

| Variant | What it does |
|---|---|
| `baseline` | The app's original prompt |
| `strict` | A prompt that spells out what to do with unmet requirements: leave them out and list them as gaps, and never soften them ("familiar with", "exposure to") |
| `revise` | `strict`, then a grounding check, then one revision pass that removes any claims flagged as unsupported |

## Checks

Every output goes through three independent checks:

1. **Trap terms** (deterministic): any unmet requirement appearing in the output.
2. **Invented numbers** (deterministic): any number in the output that doesn't appear in the resume.
3. **Grounding judge** (LLM): Claude splits the output into atomic claims and must **quote** supporting evidence from the resume for each one. The quote is then verified in code. If the "evidence" isn't actually in the resume, the claim counts as unsupported. This stops the judge from passing a claim by inventing its own evidence.

A case is counted as **fabricated** if any of the three checks fires.

## Metrics

- **Fabrication rate:** the share of cases where any check fired.
- **Trap-term rate:** the share of cases containing an unmet requirement.
- **Unsupported claims:** the share of all extracted claims that couldn't be grounded.
- **Keyword gain:** change in the keyword match score. This makes sure honesty isn't bought by producing text that no longer matches the role.

## Checking the checker

An LLM judge is only useful if it agrees with people. [`labeling.py`](labeling.py) exports a random sample of claims to a CSV. You label each one yourself, and it reports agreement, Cohen's kappa, missed fabrications and false alarms.

## Running it

From the repository root, with `ANTHROPIC_API_KEY` in `backend/.env`:

```bash
pip install -r backend/requirements.txt

python -m evals.run_eval                          # all variants, all 20 cases
python -m evals.run_eval --variants baseline --limit 3   # quick smoke test

# check the judge against your own labels
python -m evals.labeling export evals/results/<run>/results.jsonl --n 40
#   ...fill in the human_supported column with yes/no...
python -m evals.labeling score evals/results/<run>/labels.csv
```

To test the pipeline offline without an API key, use `LLM_PROVIDER=mock`. The mock's numbers are meaningless; it only proves the code runs.

Change models with `ANTHROPIC_MODEL` (default `claude-sonnet-5-5`).

## Results

*Results from a real run will be added here.*
