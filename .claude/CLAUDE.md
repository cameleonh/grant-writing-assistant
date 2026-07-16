# Grant Writing Assistant

For grant-writing tasks in this repository, follow `.claude/skills/grant-writing-assistant/SKILL.md`.

Use the supplied NIHR corpus only as a factual source when explicitly supported. Use its profile only for style and terminology. Never invent findings, citations, people, costs, dates, eligibility rules, or funder requirements.

Before presenting a draft, run the shared harness:

```powershell
.venv\Scripts\python.exe .claude\skills\grant-writing-assistant\harness.py build-packet --request "<task>" --profile <profile.json> --rubric <rubric.json> --source <source.txt> --out prompt_packet.json
```

Require the structured response fields `draft`, `claims`, `citations_needed`, `missing_requirements`, `style_notes`, and `questions`. Validate model output in strict mode with `harness.py validate <response.json> --source <source.txt> --rubric <rubric.json> --profile <profile.json>`.
