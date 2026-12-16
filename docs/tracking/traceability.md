# Traceability Matrix

Follows each requirement to its result: `GAP → RQ → H → REC → TGT → DEC → commits → BUG/FIX → TR → EXP → result → DEC(close)`. Every cell is a link; empty stages are "—".

## Project-level (scope)
| Item | Decision | Affected documents | Risk |
|---|---|---|---|
| Dataset scope | [DEC-001](decisions.md#dec-001) | PROJECT_DIRECTION §1, §7, §14, §15, §16; agent files ([activity_log](activity_log.md)) | [RISK-005](risks.md#risk-005) |
| Execution location | [DEC-002](decisions.md#dec-002) | PROJECT_DIRECTION §1; CLAUDE.md | [RISK-003](risks.md#risk-003) |

## Per version
| Version | GAP | RQ | H | REC | TGT | DEC (approve) | Commits | BUG/FIX | TR | EXP | Result | DEC (close) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | none (descriptive baseline) | [RQ-001](../research/research_questions.md#rq-001) | none (descriptive, no hypothesis) | [V0 reference](../research/architecture_research.md#v0-reference) (unmodified YOLOv13n, no REC) | [TGT-V0](../research/performance_targets.md#tgt-v0) sanity band — **DRAFT — NOT FROZEN, DEC pending** | pending (user DEC) | not yet | not yet | not yet | not yet (design [EXP-001](../research/research_methodology.md#exp-001) provisional, not registered) | not yet | not yet |
| V1 | [GAP-001](../research/research_gap_analysis.md#gap-001) (PARTIALLY ADDRESSED); supporting: [GAP-003](../research/research_gap_analysis.md#gap-003) (UNCERTAIN) | [RQ-002](../research/research_questions.md#rq-002) | [H-001](../research/research_questions.md#h-001) (DRAFT) | [REC-001](../research/architecture_research.md#rec-001) LACFM-v1 — DRAFT; overlap verdict [SUBSTANTIAL OVERLAP](../research/architecture_comparison.md#lacfm) | [TGT-V1](../research/performance_targets.md#tgt-v1) — **DRAFT — NOT FROZEN, DEC pending** | pending (user DEC on V1 direction, REC-001, TGT-V1) | not yet | not yet | not yet | not yet (design [EXP-002](../research/research_methodology.md#exp-002) provisional, not registered) | not yet | not yet |
| V2 | — | — | — | — | — | — | — | — | — | — | — | — |
| V3 | — | — | — | — | — | — | — | — | — | — | — | — |
| V4 | — | — | — | — | — | — | — | — | — | — | — | — |

Notes (2026-12-16):
- V0 and V1 have completed Research Stage 1, Cycle 1 ([THR-002](../comms/threads/THR-002.md), [MSG-003](../comms/inbox/tracking.md#msg-003)). Gate G-TGT is **not passed** for either version: no target is frozen and no approval DEC exists.
- Protocol prerequisites that must be settled before freezing either target: validation split, schedule and initialisation, seeds ([performance_targets.md](../research/performance_targets.md#protocol-prerequisites-must-be-settled-before-freezing-either-target)).
- [GAP-002](../research/research_gap_analysis.md#gap-002) (UNCERTAIN, no experiment planned) and [GAP-004](../research/research_gap_analysis.md#gap-004) (UNCERTAIN, relevant to V4) exist but are not yet mapped to a version row.
- Overlap verdicts for the V2–V4 candidate modules are recorded as evidence under [RISK-001](risks.md#risk-001); no RQ/H/REC/TGT exists for V2–V4 yet.

## Links
- Depends on: [decisions.md](decisions.md), [risks.md](risks.md), [activity_log.md](activity_log.md), [experiments.md](experiments.md), Research outputs ([research_gap_analysis.md](../research/research_gap_analysis.md), [research_questions.md](../research/research_questions.md), [architecture_research.md](../research/architecture_research.md), [performance_targets.md](../research/performance_targets.md), [research_methodology.md](../research/research_methodology.md), [architecture_comparison.md](../research/architecture_comparison.md)); Testing outputs (not yet created)
- Used by: [reports/](reports/README.md), version-close gate (G-Close)
