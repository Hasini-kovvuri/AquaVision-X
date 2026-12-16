# AquaVision-X Status — 2026-12-16
**Current phase / gate:** Pre-G0. Research Stage 1 (Cycle 1) for V0/V1 is done; G0 Recon has not started; G-TGT is not passed for V0 or V1.          **Week (of 12):** 1 (start date to be reconciled, see [IF-001](#if-001))

Scope: RUOD only ([DEC-001](decisions.md#dec-001)); all training and testing local ([DEC-002](decisions.md#dec-002)).

## Active tasks
None assigned. (TASK IDs will be issued when work is assigned.)

## Blocked
- **V0/V1 Development and Testing**: blocked until the user decides on the items below and Tracking logs the DEC(s) and freezes the targets (G-TGT). Who must act: the user, via the orchestrator.
- **EXP-001 / EXP-002 registration**: the IDs are provisional in [research_methodology.md](../research/research_methodology.md#exp-001). Tracking will register them in [experiment_registry.csv](experiment_registry.csv) as PLANNED when the orchestrator confirms. No experiment is authorised.

## Awaiting user decision
Raised in [MSG-003](../comms/inbox/tracking.md#msg-003) ([THR-002](../comms/threads/THR-002.md)). Nothing is approved or frozen.
1. **V1 direction** given the overlap verdicts ([RISK-001](risks.md#risk-001)): (a) keep the modules as a controlled replication study, (b) revise the modules, or (c) a mix ([options](../research/architecture_comparison.md#overall-assessment)).
2. **Approve [REC-001](../research/architecture_research.md#rec-001)** (LACFM-v1, DRAFT; SUBSTANTIAL OVERLAP; must not be called novel).
3. **Approve and freeze [TGT-V0](../research/performance_targets.md#tgt-v0)** (sanity band, DRAFT — NOT FROZEN).
4. **Approve and freeze [TGT-V1](../research/performance_targets.md#tgt-v1)** (DRAFT — NOT FROZEN; must be frozen before any V0/V1 result is seen).
5. **Validation split**: RUOD has no official val split. Research recommends carving 15% of the official train set (fixed seed, near-duplicate aware) and leaving the official 4,200 test images untouched. Split decisions need approval.
6. **Pretrained weights**: COCO `yolov13n.pt` for all versions or scratch for all versions. Downloading the weights needs an approval logged in [approvals.md](approvals.md).
7. Also pending: 3 seeds per configuration; epoch budget after G0.
- Still pending from before: **G0 reconnaissance** (PROJECT_DIRECTION §16) must run, and the user must review its report, before environment setup or any dataset download.

## Recently completed
- 2026-12-16: **Research Stage 1, Cycle 1 (V0 + V1).** Outputs are in `docs/research/` ([literature_review.md](../research/literature_review.md), [architecture_comparison.md](../research/architecture_comparison.md), [architecture_research.md](../research/architecture_research.md), [performance_targets.md](../research/performance_targets.md), [research_questions.md](../research/research_questions.md), [research_methodology.md](../research/research_methodology.md), [research_gap_analysis.md](../research/research_gap_analysis.md), [future_research_directions.md](../research/future_research_directions.md), [ai_research_verification.md](../research/ai_research_verification.md), [related_work_matrix.csv](../research/related_work_matrix.csv), [references.bib](../research/references.bib)). Overlap verdicts: LACFM SUBSTANTIAL OVERLAP, LBAM REDUNDANT WITH BASELINE, BPA SUBSTANTIAL OVERLAP, loss SUBSTANTIAL OVERLAP. Logged in [activity_log.md](activity_log.md) (ACT-015 to ACT-026), [traceability.md](traceability.md), [comms_index.md](comms_index.md) and [risks.md](risks.md#risk-001).
- 2026-12-17 (stamp, see [IF-001](#if-001)): [DEC-001](decisions.md#dec-001) and [DEC-002](decisions.md#dec-002) logged; the orchestrator's scope edits are recorded in [activity_log.md](activity_log.md).
- 2026-12-17 (stamp): Tracking docs, comms folders and the risk register ([RISK-001](risks.md#risk-001) to [RISK-005](risks.md#risk-005)) initialised; [MSG-001](../comms/broadcast.md#msg-001) broadcast ([THR-001](../comms/threads/THR-001.md)).

## Could-not-verify items relevant to G0 (from Research)
Source: [MSG-003 §4](../comms/inbox/tracking.md#msg-003), [literature_review.md](../research/literature_review.md#could-not-verify).
- **Local PDFs for YOLOv13 and YOLO-CAB could not be read**: `pdftoppm` (poppler) is not installed, and whole-file reads exceeded the request size limit. Their content comes from arXiv/MDPI HTML, so there are no page numbers. Installing poppler would be a system-level install and needs user approval.
- **YOLOv13 code checks are delegated to Development** via [MSG-002](../comms/inbox/development.md#msg-002), to be done at G0: YOLOv13n channel counts and sizes at the taps (derived, not measured); whether YOLOv13 runs on Windows without flash-attn; hyperedge count for n (4 vs 8); the suspected FuseModule mismatch; the loss implementation.
- RUOD seed variance for YOLOv13n is unknown (no source reports it). This affects the power of the tally rule in TGT-V1.
- Three risk candidates from Research are **not yet registered** (awaiting orchestrator confirmation): flash-attn is Linux-only while the host is Windows; RUOD has no official validation split; YOLO-CAB's YOLOv13n RUOD numbers contradict the review's YOLOv8 RUOD numbers.

## Integrity flags
<a id="if-001"></a>
- **IF-001 (low): date inconsistency.** [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md), [DEC-001](decisions.md#dec-001)/[DEC-002](decisions.md#dec-002) and activity log entries ACT-001 to ACT-014 are stamped **2026-12-17** (03:29 IST), but the system date is **2026-12-16** (20:09 IST when THR-002 was logged). Research used 2026-12-16. The append-only entries were not edited; the correction is recorded as ACT-025. From now on Tracking uses the system date. The orchestrator or user should confirm which date the earlier entries should carry; it also sets the Week-1 start date. Responsible: tracking/orchestrator.
- No metric integrity issues: `docs/research/` contains only paper numbers labelled "reported by <paper>" and draft targets marked DRAFT — NOT FROZEN. No AquaVision-X results exist. (Spot check only, not a full audit.)

## Gates
| Gate | State | Evidence |
|---|---|---|
| G0 Recon | NOT STARTED | — |
| G-TGT V0 | NOT PASSED: TGT-V0 is DRAFT, DEC pending | [performance_targets.md](../research/performance_targets.md#tgt-v0) |
| G-TGT V1 | NOT PASSED: TGT-V1 is DRAFT, DEC pending | [performance_targets.md](../research/performance_targets.md#tgt-v1) |
| G2.5 Novelty (V1 module) | NOT PASSED: overlap analysis complete; user keep/revise/replace DEC pending | [architecture_comparison.md](../research/architecture_comparison.md#overall-assessment) |
| G1–G9 (others) | NOT STARTED | — |

## Next 3 actions
1. User (via orchestrator): decide items 1–7 under "Awaiting user decision". Tracking will then log the DEC(s), freeze TGT-V0/TGT-V1 and log any download approval.
2. Development: run the G0 reconnaissance (PROJECT_DIRECTION §16), including the five code checks in [MSG-002](../comms/inbox/development.md#msg-002), and verify local hardware ([RISK-003](risks.md#risk-003), [RISK-004](risks.md#risk-004), [tech_inventory.md](tech_inventory.md)).
3. Tracking: once the orchestrator confirms, register EXP-001/EXP-002 as PLANNED and the three Research risk candidates; reconcile dates ([IF-001](#if-001)).

## Links
- Depends on: [decisions.md](decisions.md), [risks.md](risks.md), [approvals.md](approvals.md), [activity_log.md](activity_log.md), [comms_index.md](comms_index.md), [traceability.md](traceability.md), [MSG-003](../comms/inbox/tracking.md#msg-003), [PROJECT_DIRECTION.md §8, §14](../../PROJECT_DIRECTION.md)
- Used by: orchestrator, all agents, [weekly/](weekly/README.md), [reports/](reports/README.md)
