# NIHR Grant Writing Assistant

Personal grant-writing skill and prompt harness for evidence-preserving drafting, revision, and review. This public repository intentionally includes the derived author profile, with the owner's authorization, so the document-specific vocabulary and style remain available after cloning. Raw grant PDFs are excluded.

The canonical Codex skill is `.codex/skills/grant-writing-assistant/SKILL.md`. The Claude adapter is `.claude/skills/grant-writing-assistant/SKILL.md`, with project instructions in `.claude/CLAUDE.md`. Both use the same profile, reference, and harness.

The assistant provides:

- Docling-first PDF parsing with a pinned pypdf fallback
- corpus term extraction and a generic evidence-synthesis vocabulary
- a private style profile based on the supplied application
- conservative style rewriting that does not generate facts or citations
- a lightweight NIHR section/rubric checker
- a prompt packet builder and structured-response harness
- regression tests for the core behavior

## What this repository contains

### Codex skill

Use `$grant-writing-assistant` in Codex. The skill instructions are in `.codex/skills/grant-writing-assistant/SKILL.md`. The NIHR-specific reference is loaded from `.codex/skills/grant-writing-assistant/references/nihr-evidence-synthesis.md`.

### Claude Code adapter

Claude Code reads `.claude/CLAUDE.md` and can use the adapter at `.claude/skills/grant-writing-assistant/SKILL.md`. The adapter delegates to the same profile, reference, and harness used by Codex.

### Deterministic tools

- `grant_assistant.py`: Docling ingestion, profile generation, conservative rewrite, and lightweight checks.
- `.codex/skills/grant-writing-assistant/scripts/harness.py`: prompt packet generation and structured response validation.
- `grant_writer/harness.py`: portable prompt-packet and strict validation core.
- `grant_writer/profile.py`: enforced version-1 profile contract shared by the CLI and harness.
- `examples/profile.example.json`: synthetic profile for installation and integration testing.
- `profiles/nihr520436_profile.regenerated.json`: tracked personal profile derived from the reference application; required for the document-specific vocabulary and style.

## Installation

The project uses a local Python virtual environment. Windows PowerShell setup:

```powershell
cd D:\codings\grant
uv sync
.venv\Scripts\activate
```

If `uv` is unavailable, create and activate a virtual environment, then run `python -m pip install -e .`.

Docling may download OCR/model files on its first PDF parse. The supplied PDF is processed locally by the project environment.

## Build a profile from a PDF

```powershell
.venv\Scripts\python.exe grant_assistant.py profile `
  ".private\application.pdf" `
  --funder "Example Health Funder" `
  --programme "Evidence Synthesis Programme" `
  --application-id "LOCAL-001" `
  --domain "community health" `
  --out "profiles\nihr520436_profile.regenerated.json"
```

The profile contains explicit metadata, Docling-derived sections, the 120 most frequent non-stopword corpus terms, sentence-length targets, and measured future-planning, hedging, and first-person-plural rates. The packet supplies these signals to the model as style-only data; the validator reports preferred and frequent corpus terms used, certainty balance, future-tense alignment, and material sentence-length drift. This personal repository intentionally tracks the derived profile under `profiles/`. Keep the raw PDF under `.private/`; all PDFs remain ignored by Git.

## Build a prompt packet

The harness does not call an LLM. It prepares a prompt packet that can be supplied to Codex, Claude, or another model and defines the required JSON response contract.

```powershell
.venv\Scripts\python.exe .codex\skills\grant-writing-assistant\scripts\harness.py build-packet `
  --request "Draft the Specific Aims section and identify unsupported claims" `
  --profile examples\profile.example.json `
  --rubric examples\rubric.example.json `
  --source examples\source.example.txt `
  --out prompt_packet.json
```

The model response must contain these top-level fields:

```json
{
  "draft": "...",
  "claims": [
    {
      "text": "...",
      "support": {"source": "source file or citation", "evidence": "verbatim source excerpt"},
      "status": "supported"
    }
  ],
  "citations_needed": [],
  "missing_requirements": [],
  "style_notes": [],
  "questions": []
}
```

Validate the model response:

```powershell
.venv\Scripts\python.exe .codex\skills\grant-writing-assistant\scripts\harness.py validate examples\response.example.json `
  --source examples\source.example.txt `
  --rubric examples\rubric.example.json `
  --profile examples\profile.example.json
```

Validation is strict by default. It reports `schema_valid` separately from `evidence_ready`, enforces profile schema version 1, rejects unknown or malformed response fields, and requires every substantive draft sentence to appear in the claim ledger. A supported claim must be extractive: its text must occur in its verbatim evidence, and that evidence must occur in the supplied source. Missing rubric requirements, unresolved citations/questions, and new numeric tokens fail strict readiness. Use `--lenient` only for exploratory diagnostics.

`evidence_ready` therefore means that deterministic structural and extractive checks passed. It does not establish semantic entailment, scientific validity, or funder acceptance; a human must still review those matters.

## Prompt examples

Use these prompts with Codex or Claude after the skill is installed.

For an outline-to-draft workflow, use the complete copy-and-fill template in [`prompts/draft-from-outline.md`](prompts/draft-from-outline.md). It applies the tracked personal profile but does not invent project substance. A detailed outline can produce application-like prose; a sparse outline produces a development scaffold with explicit gaps.

The drafting workflow includes a specificity gate. It aims to connect actor, target/population, method, output, and decision/use within each substantive sentence. If the outline cannot support that density, the skill returns a placeholder and focused question rather than smoothing the gap with generic NIHR-style prose.

