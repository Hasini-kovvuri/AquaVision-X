# AquaVision-X Status — 2026-12-16 (updated about 21:25 IST)
**Current phase / gate:** **Handover build ([DEC-004](decisions.md#dec-004)).** Stage 1 is CLOSED for V0–V4: option C adopted, REC-002…REC-006 accepted, and **TGT-V0…V4 FROZEN** ([RPT-003](reports/RPT-003.md)). Next: Development builds V0 + harness (Stage 2). **Testing is BLOCKED: no Python** ([RISK-006](risks.md#risk-006)). L4 and Loop B are **DEFERRED** (DEC-004).          **Week (of 12):** 1 (start date to be reconciled, see [IF-001](#if-001))

Scope: RUOD only ([DEC-001](decisions.md#dec-001)). Deliverable: a tested codebase + training handover package. No full training on this PC; modules must be ONNX-exportable ([DEC-004](decisions.md#dec-004)). Standing approvals: [DEC-003](decisions.md#dec-003). Rule applications: [APR-007…APR-010](approvals.md#apr-007). Version map: [PROJECT_DIRECTION §8](../../PROJECT_DIRECTION.md).

## Active tasks
| TASK | Owner | State | Links |
|---|---|---|---|
| <a id="task-001"></a>TASK-001 | research | DONE 2026-12-16: option-C search, REC-002…006, TGT-V0…V4, EXP-001…008. Follow-ups: the two unread leads ([RISK-007](risks.md#risk-007)) and the GAP mapping for V2–V4 | [MSG-009](../comms/inbox/tracking.md#msg-009), [MSG-013](../comms/inbox/research.md#msg-013) |
| <a id="task-002"></a>TASK-002 | development | DONE 2026-12-16 21:16: static recon ([HO-001](../handoffs/HO-001_reconnaissance.md)) | [MSG-008](../comms/inbox/tracking.md#msg-008) |
| <a id="task-004"></a>TASK-004 | development | READY: build V0 + shared harness per [REC-002](../research/architecture_research.md#rec-002), then V1/V1-u per [REC-003](../research/architecture_research.md#rec-003); handover package. Reply to [MSG-010](../comms/inbox/development.md#msg-010) (feasibility of the parser patches) | [MSG-012](../comms/inbox/development.md#msg-012), [APR-008](approvals.md#apr-008) |
| <a id="task-005"></a>TASK-005 | testing | WAITING (no Python; no code yet). Acknowledge [MSG-005](../comms/broadcast.md#msg-005) | [MSG-011](../comms/inbox/testing.md#msg-011), [RISK-006](risks.md#risk-006) |
| <a id="task-006"></a>TASK-006 | tracking | DONE about 21:25: Stage 1 close recorded; [FRZ-001](targets_vs_results.md#freeze-2026-12-16); EXPs registered; [RPT-003](reports/RPT-003.md) | [MSG-014](../comms/broadcast.md#msg-014) |

## Blocked
- **L1–L3 tests, ONNX export check, EXP-008 benchmarks, RUOD sample preparation.** BLOCKER: no Python ([RISK-006](risks.md#risk-006)). Who must act: **the user**.
- **L4 controlled runs, Loop B, final test evaluation:** DEFERRED until the external GPU trainer returns results ([DEC-004](decisions.md#dec-004)).
- **V2+ code:** only after V1 closes (sequencing in [research_methodology.md §2](../research/research_methodology.md#run-budget)).

## Awaiting user decision
0. **Python on this PC** ([RISK-006](risks.md#risk-006)): approve an install (system-level, or extracting `.tools/dl/python.zip`), or provide Python.
1. **Epochs/batch:** orchestrator defaults are 300 / 32, pending confirmation. A change before training is a new DEC that applies to all versions ([RISK-009](risks.md#risk-009)).
2. **AGPL-3.0:** the user was informed and work proceeds unless they object. The project licence is not decided ([RISK-008](risks.md#risk-008)). Related: submodule vs vendoring (HO-001 Q4).
3. **Institutional access** to read the two unresolved novelty leads ([RISK-007](risks.md#risk-007)).
- Resolved by rule application (no new DEC): V1 direction → option C ([APR-007](approvals.md#apr-007)); REC approval ([APR-008](approvals.md#apr-008)); target freeze ([APR-009](approvals.md#apr-009)); local ONNX/CPU benchmarking ([APR-010](approvals.md#apr-010)); flash-attn disabled in training (part of the [frozen protocol](targets_vs_results.md#frozen-protocol)); RUOD download (in progress under [APR-002](approvals.md#apr-002)).
- Earlier: validation split and pretrained weights resolved ([DEC-003](decisions.md#dec-003)); 3 seeds resolved ([DEC-004](decisions.md#dec-004)); GPU blocker resolved (DEC-004).

## Recently completed
- 2026-12-16 about 21:25: **Stage 1 closed for V0–V4** ([RPT-003](reports/RPT-003.md)). Option C adopted; REC-002…006 accepted; PROJECT_DIRECTION §8/§9/§11 updated ("(DEC-003 rule, option C)"); **TGT-V0…V4 frozen**, SHA256 `d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59`; EXP-001…008 registered as PLANNED; RISK-007/008/009 opened. Not committed.
- 2026-12-16 21:16: Development static recon [HO-001](../handoffs/HO-001_reconnaissance.md). Submodule pinned at `7328994` (AGPL-3.0); COCO weights verified by SHA256.
- 2026-12-16: Research Stage 1 Cycle 2 ([novelty_option_c.md](../research/novelty_option_c.md), [MSG-009](../comms/inbox/tracking.md#msg-009)).
- 2026-12-16 20:57: [DEC-004](decisions.md#dec-004) logged ([RPT-002](reports/RPT-002.md)).
- 2026-12-16 20:18: [DEC-003](decisions.md#dec-003) logged ([RPT-001](reports/RPT-001.md)).

## Integrity flags
<a id="if-001"></a>
- **IF-001 (low): date inconsistency.** [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md), [DEC-001](decisions.md#dec-001)/[DEC-002](decisions.md#dec-002) and ACT-001 to ACT-014 are stamped 2026-12-17, but the system date is 2026-12-16. Still awaiting orchestrator/user confirmation.
<a id="if-002"></a>
- **IF-002 (medium): TGT-V1/V2 frozen before Research's stated precondition was met.** Research wrote that the two unresolved leads "must be read before the TGT-V1 freeze" ([MSG-009](../comms/inbox/tracking.md#msg-009) §1; [TGT-V1](../research/performance_targets.md#tgt-v1) uncertainty (d)). The orchestrator froze anyway under DEC-004 and recorded the leads as [RISK-007](risks.md#risk-007). Not a results-integrity breach, because no result exists. **Rule going forward:** if a lead is a MATCH, TGT-V1/V2 change only through a new user DEC, made **before** any V1/V2 training.
<a id="if-003"></a>
- **IF-003 (low): missing copies.** Development's [MSG-006](../comms/inbox/research.md#msg-006) (to research) and [MSG-007](../comms/inbox/testing.md#msg-007) (to testing) were not copied to the tracking inbox (CLAUDE.md §3). Both are summarised in [MSG-008](../comms/inbox/tracking.md#msg-008). Tracking read the originals and logged them (ACT-046). Development has been reminded ([MSG-012](../comms/inbox/development.md#msg-012)).
<a id="if-004"></a>
- **IF-004 (note): lane exception.** On the orchestrator's instruction, Tracking edited two files outside `docs/tracking/`. In `PROJECT_DIRECTION.md` §8/§9/§11 it applied the version map; old text is kept struck through, and each edit is marked "(DEC-003 rule, option C)". In `docs/research/performance_targets.md` it changed only the freeze markers; the pre-freeze banner is quoted. Research has been informed ([MSG-013](../comms/inbox/research.md#msg-013)).
- No metric integrity issue: no AquaVision-X result exists (checked at the freeze, [FRZ-001](targets_vs_results.md#freeze-2026-12-16)).
- Watch items: (a) no agent may report L1–L3 or ONNX results while [RISK-006](risks.md#risk-006) is open; (b) no document may call option C "novel" or "first" ([RISK-001](risks.md#risk-001)); (c) any edit to `performance_targets.md` target text must match a new DEC (check the SHA256).

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | PASSED for static checks only; execution checks blocked (no Python) | [HO-001](../handoffs/HO-001_reconnaissance.md), [RISK-006](risks.md#risk-006) |
| G2.5 Novelty (V1–V2) | PASSED by rule: option C adopted ([APR-007](approvals.md#apr-007)); residual [RISK-007](risks.md#risk-007) | [novelty_option_c.md](../research/novelty_option_c.md#verdict) |
| **G-TGT V0–V4** | **PASSED 2026-12-16**: frozen before any code or training | [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| G1 Data | NOT STARTED: RUOD download in progress, partial (interrupted, resuming with `curl -C -`); checksums pending | [tech_inventory.md](tech_inventory.md) |
| G-A (L1–L3 + ONNX), all versions | BLOCKED (no Python; no code yet) | [RISK-006](risks.md#risk-006) |
| L4 / Loop B (G-B) | DEFERRED per [DEC-004](decisions.md#dec-004) | [loops.md](loops.md#loop-b) |
| G-Close (test eval once) | DEFERRED: run once per version by the external trainer | [DEC-004](decisions.md#dec-004) |
| G2–G9 (others) | NOT STARTED | — |

## Next 3 actions
1. User (via orchestrator): Python ([RISK-006](risks.md#risk-006)); confirm or change epochs/batch ([RISK-009](risks.md#risk-009)); any AGPL objection ([RISK-008](risks.md#risk-008)).
2. Development: V0 + harness per [REC-002](../research/architecture_research.md#rec-002), then V1/V1-u per [REC-003](../research/architecture_research.md#rec-003); verify the RUOD download when it completes (it was interrupted and is resuming; check sizes and record SHA256, since none are published).
3. Once Python exists, Testing runs L1–L3, ONNX and EXP-008, and Tracking records Loop A. Then the handover package and the handover report.

## Links
- Depends on: [decisions.md](decisions.md), [approvals.md](approvals.md), [risks.md](risks.md), [tech_inventory.md](tech_inventory.md), [loops.md](loops.md), [activity_log.md](activity_log.md), [comms_index.md](comms_index.md), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md), [experiments.md](experiments.md), [RPT-001](reports/RPT-001.md), [RPT-002](reports/RPT-002.md), [RPT-003](reports/RPT-003.md), [PROJECT_DIRECTION.md §8, §14](../../PROJECT_DIRECTION.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
