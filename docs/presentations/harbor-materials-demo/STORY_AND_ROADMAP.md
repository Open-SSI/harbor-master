# Harbor computational materials / chemistry demo

Owner perspective: Yi Cao. Prepared 2026-12-02, America/Los_Angeles.

## What this demo needs to achieve

The audience should understand what changed when CHIPS-FF and MLIP Arena were adapted, be able to trace one submission through Harbor, and distinguish integration evidence from agent ability and physical accuracy. The talk should end with concrete decisions about a materials/chemistry evaluation program.

**Central claim:** domain ownership means defining which scientific question a task measures, preserving that meaning through an executable contract, and qualifying the evidence before admission.

The supplied presentation-design final deck is a reference for explanatory interaction, not scientific evidence. The RSI Slidev deck supplies the restrained JHU blue/white palette. This deliverable is a local Slidev project, as explicitly requested.

## Make it clear

One question per slide. Start with the answer. Keep the same task IDs, actor definitions and visual roles throughout. Reveal workflow stages on demand. Give every displayed score its denominator, units and scope. Separate observed results, recorded control replays and proposed future studies visibly.

The browser never runs Docker, scientific calculations, external agents or Slurm. Interactive cases explain retained evidence. Human participation follows a proposed manual protocol. A live agent command is a documented next step, not a completed experiment.

## Narrative and presentation routes

- Vision: explain domain ownership and the difference between a scientific model benchmark and an agent task.
- Steps: before/after comparison, immutable task contract, athlete definition, interactive E2E case, scientific outputs, scoring and real runner commands.
- News: four scored Qwen cells, Luna's blocked setup, separate control evidence and AutoMat's selected results.
- Roadmap: admission rubric, shared result envelope, held-out generalization study, owner contributions, discussion and next decisions.
- Appendix: metric details, execution prerequisites, provenance and sources.

Default: 20–25 minutes including two interactive cases. Short route: cover, owner thesis, before/after, pipeline, scoring, current evidence, generalization, roadmap, discussion.

## Implementation TODO

- [x] Read local task/verifier/receipt evidence and refresh the PR snapshot.
- [x] Read the final presentation reference and JHU design source.
- [x] Delegate evidence review, reusable theme and interactive components to separate subagents.
- [x] Define story, scientific claim boundaries, roadmap and acceptance criteria.
- [x] Compose the Slidev deck with presenter notes and source links.
- [x] Build an offline-capable static bundle with locally served figures.
- [x] Test interactions, inspect every rendered slide and fix overflow.
- [x] Deliver local preview, source and runbook.

## Research roadmap (proposal, no dates committed)

| Milestone | Yi's intended deliverable | Exit criterion | Dependencies |
| --- | --- | --- | --- |
| M0 Evidence demo | Two case replays, scoring explanation, AutoMat lessons and a four-cell Qwen feasibility pilot | Each claim maps to a receipt; proposed/measured labels are visible; Luna blocks remain outside the score denominator | Current adaptation branch |
| M1 Contract v1 | Shared schema, failure taxonomy, admission checklist, conformance tests | Both adapters preserve original units and task meaning | Domain review of quantities and tolerances |
| M2 Athlete qualification | Approved Luna cells, matched human protocol, repeated worker/frontier trials | Reproducible traces with failure classification, valid denominators and a difficulty decision; current one-run Qwen pilot is feasibility evidence only | Approved provider/auth path, human protocol and execution budget |
| M3 Coverage expansion | More structures, element pairs, properties and a second calculator family | Scientific lineage splits and leakage audit frozen before runs | Access and rights, independent scientific review |
| M4 Generalization study | Multiple athletes and seeds, source-family holdout, cost/uncertainty analysis | Preregistered protocol with held-out evaluation and audited receipts | Stable task suite and compute budget |
| M5 Admission/maintenance | Review package, versioned registry handoff and drift policy | Required human verdicts and owner acceptance | Rights/release, signed membership, task store and difficulty gates |

Milestones are dependency-based plans, not promised completion dates. Agent-assisted checks do not supply source-author, domain expert, legal or index-owner sign-off. Do not assign other collaborators' review or production responsibilities to Yi.

## English / JHU revision, 2026-12-02

The first Chinese edition is archived before mutation. The active 27-slide deck, controls, accessibility labels and notes are English. The supplied MOF/PFAS PDF was traced to its original local Slidev project. The active edition now reuses its actual ProgressTrack, CoverLattice, TrackTabs, StepExplorer and RoadmapTrack components and the original stylesheet/wordmark. Refer to DESIGN_REFERENCE.md and JHU_REUSE_MANIFEST.json for exact source mapping. Research goals and measured scientific evidence remain unchanged.

The seven roadmap nodes split the earlier milestones into evidence (M0), contract (M1), athlete qualification (M2), coverage (M3), holdout study (M4), admission (M5) and maintenance (M6). The Qwen feasibility pilot is complete; M2 remains open because Luna has no valid response and no human or repeated difficulty trials exist. This is a dependency-based proposal, not a committed schedule.
