# Draft a grant section from an outline

Copy the prompt below into Codex or Claude and replace the bracketed fields.

```text
Use $grant-writing-assistant.

Use the personal style profile:
profiles/nihr520436_profile.regenerated.json

Task:
Turn the outline below into a grant-ready [SECTION NAME] section of approximately [WORD LIMIT] words.

Evidence inputs:
- Source documents: [FILE PATHS, OR "none supplied"]
- Funder call or rubric: [FILE PATH, OR "none supplied"]

Requirements:
- Use the author's established terminology, sentence cadence, cautious tone, and future-planning style.
- Preserve every supplied fact, number, named entity, and citation exactly.
- Do not invent evidence, statistics, citations, collaborators, methods, costs, dates, outcomes, or funder requirements.
- If evidence is missing, insert [EVIDENCE NEEDED].
- If a factual or methodological detail is missing, insert [DETAIL NEEDED].
- Distinguish current evidence from proposed work and anticipated contribution.
- Avoid promotional wording, certainty escalation, and unsupported causal claims.
- Organise the section with a clear rationale, proposed activity, feasibility, intended users, and anticipated contribution where relevant.
- Apply a specificity gate to every substantive sentence: connect at least three supported elements among actor, target/population, method, output, and decision/use.
- Do not use generic bridge sentences such as “so that the research remains relevant” when the relevant people, decision, method, or output is unknown. Insert a targeted placeholder and question instead.
- Finish with:
  1. Missing evidence
  2. Missing details
  3. Questions for the applicant
  4. Profile vocabulary applied
  5. Unsupported claims not included in the draft

Outline:
- Research topic: [TOPIC]
- Problem or evidence gap: [PROBLEM]
- Why it matters: [RATIONALE]
- Aim: [AIM]
- Objectives: [OBJECTIVES]
- Proposed methods or activities: [METHODS]
- Population or setting: [POPULATION/SETTING]
- Intended users: [USERS]
- Patient and public involvement: [PPIE]
- Knowledge mobilisation or dissemination: [KNOWLEDGE MOBILISATION]
- Anticipated contribution: [CONTRIBUTION]
- Known evidence and citations: [EVIDENCE]
- Constraints or uncertainties: [CONSTRAINTS]
```

When only a short outline is available, leave unknown items as `[DETAIL NEEDED]`. The skill should produce a development draft, not silently convert assumptions into facts.