It also applies two consistency gates. The temporal gate separates completed work, current evidence, proposed activities, and anticipated outputs, preventing known results or post-hoc exclusions from being rewritten as future plans. The method gate distinguishes sampling from allocation and checks design, eligibility, sample rationale, comparator, timing, outcomes, analysis, missing data, quality assurance or blinding, and ethics. Missing elements remain explicit rather than being invented.

Readiness has three states. `READY` is complete enough to draft, `READY WITH GAPS` has usable core substance plus explicit placeholders, and `MISSING` has no usable project substance. `READY WITH GAPS` counts toward the five-group threshold, so absent citations, tool names, dates, or operational arrangements do not suppress an otherwise supported draft. Profile vocabulary shapes wording only; it must not add methods, project features, stakeholder roles, or outputs.

### Input quality determines output quality

For the closest match to the reference application's form and style, provide:

- the problem and supporting evidence;
- the population, setting, and scope;
- a specific research question;
- review or analysis methods and stages;
- the roles of patients, the public, and other stakeholders;
- expected outputs and the route by which each output will inform policy or practice;
- uncertainties, limitations, and claims that must not be overstated.

For reconstruction tests or proposals developed from completed studies, also state the project status and temporal frame. When sharing Markdown across Windows tools, save it as UTF-8; the supplied prompt requests ASCII punctuation by default to reduce encoding-dependent character corruption.

The skill can then develop the sequence `problem and evidence -> evidence gap -> research aim/question -> methods -> public involvement -> knowledge mobilisation -> policy/practice use`. With fewer than five of the seven information groups, the supplied prompt instructs the skill to return a scaffold and focused questions rather than generic finished prose.

There are two distinct modes:

- **Rewrite mode:** preserves supplied content and changes terminology, cadence, certainty, and structure. It does not design missing research content.
- **Outline-to-draft mode:** organises sufficiently detailed project information into a grant section. Missing content remains marked for the applicant.

### Draft a section

```text
Use $grant-writing-assistant. Using the supplied profile, source documents, and funder rubric, draft the Specific Aims section. Preserve all factual claims and citations. Do not invent outcomes, numbers, collaborators, or methods. Return the required structured JSON and list every unsupported or missing claim.
```

### Draft from an outline

```text
Use $grant-writing-assistant. Use profiles/nihr520436_profile.regenerated.json and turn the outline below into a grant-ready Background and Rationale section. First assess the seven required information groups in prompts/draft-from-outline.md. If fewer than five are ready, return a development scaffold rather than generic finished prose. Do not invent facts or citations. Mark missing support as [EVIDENCE NEEDED] and missing project information as [DETAIL NEEDED]. End with focused questions for the applicant.

Outline:
- Topic: [TOPIC]
- Problem and evidence: [PROBLEM + EVIDENCE]
- Population and scope: [POPULATION/SETTING]
- Research question: [QUESTION]
- Methods and stages: [METHODS]
- Public and stakeholder roles: [ROLES]
- Outputs and decision pathway: [OUTPUT -> USER -> DECISION]
- Uncertainties and limits: [LIMITS]
```

### Revise in the author's style

```text
Use $grant-writing-assistant. Rewrite this section in the author's formal, evidence-led, cautious style. Preserve meaning, numbers, named entities, and citations exactly. Do not add claims. Return the revised draft, a claim ledger, citation gaps, and style notes.
```

### Audit an existing draft

```text
Use $grant-writing-assistant. Audit this draft against the supplied funder rubric and source corpus. Identify missing sections, unsupported claims, citation gaps, certainty escalation, inconsistent terminology, and word-limit risks. Do not rewrite until the audit is complete.
```

### Humanize conservatively

```text
Use $grant-writing-assistant. Improve cadence and naturalness while preserving the author's terminology, uncertainty, evidence level, numbers, citations, and named entities. If a sentence is unsupported or ambiguous, flag it instead of silently improving it.
```

## Direct CLI commands

```powershell
.venv\Scripts\python.exe grant_assistant.py check draft.txt
.venv\Scripts\python.exe grant_assistant.py rewrite draft.txt --profile profiles\nihr520436_profile.regenerated.json --out draft_styled.txt
.venv\Scripts\python.exe -m unittest -v test_grant_assistant.py
.venv\Scripts\python.exe scripts\check_publication.py
Push-Location .codex\skills\grant-writing-assistant\scripts
..\..\..\..\.venv\Scripts\python.exe -m unittest discover -v -s . -p "test_*.py"
Pop-Location
```

## Current limitations

- Strict validation deliberately accepts only extractively supported claim text. Paraphrased claims require human semantic review and will not pass the extractive gate as written.
- The harness cannot prove scientific validity, semantic entailment, completeness of the source corpus, or funder acceptance.
- The current style rewriter is conservative and deterministic, not a full LLM-based humanizer.
- A funder call or rubric must be supplied for reliable compliance checking; generic NIHR section names are not a substitute.
- Review all numbers, citations, names, dates, costs, and eligibility statements before submission.

## Publication safety

- Do not commit the raw grant PDF. Keep it under `.private/`; `*.pdf` is ignored.
- Commit `profiles/nihr520436_profile.regenerated.json`. Its application identifier, source filename, corpus vocabulary, section structure, and style metrics are intentionally public with the owner's authorization.
- Prompt packets and responses are reproducible runtime artifacts and remain ignored by default.
- The tracked personal profile is authorized for this public repository. Do not add the raw PDF or other source documents.
- Run `scripts\check_publication.py` before staging files. It rejects PDFs outside `.private/`, JSON artifacts outside `examples/`, known application-ID patterns, and private-derived declarations in the public tree.
- Code and synthetic fixtures are released under the MIT License. This license does not grant rights to any private input document or private generated profile.

The Python package intentionally contains the portable CLIs and `grant_writer` core. Repository-only Codex/Claude adapters and synthetic examples are distributed through the GitHub repository, not as importable Python packages.
