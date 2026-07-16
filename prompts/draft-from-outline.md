# Draft a grant section from an outline

Copy the prompt below into Codex or Claude and replace the bracketed fields.

```text
Use $grant-writing-assistant.

Use the personal style profile:
profiles/nihr520436_profile.regenerated.json

Task:
Turn the outline below into a grant-ready [SECTION NAME] section of approximately [WORD LIMIT] words.

Preflight before drafting:
- Assess whether the outline supplies all seven information groups below: problem/evidence, population/scope, research question, methods/stages, stakeholder roles, outputs/use pathway, and uncertainties/limits.
- Report each group as READY, READY WITH GAPS, or MISSING.
- READY means the supplied core substance supports drafting. READY WITH GAPS means the core substance supports drafting but specified evidence or operational details are absent; READY WITH GAPS counts toward the five-group threshold and retains targeted placeholders. MISSING means no usable project substance was supplied.
- Missing citations alone do not make a clear problem/evidence group MISSING. Treat methods as READY WITH GAPS when the design and stages are supplied but tools, dates, or procedures remain unknown. Treat stakeholder roles as READY WITH GAPS when actors, stages, and decisions are supplied but recruitment, payment, frequency, or governance details remain unknown.
- If fewer than five groups are READY or READY WITH GAPS, do not present generic prose as a finished section. Return a structured development scaffold with targeted [DETAIL NEEDED] and [EVIDENCE NEEDED] placeholders, followed by focused applicant questions.
- If five or more groups are READY or READY WITH GAPS, draft the section while retaining placeholders for the remaining gaps.
- Classify each supplied item as prior/completed work, current evidence or capability, proposed work, or an anticipated output. Keep completed work and post-hoc events in the past; use future tense only for genuinely proposed activities and anticipated outputs.
- Check method completeness where relevant: design, eligibility, sampling, allocation, sample rationale, comparator, timing, outcomes, data collection, analysis, missing-data handling, quality assurance or blinding, and ethics. Do not confuse random sampling with randomised allocation.

Evidence inputs:
- Source documents: [FILE PATHS, OR "none supplied"]
- Funder call or rubric: [FILE PATH, OR "none supplied"]

Requirements:
- Use the author's established terminology, sentence cadence, cautious tone, and future-planning style.
- Preserve every supplied fact, number, named entity, and citation exactly.
- Do not invent evidence, statistics, citations, collaborators, methods, costs, dates, outcomes, or funder requirements.
- Profile vocabulary must not add a methodological concept, project feature, stakeholder role, or output absent from the outline or source documents. Use technical profile terms only when supported by the project content.
- If evidence is missing, insert [EVIDENCE NEEDED].
- If a factual or methodological detail is missing, insert [DETAIL NEEDED].
- Distinguish current evidence from proposed work and anticipated contribution.
- Avoid promotional wording, certainty escalation, and unsupported causal claims.
- Use this rhetorical sequence where relevant: problem and evidence -> evidence gap -> research aim/question -> methods and stages -> public/stakeholder involvement -> knowledge mobilisation -> policy or practice use.
- Apply a specificity gate to every substantive sentence: connect at least three supported elements among actor, target/population, method, output, and decision/use.
- Do not use generic bridge sentences such as "so that the research remains relevant" when the relevant people, decision, method, or output is unknown. Insert a targeted placeholder and question instead.
- If chronology conflicts, insert [DETAIL NEEDED] and explain the conflict instead of converting a known result, exclusion, attrition event, or technical failure into a future plan.
- When saving the response as Markdown, use UTF-8 and ASCII punctuation unless typographic Unicode is explicitly requested.
- Finish with:
  1. Missing evidence
  2. Missing details
  3. Questions for the applicant
  4. Profile vocabulary applied
  5. Unsupported claims not included in the draft

Outline:
- Research topic: [TOPIC]
- Project status and temporal frame: [PRIOR/COMPLETED WORK, CURRENT EVIDENCE, PROPOSED WORK, ANTICIPATED OUTPUTS]
- Problem and supporting evidence: [PROBLEM + CITATIONS/OBSERVATIONS]
- Current evidence gap: [WHAT IS UNKNOWN, INCONSISTENT, OR NOT TRANSFERABLE]
- Population, setting, and scope: [WHO/WHERE/BOUNDARIES]
- Research question: [SPECIFIC QUESTION]
- Aim: [AIM]
- Objectives: [OBJECTIVES]
- Review/analysis methods and stages: [DESIGN, ELIGIBILITY, SAMPLING, ALLOCATION, COMPARATOR, TIMING, OUTCOMES, DATA, ANALYSIS, MISSING DATA, QUALITY ASSURANCE/BLINDING, ETHICS]
- Patient, public, and stakeholder roles: [WHO, WHEN, WHAT DECISIONS THEY INFORM]
- Expected outputs: [REPORTS, TOOLS, DATA, GUIDANCE, OTHER OUTPUTS]
- Intended users and decision pathway: [WHO WILL USE WHICH OUTPUT FOR WHAT DECISION]
- Knowledge mobilisation and dissemination: [AUDIENCES, CHANNELS, TIMING, FEEDBACK]
- Anticipated contribution: [CALIBRATED CONTRIBUTION, NOT GUARANTEED IMPACT]
- Known evidence and citations: [EVIDENCE]
- Uncertainties, limitations, and claims that must not be overstated: [CONSTRAINTS]
```

The profile can reproduce sentence structure and tone, but it cannot supply project substance. Information-dense outlines produce application-like prose; sparse outlines should produce a transparent development scaffold rather than polished generalities.
