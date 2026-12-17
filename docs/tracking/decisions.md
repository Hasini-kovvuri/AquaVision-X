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

<a id="dec-005"></a>
### DEC-005 — COCO → nc = 10 weight remap: load every shape-matching tensor, skip only the nc-dependent Detect cv3 tensors

| Field | Value |
|---|---|
| Date | 2026-12-17 (logged by Tracking 2026-12-17) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| User's words | "load COCO weights for all layers whose shapes match, skip the class-count-dependent head layers, and log how many tensors were loaded or skipped." |
| Question answered | Testing's spec question on [BUG-001](../comms/inbox/development.md#bug-001): [MSG-024](../comms/inbox/tracking.md#msg-024) item 3 / [MSG-023](../comms/inbox/research.md#msg-023) item 3. Upstream `Detect` sets `c3 = max(ch[0], min(nc, 100))` (80 for COCO, 64 at nc = 10), so 51 COCO tensors, not 6, change shape. |
| Decision | The COCO → nc = 10 weight remap (`models/weight_remap.py`) (1) loads **every tensor whose shape matches**; (2) **skips only the nc-dependent Detect `cv3` classification-branch tensors** (`cv3.<i>.0.1.*`, `cv3.<i>.1.*`, `cv3.<i>.2.*`, in the last layer, type Detect, and only when source and target `Detect.nc` differ), which stay at fresh init; (3) **logs the loaded and skipped counts** and the skipped key list; (4) **any shape mismatch with equal nc, or outside that set, still fails loudly** (`RemapError`). |
| Options considered | Not recorded. (Alternatives implied by [MSG-022](../comms/inbox/development.md#msg-022): keep the old 6-key rule, which fails for every nc = 10 model; or stock Ultralytics `intersect_dicts`, which skips silently.) |
| Evidence (measured) | [FIX-001](../comms/inbox/testing.md#fix-001) (commit `6c364be`): COCO `yolov13n.pt` → V0 nc = 10 **loads 847 / 898, skips 51** (17 per scale), report `runs/tests/fix001_remap_v0.json`. [TR-002](../test_reports/TR-002.md): independent check (no use of the remapper) finds exactly these 51 shape mismatches, all in Detect `cv3`, none in `cv3.*.0.0`; L1+L2 244/244 pass; equal-nc mismatch raises `RemapError`. |
| Amends | The remap rule of [REC-002](../research/architecture_research.md#rec-002) as implemented in [HO-002](../handoffs/HO-002_v0_v4_implementation.md) §3 (V0-AC6 "every tensor except the 6 `cv3.*.2` keys") and the [REC-003](../research/architecture_research.md#rec-003) AC-3 wording: "all but 6 keys" → **all but 51 keys** at nc = 10 (AC-3 equality with V0 still holds: 847 = 847). **Research still owes the document update** ([MSG-023](../comms/inbox/research.md#msg-023) item 3). Targets ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) are **not** changed: SHA256 re-checked unchanged 2026-12-17. |
| Consequences | At nc = 10 the whole classification branch except `cv3.*.0.0` (the DWConv on ch[i]) starts from **random init** in every version (V0–V4), so cross-version comparisons stay like-for-like. **Effect on accuracy: not measured.** Closes [BUG-001](../comms/inbox/development.md#bug-001) through [LOOP-V0-A1](loops.md#loop-v0-a1). |
| Status | ACTIVE. Implemented (`6c364be`) and verified ([TR-002](../test_reports/TR-002.md)). Doc wording update by Research OPEN. |

<a id="dec-006"></a>
### DEC-006 — RUOD train image 008431.jpg: neutralise the EXIF orientation so image and labels agree (option A)

| Field | Value |
|---|---|
| Date | 2026-12-17 (logged by Tracking 2026-12-17) |
| Decided by | User |
| Source | User reply in chat (relayed by the orchestrator): "A" |
| Problem | `prepare_ruod.py` run 1 (`runs/prepare_ruod_2026-12-17.log`) stopped on 1 JSON/image size mismatch: `008431.jpg: json 1024x683 vs file 683x1024`. The file carries EXIF Orientation = 6; the JSON lists the rotated 1024×683 size, but its boxes are in the **raw 683×1024 frame** (one box spans y 712–1023). Loaders (`cv2.imread`, Ultralytics `exif_size`) apply the EXIF rotation, so image and labels would disagree. |
| Options | **A (chosen):** `prepare_ruod.py` makes image and labels agree by neutralising the EXIF orientation for images whose boxes are in the raw frame; no image dropped, split unchanged. **B (rejected):** exclude the image (a split change). **C (rejected):** `--allow-size-mismatch`, accepting a mislabelled image. |
| Decision | Option A. Applies to `prepare_ruod.py` (Development). The frozen [DEC-003](#dec-003) split (`configs/splits/`) is **not** changed; class mapping and metrics are not changed. |
| Implementation | By Development, **in progress and uncommitted at the time of logging** (`scripts/prepare_ruod.py`, `docs/architecture.md` §11, working tree on top of `20feb5c`): images with a non-identity EXIF orientation get their frame decided from the box bounds; raw-frame images are written with the EXIF Orientation tag losslessly set to 1 (pixels bit-identical, source never touched) and normalised by the raw size; undecidable images fail loudly. Run log `runs/prepare_ruod_r2.log` was **empty** when Tracking checked. |
| Evidence | Problem: `runs/prepare_ruod_2026-12-17.log`. Fix: **not yet verified** (no TR). |
| Verification owed | Testing: re-run of `prepare_ruod.py` must reproduce the split files byte-for-byte (SHA256 recorded in [experiments.md](experiments.md#data-ruod-split)); 008431 image/labels agree; no other image changed frame. |
| Status | ACTIVE — **implementation pending verification**. |

<a id="dec-007"></a>
### DEC-007 — Raspberry Pi deployment and the demo app are out of scope for now; ONNX-export rule kept

| Field | Value |
|---|---|
| Date | 2026-12-17 (logged by Tracking 2026-12-17) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| User's words | "Raspberry Pi deployment and the demo app are OUT OF SCOPE for now. Keep the ONNX-export rule anyway (already satisfied, keeps the option open)." |
| Decision | (1) No Raspberry Pi deployment, Pi latency measurement or Pi benchmark is part of the current scope. (2) No demo app (Streamlit / image-video demo) is built now. (3) The [DEC-004](#dec-004) rule "every version must export to ONNX (no flash-attn, FFT, deformable conv)" **stays in force**. |
| Amends | [DEC-004](#dec-004) (the "future Raspberry Pi" motivation stays, but Pi deployment is not a deliverable); PROJECT_DIRECTION gate G8 Demo and the §15 demo/Pi items (marked out of scope, history kept); the deployment part of [TGT-V4](../research/performance_targets.md#tgt-v4) is **not edited** (frozen text, [FRZ-001](targets_vs_results.md#freeze-2026-12-16)) — any Pi-specific criterion there is recorded as "out of scope per DEC-007, not evaluated" when V4 is tallied. CPU latency on this PC (EXP-008, [APR-010](approvals.md#apr-010)) is still allowed. |
| Options considered | Not recorded |
| Consequences | G8 Demo is suspended; the project can close without a demo. "Real-time on AUV / Pi" claims are excluded. ONNX export checks continue for every version ([TR-001](../test_reports/TR-001.md): 8/8 PASS). |
| Status | ACTIVE |

<a id="dec-008"></a>
### DEC-008 — Current goal: "Phase 1 complete" (code, tests and training handover ready on GitHub)

| Field | Value |
|---|---|
| Date | 2026-12-17 (logged by Tracking 2026-12-17) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| User's words | "Current goal = Phase 1 complete: all code, tests and the training handover ready on GitHub." |
| Decision — Phase 1 definition | Phase 1 is complete only when **all** hold, each with linked evidence: (1) L1–L3 pass for every version (no open BUG); (2) the ONNX export check passes for every version; (3) TGT-V0…V4 frozen ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) — together (1)–(3) are "handover-ready" per CLAUDE.md §5; (4) the handover package is complete in `handover/` plus `README_TRAINING.md` (Kaggle notebook, run/status/fetch scripts, results template, training-plan table); (5) the root `README.md` is cleaned; (6) RESEARCH_SUMMARY and the guide PDFs are updated with the latest decisions and test status; (7) everything is committed and pushed, and GitHub matches local. |
| Consequences | Tracking will not mark Phase 1 complete without evidence for each item; the Phase 1 completion report is written last. Phase 2 (external training, L4, Loop B, test evaluation) follows [DEC-004](#dec-004). |
| Status | ACTIVE (Phase 1 in progress) → **AMENDED by [DEC-011](#dec-011) 2026-12-17** (see note below) |

<a id="dec-008-amendment"></a>
**Amendment note (2026-12-17, per [DEC-011](#dec-011); the original definition above is kept unchanged as history).** The current gate is **"model build & test complete"**, which consists of: DEC-008 items **(1)–(3)** — L1–L3 pass for every version and every training config (11 configs, 1-epoch CPU smoke) with no open BUG, the resume test passes, the ONNX export check passes for every version, TGT-V0…V4 frozen — **plus (7)** everything committed and pushed with GitHub matching local. Item **(4)** (handover package) is kept as-is as an **UNTESTED DRAFT** and is not a gate item; all Kaggle-related work is paused/deferred. Items **(5)** (root README) and **(6)** (RESEARCH_SUMMARY / guide PDFs refresh) are **not gate items now**; the orchestrator keeps the root README wording accurate. The "Phase 1 complete" label in the original wording is not claimed by passing this gate.

<a id="dec-009"></a>
### DEC-009 — Tracking keeps paper-ready records and drafts the paper at the end

| Field | Value |
|---|---|
| Date | 2026-12-17 (logged by Tracking 2026-12-17) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| User's words | "The Tracking agent maintains paper-ready records throughout and drafts the paper at the end." |
| Decision | Tracking keeps `docs/paper/` up to date: [paper_ledger.md](../paper/paper_ledger.md) (notes per paper section, each claim linked to REC/DEC/EXP/TR/references.bib), [figures_tables.md](../paper/figures_tables.md) (register of figures/tables with source data/run), [methods_log.md](../paper/methods_log.md) (exact setup), [negative_results.md](../paper/negative_results.md) (everything failed or rejected, and why). At the end Tracking, with Research for related work and citations, drafts `docs/paper/draft.md` in standard paper structure using **only verified results**; **no result may appear without an EXP/TR link**. |
| Consequences | Tracking's write scope extends to `docs/paper/` (the orchestrator updates `.claude/agents/tracking.md`). |
| Status | ACTIVE. Skeleton files created and populated from existing evidence 2026-12-17. |

<a id="dec-010"></a>
### DEC-010 — Project licence: AGPL-3.0

| Field | Value |
|---|---|
| Date | 2026-12-17 (logged by Tracking 2026-12-17) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator): the root README must state "licence (AGPL-3.0)". The orchestrator relayed this as the user's licence decision. |
| Decision | AquaVision-X code is licensed under **AGPL-3.0**, compatible with the AGPL-3.0 YOLOv13 code it imports (`third_party/yolov13` @ `7328994`). |
| Resolves | [RISK-008](risks.md#risk-008) (CLOSED); HO-001 §8 Q3. |
| Consequences | Root README states AGPL-3.0 (Development). A `LICENSE` file exists at the repo root (presence checked by Tracking 2026-12-17; content not reviewed). |
| Status | ACTIVE |

<a id="dec-011"></a>
### DEC-011 — Pause all Kaggle work; focus on building and testing the model ("model build & test complete" gate)

| Field | Value |
|---|---|
| Date | 2026-12-17 (logged by Tracking 2026-12-17) |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| User's words | "PAUSE all Kaggle work. Keep the Kaggle package files as they are (draft, untested), and don't create Kaggle datasets, push kernels or use any Kaggle API. Decisions about epochs/batch, Kaggle accounts and the RUOD Kaggle dataset are DEFERRED. FOCUS: building and testing the model. 1. Testing files BUG-002 → Loop A with Development until fixed, plus a regression test. 2. Finish the L3 gate: 1-epoch CPU smoke runs for all 11 configs, the resume test, ONNX checks, and a full regression run (L1+L2+L3). 3. Any further defects → Loop A until every test passes. 4. Commit and push after the gate passes; verify GitHub matches local. 5. Tracking: write the 'model build & test complete' report, listing what is tested, what remains untested (anything needing a GPU), and the deferred decisions." |
| Decision | (a) **Kaggle work PAUSED**: no Kaggle dataset creation, no kernel push, no Kaggle API use by any agent. The files in `handover/kaggle/`, `handover/results_template/` and `README_TRAINING.md` (commit `a8a967e`) stay **as they are, labelled draft / untested**. (b) **DEFERRED decisions:** epochs/batch ([RISK-009](risks.md#risk-009)); Kaggle team accounts (names, N, split); creation of the private RUOD Kaggle dataset (who, from which archive). (c) **Current gate = "model build & test complete"**: BUG-002 fixed through Loop A with a regression test; L3 1-epoch CPU smoke for all 11 training configs; resume test; ONNX checks; full L1+L2+L3 regression; any further defect through Loop A until every test passes; then commit, push and verify GitHub == local. (d) Tracking writes the "model build & test complete" report (tested / untested incl. everything needing a GPU / deferred decisions). |
| Options considered | Not recorded as alternatives by the user. Implied alternative: continue DEC-008 as written (handover package review, Kaggle facts verification, README/RESEARCH_SUMMARY refresh as gate items) — not taken. |
| Amends | [DEC-008](#dec-008) Phase 1 definition — see the [amendment note](#dec-008-amendment) (history kept). Does **not** change [DEC-004](#dec-004) (no full training here; L4/Loop B/test evaluation deferred to an external GPU trainer), the frozen targets ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) or the Loop A cap (5 cycles per bug). |
| Not deferred (still open) | albumentations exclude/pin ([RISK-011](risks.md#risk-011), Research ruling pending); Δ-target unit question ([MSG-027](../comms/inbox/tracking.md#msg-027)). |
| Consequences | The gate can pass without the handover package being reviewed; the package must not be described as tested or ready. Kaggle-specific claims stay "VERIFY / unverified". Hardware for full training becomes "deferred" in [methods_log.md](../paper/methods_log.md). Testing's package review (MSG-030 a–f) is no longer required for the gate. Known blocker at logging time: BUG-002 (v0_baseline L3 smoke, `training/metrics_io.py:78`, see [status.md](status.md#blocked)). |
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

Still open for the user (not decided by any DEC), updated 2026-12-17: **deferred by [DEC-011](#dec-011)**: epochs and batch (orchestrator defaults 300 / 32, [RISK-009](risks.md#risk-009)), Kaggle team accounts, creation of the private RUOD Kaggle dataset. **Open, not deferred:** albumentations exclude/pin ([RISK-011](risks.md#risk-011)), Δ-target unit ([MSG-027](../comms/inbox/tracking.md#msg-027)), institutional access to the two unread leads ([RISK-007](risks.md#risk-007)), optional RISK-012 secondary analysis. (Earlier items RISK-006 and RISK-008 are closed.)

## Links

- Depends on: user instructions in chat (2026-12-16 for DEC-003 and DEC-004), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Used by (DEC-004): [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md), [CLAUDE.md](../../CLAUDE.md), [risks.md](risks.md#risk-003), [loops.md](loops.md), [status.md](status.md), [MSG-005](../comms/broadcast.md#msg-005), [THR-004](../comms/threads/THR-004.md), [RPT-002](reports/RPT-002.md)
- Depends on (DEC-005, DEC-006): user instructions in chat 2026-12-17; [MSG-022](../comms/inbox/development.md#msg-022)…[MSG-028](../comms/inbox/tracking.md#msg-028); [TR-002](../test_reports/TR-002.md); `runs/prepare_ruod_2026-12-17.log`; [architecture.md §8, §11](../architecture.md)
- Used by (DEC-005, DEC-006): [loops.md](loops.md#loop-v0-a1), [traceability.md](traceability.md), [experiments.md](experiments.md#data-ruod-split), [experiment_registry.csv](experiment_registry.csv), [status.md](status.md), [activity_log.md](activity_log.md)
- Depends on (DEC-011): user instruction in chat 2026-12-17; `runs/tests/l3/v0_baseline.log`, `runs/tests/l3/exit_codes.tsv` (BUG-002 context). Used by (DEC-011): [status.md](status.md), [risks.md](risks.md#risk-009), [loops.md](loops.md), [traceability.md](traceability.md), [activity_log.md](activity_log.md), [methods_log.md](../paper/methods_log.md), [CLAUDE.md §5](../../CLAUDE.md), [PROJECT_DIRECTION.md §1](../../PROJECT_DIRECTION.md)
- Used by: [CLAUDE.md](../../CLAUDE.md), [risks.md](risks.md), [approvals.md](approvals.md), [status.md](status.md), [activity_log.md](activity_log.md), [traceability.md](traceability.md), [tech_inventory.md](tech_inventory.md), [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md), [MSG-004](../comms/broadcast.md#msg-004), [THR-003](../comms/threads/THR-003.md), [RPT-001](reports/RPT-001.md)
