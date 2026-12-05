# Impact and restoration v0.2 — pilot handoff

Start record: 2026-12-05. Local offline context and impact-restoration prototypes each passed 7 unit tests. The impact simulation evaluated 24 synthetic combinations across three scenarios, with zero external actions. The prototype source remains in the local artifact; this document is a handoff, not a deployment or a claim that the source is integrated.

## Design
- Preserve compassion-first guardrails, autonomy, consent and non-retaliation.
- Prioritize avoiding harm and restoring unmet needs; give more attention to parties most affected rather than allowing a majority preference to erase their needs. Severity estimates are uncertain and must be corroborated. Do not equate group size with value or assign moral authority by a score alone.
- Scope feedback by context and affected party; do not treat silence as consent. Reassess stale, conflicting or incomplete evidence.
- Generate combinations of reversible features, assess interactions and inaction, then compare observed outcomes with predictions. Use feedback to suggest the next bounded experiment.
- Preserve versioned, reproducible knowledge without personal information. No independent execution permission, self-modification, self-replication or new privileges.

## OctoCorpus interface proposal
Use the existing project architecture to investigate a shared context record and separate bounded review, synthesis and feedback roles. First step: synthetic fixture, offline only, compare the proposed combinations against a baseline and record uncertainty and counterexamples. Keep all existing schedules and branches unchanged until reviewed. Do not merge or deploy this handoff automatically.
