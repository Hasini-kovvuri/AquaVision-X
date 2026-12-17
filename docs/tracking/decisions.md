# Decision Log (DEC-###)

User decisions only. Issued and recorded by Tracking. A decision changes only through a later DEC that references it.

<a id="dec-001"></a>
### DEC-001 — Dataset scope: RUOD only

| Field | Value |
|---|---|
| Date | 2026-12-17 |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| Decision | Use **only the RUOD dataset**. No DUO. No cross-dataset evaluation. |
| Options considered | Not recorded (PROJECT_DIRECTION previously listed DUO as a secondary dataset for cross-dataset evaluation; the user removed it) |
| Evidence | Not applicable (scope decision) |
| Consequences | DUO removed from PROJECT_DIRECTION (§7, Week 10 of §14, §15 checklist) and agent files; G7 no longer requires DUO cross-dataset results. Generalization beyond RUOD cannot be claimed — accepted risk [RISK-005](risks.md#risk-005). |
| Status | ACTIVE |

<a id="dec-002"></a>
### DEC-002 — Execution: local PC only

| Field | Value |
|---|---|
| Date | 2026-12-17 |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| Decision | **All training and testing run locally on this PC.** |
| Options considered | Not recorded |
| Evidence | Not applicable (scope decision); hardware capability to be verified at G0 |
| Consequences | No cloud GPU or AUV hardware is assumed. Training time and batch size depend on local hardware — see [RISK-003](risks.md#risk-003). Hardware details to be recorded in [tech_inventory.md](tech_inventory.md). |
| Status | **SUPERSEDED by [DEC-004](#dec-004)** (status note added 2026-12-16 20:57 IST; content above unchanged). Was ACTIVE 2026-12-17 stamp to 2026-12-16 (see IF-001 in [status.md](status.md#if-001)). |

<a id="dec-003"></a>
### DEC-003 — Standing approvals for autonomous orchestration

| Field | Value |
|---|---|
| Date | 2026-12-16 (logged 20:18 IST) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| Decision | **Pre-approved:** (1) pip installs inside a project virtual environment (including pymupdf and the YOLOv13 requirements); (2) downloading the YOLOv13 code, the official COCO-pretrained YOLOv13n weights, and RUOD into `data/raw/`; (3) validation split = 15% of the RUOD train set, fixed seed; test set used once per version only; (4) smoke tests and controlled training runs of up to 12 hours each; (5) bug loops (max 5) and performance loops (max 3) as in [CLAUDE.md §2](../../CLAUDE.md); (6) commit and push to GitHub after every completed stage. |
| Direction rule (V1) | Research runs a novelty search on **option C** (degradation-estimate-conditioned context and edge prior; drop LBAM). If no published work matches, adopt option C. If a match is found, use **option A** (controlled replication) and label it as such. Research drafts targets; Tracking **freezes them before any training of that version** and logs the freeze; targets never change after results are seen. |
| User must be asked only if | GPU cannot train YOLOv13n or disk is too low; a download needs a manual browser step or GitHub login; a loop hits its cap; something would delete data or go outside the project; anything not covered above. |
| Reporting | Tracking writes a short progress report to [reports/](reports/README.md) after every stage. |
| Resolves | [status.md](status.md#awaiting-user-decision) pending item 5 (validation split: 15% of RUOD train, fixed seed) and item 6 (pretrained weights: COCO `yolov13n.pt`). Sets the **rule** for item 1 (V1 direction: C if no match, else A), not the outcome. |
| Does NOT decide | Items 2–4: [REC-001](../research/architecture_research.md#rec-001) approval and the freeze of [TGT-V0](../research/performance_targets.md#tgt-v0) / [TGT-V1](../research/performance_targets.md#tgt-v1). These remain DRAFT — NOT FROZEN. Item 7 (3 seeds, epoch budget) is not explicitly decided. System-level installs (e.g. Python itself) are not covered. |
| Approvals | Logged as [APR-001…APR-006](approvals.md) |
| Status | ACTIVE. First stop condition triggered on 2026-12-16: no CUDA GPU and no Python ([RISK-003](risks.md#risk-003)); pipeline paused awaiting the user ([RPT-001](reports/RPT-001.md)). **Amended by [DEC-004](#dec-004) (2026-12-16 20:57 IST):** the "ask the user only if" list is replaced by DEC-004's; the GPU stop condition is resolved by moving training off this PC; APR-004 (controlled runs up to 12 h) no longer applies to this PC (smoke tests only). Other standing approvals (APR-001, APR-002, APR-003, APR-005, APR-006) stay in force. |

<a id="dec-004"></a>
### DEC-004 — Deliverable: tested codebase + handover package; no full training on this PC (replaces DEC-002)

| Field | Value |
|---|---|
| Date | 2026-12-16 (logged 20:57 IST) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| User's words | "Our deliverable for now is a clean, tested codebase + training script for handover. No full training on this PC. Training will be run later by someone else on a GPU." |
| Decision | (1) The current deliverable is a **clean, tested codebase plus a handover package** for an external GPU trainer. (2) **No full training on this PC.** (3) Training (L4 controlled runs) and the per-version final test-set evaluation are run later by a third party on a GPU. |
| Replaces | [DEC-002](#dec-002) (all training and testing locally on this PC) — status SUPERSEDED. |
| Pipeline ordered (autonomous, under DEC-003 standing approvals) | 1. Research finishes the option-C novelty search (degradation-conditioned context and edge prior; drop LBAM), applies the [DEC-003](#dec-003) direction rule, drafts REC specs and TGT targets; **Tracking freezes the targets before handover.** 2. Development builds V0 (unmodified YOLOv13n) and each approved module behind config flags (V0–V4). 3. Testing runs L1 unit, L2 graph and L3 CPU smoke tests on a small RUOD sample (max 200 images); Loop A until all pass; checks that every version exports to ONNX. 4. Development produces the **handover package**: `README_TRAINING.md` (setup, commands, GPU requirements, expected time per run); scripts for RUOD download and preparation (official test set; 15% val split from train, fixed seed); `train.py`, `evaluate.py`, `benchmark.py`, `export_onnx.py`; configs V0–V4 with 3 seeds each; a results template the trainer fills in and returns (logs + metrics) so Loop B can run later against the frozen targets. 5. Tracking writes a final handover report in `docs/tracking/reports/`, then commit and push. |
| **Edge / ONNX constraint (new)** | All modules must be **exportable to ONNX** for a future Raspberry Pi deployment: **no flash-attn, no FFT, no deformable convolution.** This affects LACFM's "Frequency" branch ([PROJECT_DIRECTION §5.2](../../PROJECT_DIRECTION.md)): an FFT / frequency-domain branch is now excluded, not merely deferred. YOLOv13's optional flash-attn path must be disabled or bypassed in every exported model. |
| Consequences | L4 controlled runs and **Loop B are DEFERRED** until results come back from the external trainer ([loops.md](loops.md#loop-b)). The test-set-once rule still applies: the external trainer runs the final test evaluation **once per version**. Version-close (CLAUDE.md §5) cannot complete until results return. [RISK-003](risks.md#risk-003) mitigated; residual third-party risks recorded. [RISK-006](risks.md#risk-006) (no Python on this PC) blocks L1–L3 tests, ONNX export checks and sample preparation. |
| User must be asked only for | GitHub login; a download that needs a browser; a loop hitting its cap; anything that would delete data. (Replaces the DEC-003 list.) |
| Does NOT decide | Python installation on this PC (a system-level install; extraction of a project-local Python was denied by the permission classifier — see [RISK-006](risks.md#risk-006), [status.md](status.md#awaiting-user-decision)). Approval of any REC spec. Epoch budget. |
| Status | ACTIVE |

<a id="applications"></a>
## Applications of standing rules (not new decisions)

These are records of the orchestrator applying an existing DEC's rule. They are **not** user decisions and do not get DEC numbers. Details: [approvals.md](approvals.md#apr-007).

| Date | Rule applied | Application | Record |
|---|---|---|---|
| 2026-12-16 | [DEC-003](#dec-003) direction rule | Option C adopted (no verified MATCH; closest UADet PARTIAL; framed as incremental). LBAM dropped | [APR-007](approvals.md#apr-007) |
| 2026-12-16 | [DEC-003](#dec-003) rule; [DEC-004](#dec-004) step 2 | REC-002…REC-006 accepted for implementation; PROJECT_DIRECTION §8/§9/§11 updated to the option-C version map | [APR-008](approvals.md#apr-008) |
| 2026-12-16 | [DEC-004](#dec-004) ("freeze the targets before handover"); [DEC-003](#dec-003) | TGT-V0…TGT-V4 frozen; SHA256 recorded | [APR-009](approvals.md#apr-009), [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| 2026-12-16 | [DEC-004](#dec-004) (forbids only full training here) | Inference-only ONNX export and CPU benchmarking on this PC allowed | [APR-010](approvals.md#apr-010) |

Still open for the user (not decided by any DEC): epochs and batch (orchestrator defaults 300 / 32), Python on this PC ([RISK-006](risks.md#risk-006)), AGPL-3.0 objection, if any ([RISK-008](risks.md#risk-008)), and institutional access to the two unread leads ([RISK-007](risks.md#risk-007)).

## Links

- Depends on: user instructions in chat (2026-12-16 for DEC-003 and DEC-004), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Used by (DEC-004): [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md), [CLAUDE.md](../../CLAUDE.md), [risks.md](risks.md#risk-003), [loops.md](loops.md), [status.md](status.md), [MSG-005](../comms/broadcast.md#msg-005), [THR-004](../comms/threads/THR-004.md), [RPT-002](reports/RPT-002.md)
- Used by: [CLAUDE.md](../../CLAUDE.md), [risks.md](risks.md), [approvals.md](approvals.md), [status.md](status.md), [activity_log.md](activity_log.md), [traceability.md](traceability.md), [tech_inventory.md](tech_inventory.md), [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md), [MSG-004](../comms/broadcast.md#msg-004), [THR-003](../comms/threads/THR-003.md), [RPT-001](reports/RPT-001.md)
