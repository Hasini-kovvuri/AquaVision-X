# Traceability Matrix

This matrix follows each requirement to its result: `GAP → RQ → H → REC → TGT → DEC → commits → BUG/FIX → TR → EXP → result → DEC(close)`. Every cell is a link. Stages not yet reached are "not yet".

**Updated 2026-12-16 (about 21:25 IST):** Stage 1 is closed for V0–V4. Option C was adopted ([APR-007](approvals.md#apr-007)), REC-002 to REC-006 were accepted ([APR-008](approvals.md#apr-008)), and all TGTs were frozen ([APR-009](approvals.md#apr-009), [FRZ-001](targets_vs_results.md#freeze-2026-12-16)). These are orchestrator applications of the [DEC-003](decisions.md#dec-003) and [DEC-004](decisions.md#dec-004) rules; there is no new DEC. Report: [RPT-003](reports/RPT-003.md).

## Project-level (scope)
| Item | Decision | Affected documents | Risk |
|---|---|---|---|
| Dataset scope | [DEC-001](decisions.md#dec-001) | PROJECT_DIRECTION §1, §7, §14, §15, §16; agent files ([activity_log](activity_log.md)) | [RISK-005](risks.md#risk-005) |
| Execution location | [DEC-002](decisions.md#dec-002) (SUPERSEDED) → [DEC-004](decisions.md#dec-004) (handover; external trainer) | PROJECT_DIRECTION §1, §5.2, §8, §12, §14, §16; CLAUDE.md | [RISK-003](risks.md#risk-003), [RISK-006](risks.md#risk-006) |
| Standing approvals / direction rule | [DEC-003](decisions.md#dec-003) | [approvals.md](approvals.md) APR-001 to APR-010 | [RISK-001](risks.md#risk-001), [RISK-007](risks.md#risk-007) |
| Version map (option C) | [DEC-003](decisions.md#dec-003) rule → [APR-007](approvals.md#apr-007), [APR-008](approvals.md#apr-008) | PROJECT_DIRECTION §8, §9, §11 (marked "(DEC-003 rule, option C)"); [version map](../research/architecture_research.md#version-map) | [RISK-001](risks.md#risk-001), [RISK-007](risks.md#risk-007) |
| YOLOv13 code and licence | under [APR-002](approvals.md#apr-002) | [tech_inventory.md](tech_inventory.md), [HO-001](../handoffs/HO-001_reconnaissance.md) | [RISK-004](risks.md#risk-004), [RISK-008](risks.md#risk-008) |
| Training protocol | [frozen protocol](targets_vs_results.md#frozen-protocol) (epochs/batch are orchestrator defaults pending user confirmation) | [research_methodology.md §1](../research/research_methodology.md#protocol) | [RISK-009](risks.md#risk-009) |

## Per version
| Version | GAP | RQ | H | REC | TGT | DEC (approve) | Commits | BUG/FIX | TR | EXP | Result | DEC (close) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | none (descriptive baseline) | [RQ-001](../research/research_questions.md#rq-001) | none (descriptive) | [REC-002](../research/architecture_research.md#rec-002) (baseline + harness) | [TGT-V0](../research/performance_targets.md#tgt-v0): **FROZEN 2026-12-16** ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) | [APR-008](approvals.md#apr-008), [APR-009](approvals.md#apr-009) (DEC-003/DEC-004 rule; no new DEC) | not yet (no AVX code; submodule staged) | not yet | not yet | [EXP-001](experiments.md#exp-001) PLANNED; [EXP-008](experiments.md#exp-008) PLANNED | not yet | not yet |
| V1 | [GAP-001](../research/research_gap_analysis.md#gap-001) | [RQ-003](../research/research_questions.md#rq-003) | [H-002](../research/research_questions.md#h-002), [H-003](../research/research_questions.md#h-003) | [REC-003](../research/architecture_research.md#rec-003) (DE + LACFM-DC; control V1-u) | [TGT-V1](../research/performance_targets.md#tgt-v1) Parts A + B: **FROZEN 2026-12-16** | [APR-007](approvals.md#apr-007), [APR-008](approvals.md#apr-008), [APR-009](approvals.md#apr-009) | not yet | not yet | not yet | [EXP-002](experiments.md#exp-002), [EXP-003](experiments.md#exp-003) PLANNED | not yet | not yet |
| V2 | none cited by Research | [RQ-004](../research/research_questions.md#rq-004) | [H-004](../research/research_questions.md#h-004), [H-005](../research/research_questions.md#h-005) | [REC-004](../research/architecture_research.md#rec-004) (DC-EP; control V2-u) | [TGT-V2](../research/performance_targets.md#tgt-v2) Parts A + B: **FROZEN 2026-12-16** | [APR-007](approvals.md#apr-007), [APR-008](approvals.md#apr-008), [APR-009](approvals.md#apr-009) | not yet (only after V1 closes) | not yet | not yet | [EXP-004](experiments.md#exp-004), [EXP-005](experiments.md#exp-005) PLANNED | not yet | not yet |
| V3 | [GAP-004](../research/research_gap_analysis.md#gap-004) (*Tracking's mapping by topic; Research to confirm*) | [RQ-005](../research/research_questions.md#rq-005) | [H-006](../research/research_questions.md#h-006) | [REC-005](../research/architecture_research.md#rec-005) (CABW; **labelled replication** of MCAWIoU) | [TGT-V3](../research/performance_targets.md#tgt-v3): **FROZEN 2026-12-16** (H₃ is procedural, [recorded later](targets_vs_results.md#v3-h3)) | [APR-008](approvals.md#apr-008), [APR-009](approvals.md#apr-009) | not yet | not yet | not yet | [EXP-006](experiments.md#exp-006) PLANNED | not yet | not yet |
| V4 | none cited by Research | [RQ-006](../research/research_questions.md#rq-006) | [H-007](../research/research_questions.md#h-007) | [REC-006](../research/architecture_research.md#rec-006) (consolidation + ONNX package) | [TGT-V4](../research/performance_targets.md#tgt-v4): **FROZEN 2026-12-16** | [APR-008](approvals.md#apr-008), [APR-009](approvals.md#apr-009) | not yet | not yet | not yet | [EXP-007](experiments.md#exp-007), [EXP-008](experiments.md#exp-008) PLANNED | not yet | not yet |

### Superseded chain (kept for history)
| Was | Superseded by | Reason |
|---|---|---|
| [RQ-002](../research/research_questions.md#rq-002) | [RQ-003](../research/research_questions.md#rq-003) | Option C adopted |
| [H-001](../research/research_questions.md#h-001) | [H-002](../research/research_questions.md#h-002), [H-003](../research/research_questions.md#h-003) | Option C adopted |
| [REC-001](../research/architecture_research.md#rec-001) (LACFM-v1) | [REC-003](../research/architecture_research.md#rec-003) | Option C adopted; never approved |
| [TGT-V1 v0.1](../research/performance_targets.md#tgt-v1-v0-1) | [TGT-V1](../research/performance_targets.md#tgt-v1) | Re-derived for option C; v0.1 was never frozen |
| [EXP-002 v0.1](../research/research_methodology.md#exp-002-v0-1) | [EXP-002](experiments.md#exp-002) | Re-specified for LACFM-DC |
| PROJECT_DIRECTION V2 (LBAM) | dropped | REDUNDANT WITH BASELINE ([architecture_comparison.md](../research/architecture_comparison.md#lbam)) |

Notes:
- G-TGT is **passed for V0–V4** (targets frozen before any code or training). G-A, G-B and G-Close are not reached for any version. L4, Loop B and the test evaluation are DEFERRED to the external trainer ([DEC-004](decisions.md#dec-004)).
- [GAP-002](../research/research_gap_analysis.md#gap-002) (fixed frequency bands) is not addressed: the FFT branch is excluded by DEC-004. [GAP-003](../research/research_gap_analysis.md#gap-003) (unablated modifications, single-run evidence) is addressed by the protocol (3 seeds, mandatory `-u` controls, leave-one-out), not by a module.
- If [RISK-007](risks.md#risk-007) materialises, the V1 and V2 rows revert to option A and need new RECs, new TGTs and a new user DEC before training.

## Links
- Depends on: [decisions.md](decisions.md), [approvals.md](approvals.md), [risks.md](risks.md), [activity_log.md](activity_log.md), [experiments.md](experiments.md), [targets_vs_results.md](targets_vs_results.md), Research outputs ([research_gap_analysis.md](../research/research_gap_analysis.md), [research_questions.md](../research/research_questions.md), [architecture_research.md](../research/architecture_research.md), [performance_targets.md](../research/performance_targets.md), [research_methodology.md](../research/research_methodology.md), [novelty_option_c.md](../research/novelty_option_c.md)); Testing outputs (none yet)
- Used by: [reports/](reports/README.md) ([RPT-003](reports/RPT-003.md)), version-close gate (G-Close), [status.md](status.md)
