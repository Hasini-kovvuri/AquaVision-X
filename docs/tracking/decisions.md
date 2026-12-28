# Decision Log (DEC-###)

User decisions only. Issued and recorded by Tracking. A decision changes only through a later DEC that references it.

**Exception (2026-12-18, autonomous run):** the user's AUTONOMOUS RUN instruction of 2026-12-18 requires unclear choices made by agents to be logged as a DEC **marked "agent decision, needs user review"**. Such DECs are not user decisions; each says so in its title and "Decided by" field. So far: [DEC-018](#dec-018), [DEC-020](#dec-020) (list updated 2026-12-18 for RPT-004). **Update 2026-12-18 (user review):** DEC-018 was **ACCEPTED by the user** and is now a user-approved decision (history kept in its entry); DEC-020 is still awaiting the user's decision. **Update 2026-12-18 (user review):** DEC-020 was **REJECTED by the user** (history kept in its entry); the gap it described was closed by a test ([TR-007](../test_reports/TR-007.md) PASS). **No agent decision is open for review.**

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
| Amends | The remap rule of [REC-002](../research/architecture_research.md#rec-002) as implemented in [HO-002](../handoffs/HO-002_v0_v4_implementation.md) §3 (V0-AC6 "every tensor except the 6 `cv3.*.2` keys") and the [REC-003](../research/architecture_research.md#rec-003) AC-3 wording: "all but 6 keys" → **all but 51 keys** at nc = 10 (AC-3 equality with V0 still holds: 847 = 847). **Research still owes the document update** ([MSG-023](../comms/inbox/research.md#msg-023) item 3). *Closed 2026-12-18:* [architecture_research.md](../research/architecture_research.md#remap-annotation-2026-12-18) v0.3.2 (`79cf54d`) annotates REC-002 item 1 / V0-AC6 and REC-003 AC-3 with 847 of 898 loaded, 51 nc-dependent Detect `cv3` tensors skipped (17 per scale); AC texts unchanged ([MSG-052](../comms/inbox/tracking.md#msg-052) item 5). Targets ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) are **not** changed: SHA256 re-checked unchanged 2026-12-17. |
| Consequences | At nc = 10 the whole classification branch except `cv3.*.0.0` (the DWConv on ch[i]) starts from **random init** in every version (V0–V4), so cross-version comparisons stay like-for-like. **Effect on accuracy: not measured.** Closes [BUG-001](../comms/inbox/development.md#bug-001) through [LOOP-V0-A1](loops.md#loop-v0-a1). |
| Status | ACTIVE. Implemented (`6c364be`) and verified ([TR-002](../test_reports/TR-002.md)). Doc wording update by Research OPEN. **Update 2026-12-18:** doc wording update DONE (architecture_research.md v0.3.2, `79cf54d`). |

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
| Status | ACTIVE — ~~**implementation pending verification**~~. **Annotation 2026-12-18 (Tracking): verified in [TR-003](../test_reports/TR-003.md)** (DEC-006 regression tests pass within TR-003's 304; TR-003 §Data verifies the smoke sample, 160/40 train/val, 0 test names; [IF-008](status.md#if-008) closed). Original text kept above. |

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

<a id="dec-012"></a>
### DEC-012 — The guide approves option C for now; keep/drop per module is decided later by Loop B against the frozen targets

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18 07:05 IST) |
| Decided by | User (relaying the academic guide's feedback). **Pre-approved user decision** in the user's AUTONOMOUS RUN instruction of 2026-12-18 ("PRE-APPROVED DECISIONS (Tracking: log each as a DEC, then continue)"), relayed by the orchestrator |
| User's words | Autonomous-run instruction: "DEC-012: the guide approves option C for now; keep/drop per module is decided by Loop B later." Earlier guide-feedback message (same content): "The guide approved the current architecture (option C) for now; the final keep/drop decision depends on measured performance (Loop B against the frozen targets)." |
| Decision | (1) Option C (V1 Degradation Estimator + LACFM-DC, V2 DC-EP, V3 CABW as labelled replication, V4 consolidation; LBAM dropped) stays the project architecture. (2) Whether each module is **kept or dropped** is decided per module from measured validation performance in **Loop B against the frozen [TGT-V1…V4](../research/performance_targets.md)** ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)), with the user's DEC when Loop B runs out (CLAUDE.md §2). |
| Relation to earlier records | Confirms, at user level, the orchestrator's rule-based adoption of option C ([APR-007](approvals.md#apr-007), [APR-008](approvals.md#apr-008), under [DEC-003](#dec-003)). Does not change any TGT, REC, the Loop B cap (3 per version) or [DEC-004](#dec-004) (Loop B deferred until external results return). |
| Options considered | Not recorded by the user (earlier alternatives: option A controlled replication, option B revise; see [negative_results.md N-6](../paper/negative_results.md)) |
| Consequences | [RISK-001](risks.md#risk-001) framing unchanged (incremental, never "novel"); [RISK-007](risks.md#risk-007) unchanged (an unread-lead MATCH would still need a new DEC before V1/V2 training). No module is described as validated: "approved for now" is not evidence of performance. |
| Status | ACTIVE |

<a id="dec-013"></a>
### DEC-013 — Training runs on the campus GPU; the Kaggle package is a fallback draft only

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18 07:05 IST) |
| Decided by | User. **Pre-approved user decision** in the AUTONOMOUS RUN instruction of 2026-12-18 |
| User's words | Autonomous-run instruction: "DEC-013: training will run on the campus GPU; the Kaggle package is a fallback draft only." Earlier guide-feedback message: "Training will run on the campus GPU, not Kaggle. Keep the Kaggle package as a fallback draft only." |
| Decision | (1) Full training, L4 and the once-per-version test evaluation will run on a **campus GPU** machine. Its model, VRAM, CUDA/driver and PyTorch versions are **not yet known** (to be captured by `scripts/check_gpu_env.py` and the results template). (2) The Kaggle package (`handover/kaggle/`, README_TRAINING Kaggle sections, commit `a8a967e`) is a **fallback draft, untested**; Development moves Kaggle material into an appendix of a generic Linux/NVIDIA `README_TRAINING.md` (autonomous-run work queue step 3). |
| Supersedes / amends | Supersedes the **Kaggle-as-primary** assumption of the handover package ([DEC-008](#dec-008) item 4 wording, [MSG-030](../comms/inbox/tracking.md)). [DEC-011](#dec-011)'s **Kaggle pause stays in force** (no Kaggle datasets, kernel pushes or API use). Does not change [DEC-004](#dec-004) (no full training on this PC; the training machine is external to this PC). |
| Consequences | Deferred Kaggle decisions (Kaggle accounts, RUOD Kaggle dataset) lapse unless the fallback is activated by a new DEC. Kaggle-specific risks become fallback-only ([RISK-003](risks.md#risk-003) note). BUG-003/BUG-004 (Kaggle package) stay DEFERRED. Epochs/batch stay deferred until the campus GPU is known ([DEC-017](#dec-017)). |
| Status | ACTIVE |

<a id="dec-014"></a>
### DEC-014 — albumentations is EXCLUDED from every training environment

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18 07:05 IST) |
| Decided by | User. **Pre-approved user decision** in the AUTONOMOUS RUN instruction of 2026-12-18 |
| User's words | "albumentations is EXCLUDED (pin this in requirements and README_TRAINING.md)." |
| Decision | albumentations must **not** be installed in any environment that trains, evaluates or exports AquaVision-X models (this PC, campus GPU, fallback Kaggle). The augmentation recipe is the Ultralytics default **without** albumentations transforms, which is what every L3 smoke run used. Development states the exclusion in `requirements.txt` and `README_TRAINING.md` (work queue step 3); `scripts/check_gpu_env.py` may verify it. |
| Resolves | [RISK-011](risks.md#risk-011) (CLOSED by this DEC; implementation of the pin note still owed by Development); Research question [MSG-019](../comms/inbox/tracking.md#msg-019-copy) (superseded by the user's decision). |
| Consequences | Frozen protocol unchanged in effect (albumentations was never installed). Recorded in [methods_log.md](../paper/methods_log.md). |
| Status | ACTIVE |

<a id="dec-015"></a>
### DEC-015 — Δ targets are in mAP percentage points (wording fix only; values unchanged)

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18 07:05 IST) |
| Decided by | User. **Pre-approved user decision** in the AUTONOMOUS RUN instruction of 2026-12-18 |
| User's words | "Δ targets are in mAP percentage points (wording fix only; values unchanged)." |
| Decision | Every accuracy Δ in [TGT-V1…V4](../research/performance_targets.md) (e.g. "Δ mAP50:95 ≥ +0.5 vs V0") is in **mAP percentage points** (pp; +0.5 pp = +0.005 on the 0–1 scale). **No numeric value, comparison, seed rule or decision rule changes.** Answers the open question in [MSG-027](../comms/inbox/tracking.md#msg-027). |
| Effect on the freeze | Research added a dated **[unit clarification note](../research/performance_targets.md#unit-clarification-2026-12-18)** to `docs/research/performance_targets.md` (v0.2 → v0.2.1; [MSG-044](../comms/inbox/tracking.md#msg-044)). This is an **authorised wording-only edit to the frozen file**; the freeze of 2026-12-16 stands. SHA256 before (HEAD) `d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59` (git blob `b1881f7d…`); **after (working copy) `c1552efc4d254befef7f9a590dbb59fc6dca7dab0fbdc13d514d06a3009eb6f6`** (git blob `2f26b595…`, 19,307 bytes), recomputed by Tracking 2026-12-18. Word-diff check (orchestrator, re-run by Tracking): every removed token is a target value that reappears identical with " pp" appended; the only other changes are the header, the unit note and "(0–1 scale; = … points)" annotations. No number, comparison, seed rule or decision rule changed. Record: [FRZ-001-A1](targets_vs_results.md#frz-001-a1). |
| Status | ACTIVE (applied in performance_targets.md v0.2.1; not yet committed) **Update 2026-12-18 (Tracking):** v0.2.1 committed in `422bc2d` (SHA256 `c1552efc…eb6f6`); v0.2.2 (`79cf54d`) replaces "to be logged by Tracking" in the unit note with a link to this DEC, link/wording only, SHA256 `da0a42f3eca1f5459df6d7c6396ab8c991204aeab8330614fb39091d23256969` ([FRZ-001-A2](targets_vs_results.md#frz-001-a2)) |

<a id="dec-016"></a>
### DEC-016 — Clean test subset: the official test set minus the union of exact and near-duplicates of train/val, fixed before any test evaluation

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18 07:05 IST) |
| Decided by | User. **Pre-approved user decision** in the AUTONOMOUS RUN instruction of 2026-12-18 |
| User's words | "Clean test subset = official test set minus the full union of exact and near-duplicates of train/val, fixed now, before any test-split evaluation." |
| Decision | (1) Definition: **clean test subset = official RUOD test (4,200 images) minus every test image that is an exact duplicate (SHA256) OR a near-duplicate (dHash, the frozen audit setting) of any image in the AVX train or val split.** (2) It is fixed **now**, before any model is evaluated on test; the image list is produced by the leakage audit (work queue step 4) and then frozen (file + SHA256 recorded in [methods_log.md](../paper/methods_log.md)). (3) It is a **secondary analysis**: the official test split stays the primary test set and is **unchanged**. (4) No model is evaluated on test by this project in Phase 1; the external trainer runs the single per-version test evaluation (DEC-004). |
| Known inputs (not the final counts) | Near-duplicates vs official train: 887 / 4,200 (dHash ≤ 5 bits, `prepare_ruod.py` run 1, [RISK-012](risks.md#risk-012)). Exact duplicates: 349 / 4,200 test images byte-identical to a train/val image (Testing, [MSG-032](../comms/inbox/tracking.md#msg-032) item 6). **The union count, the overlap of both, annotation mismatches and the final subset size are to be filled from the step-4 audit** (not measured yet). The earlier figure "3,313" (= 4,200 − 887) is superseded and must not be quoted as the clean subset. |
| Measured counts (filled by Tracking 2026-12-18 from [TR-005](../test_reports/TR-005.md), run of record at `c5f762c`, filed in `f3bdada`; the "Known inputs" row above is kept as history) | Setting: dHash ≤ **5** of 64 bits (read from `configs/splits/split_manifest.json`, same as above; no discrepancy), exact = SHA256 of file bytes, reference = AVX train ∪ val. **Test images (of 4,200) vs train ∪ val: exact 349, near 887; exact-only 0 + near-only 538 + both 349 = union 887** (exact ⊆ near; every exact pair has dHash distance 0). By reference split: train 776 (exact 304), val 124 (exact 45); union = 763 train-only + 111 val-only + 13 both. Pairs: 405 exact (327 distinct train + 49 distinct val files), 1,520 near-not-exact. **Annotation consistency** (processed YOLO labels, greedy one-to-one IoU ≥ 0.9): exact pairs — identical 61, IoU-matched 120, box count differs 132, class mismatch 6, box mismatch 86 (**224/405 = 55.3 % inconsistent**; 184 of the 349 exact test images have no label-consistent train/val copy; raw COCO spot check confirms the differences are in RUOD's own annotations); near pairs — 0 / 171 / 614 / 48 / 687 of 1,520 (may be legitimate; not called errors). |
| Clean subset (frozen) | **3,313 images** (= 4,200 − 887), `evaluation/clean_test_subset/ruod_test_clean.txt`, **SHA256 `7ad940f5bb4bb37155d5b678acc8eaa830d4064a9da0386a726c7a1dec87de68`**. Line count, SHA256 and "every name is in `configs/splits/ruod_test.txt`" verified by the orchestrator 2026-12-18. Frozen in [methods_log.md](../paper/methods_log.md#clean-test-subset) as (2) requires. **Note:** the number 3,313 equals the earlier figure marked "superseded" above; that figure was an **assumption** (overlap of exact and near unknown); it is now **measured** (exact ⊆ near, so union = 887). |
| Relation | Mitigation for [RISK-012](risks.md#risk-012). Does not change the official split ([DEC-003](#dec-003) split) or any TGT. |
| Status | ACTIVE (counts filled in from [TR-005](../test_reports/TR-005.md); clean list frozen by SHA256) |

<a id="dec-017"></a>
### DEC-017 — Epochs and batch size: DEFERRED until the campus GPU is known

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18 07:05 IST) |
| Decided by | User. **Pre-approved user decision** in the AUTONOMOUS RUN instruction of 2026-12-18 |
| User's words | "Epochs/batch size: DEFERRED until the campus GPU is known." |
| Decision | Epochs and batch size stay undecided (orchestrator defaults 300 / 32 remain placeholders, not fixed values) until the campus GPU's model and VRAM are known. When decided, it is **one DEC applied to all versions equally**, before V0 seed 0 ([RISK-009](risks.md#risk-009) mitigation). |
| Amends | Replaces the [DEC-011](#dec-011) deferral reason ("until Kaggle work resumes") with "until the campus GPU is known" ([DEC-013](#dec-013)). |
| Status | RESOLVED 2026-12-28 by [DEC-024](#dec-024): 100 epochs, batch 32 |

<a id="dec-018"></a>
### DEC-018 — ONNX parity rule for trained checkpoints and REC-006 V4-AC2 — **ACCEPTED by the user 2026-12-18** (originally an agent decision, needs user review)

*History: logged 2026-12-18 07:05 IST as "agent decision, needs user review"; the fields below are kept as logged, except Status. User acceptance is recorded in the last two rows.*

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18 07:05 IST) |
| Decided by | **Agent decision (orchestrator), needs user review.** Made under the AUTONOMOUS RUN rule: "Anything else that's unclear: make the most reasonable choice, log it as a DEC marked 'agent decision, needs user review', and keep going." **Not a user decision.** |
| Trigger | [BUG-008](../comms/inbox/development.md#bug-008) ([MSG-041](../comms/inbox/tracking.md#msg-041-copy)): at gate commit `56b5952` every one of the 11 trained smoke checkpoints FAILED `export_onnx.py` parity (max abs diff 0.00302–0.00568 on pixel-scale box channels vs the 1e-3 absolute limit; class scores ≤ 1.3e-7). Research ruling [MSG-043](../comms/inbox/tracking.md#msg-043-copy): verdict (b), one DEC needed. |
| Decision | (1) **Reference = the BN-fused PyTorch model** (what the Ultralytics exporter actually exports, `exporter.py:312-317`). Per Research this is a clarification that needs **no DEC** (MSG-043 part (a)); recorded here for completeness. (2) **Tolerance for trained checkpoints and REC-006 V4-AC2 = element-wise `allclose(rtol=1e-3, atol=1e-5)` on the raw Detect output**: pass iff \|ORT − fused\| ≤ 1e-5 + 1e-3·\|fused\| for every element (MSG-043 option 1). Source: the PyTorch ONNX-export tutorial convention (`np.testing.assert_allclose(..., rtol=1e-03, atol=1e-05)`, verified by Research 2026-12-18). (3) **Unchanged:** the YAML-graph checks V0-AC4 and AC-8 (and REC-004 by reference) keep **1e-3 absolute** (already met 8/8); **V4-AC3** (ORT val mAP50:95 within 0.1 of PyTorch) stays as the functional backstop. |
| Disclosure | **The rule was chosen after the 1e-3 absolute check failed on trained checkpoints.** It is an external convention, not fitted to the observed numbers, but it is a post-hoc choice and is reported as such ([negative_results.md N-12](../paper/negative_results.md)). Whether trained checkpoints pass under it is **not measured** yet (FIX-008 + Testing re-run pending). |
| Options not taken | Option 2: divide box channels by imgsz, then 1e-3 absolute (loose for small boxes). Option 3: keep 1e-3 absolute; trained parity becomes informational only and fidelity rests on V4-AC3 alone. |
| Scope | **Amends an accepted acceptance check (REC-006 V4-AC2, accepted with the RECs under [APR-008](approvals.md#apr-008)), not a TGT.** No frozen target changes ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)). Implemented by Development as `PT_PARITY_RULE` in `scripts/export_onnx.py` (FIX-008); README_TRAINING §G6 follows. |
| Review | **Needs user review.** If the user rejects it, the alternatives above apply and BUG-008 reopens under the chosen rule. Listed in [status.md](status.md#awaiting-user) and in the final Phase 1 report. |
| Status | **ACCEPTED by the user 2026-12-18 — ACTIVE (user-approved).** *(Was: "ACTIVE — agent decision, needs user review", 2026-12-18 07:05 → user review 2026-12-18.)* |
| Status note (Tracking, 2026-12-18, appended; content above unchanged) | **Measured since logging:** implemented in FIX-008 (`bac7448` part 1, `5bf1070` part 2). [TR-003](../test_reports/TR-003.md) at gate commit `95fdb01`: **11/11 trained checkpoints PASS** under this rule with 0 violating elements (box max_abs 2.99e-3 – 4.70e-3 px, max_rel ≤ 8.2e-5; cls max_abs ≤ 1.35e-7). Discrimination test: a ×1.01 scale of one Detect box-branch weight and a 0↔16 channel swap **FAIL under both rules** on all 11 checkpoints (≈10,400–10,900 violating elements under this rule; box shift 0.61–0.71 px and up to ≈91 px). BUG-008 is CLOSED **conditional on the user's review of this DEC**; if rejected, only `PT_PARITY_RULE` changes and Testing re-runs `tests/l3/run_onnx_all.sh` and the discrimination check. ~~**User review still pending.**~~ *(Superseded 2026-12-18: the user ACCEPTED this DEC, see the [User review](#dec-018-accepted) row below; BUG-008 is closed unconditionally. Annotation added by Tracking 2026-12-18 so this note no longer contradicts the Status row; the original text is kept struck through.)* |
| <a id="dec-018-accepted"></a>User review (2026-12-18) | **ACCEPTED by the user.** User's words (relayed by the orchestrator): "Decisions: DEC-018 ACCEPTED (Tracking: log it, close BUG-008)." The decision is no longer an agent decision awaiting review; it is now a user-approved decision. |
| Effect of acceptance (Tracking, 2026-12-18) | (1) The trained-checkpoint ONNX parity rule — element-wise `allclose(rtol=1e-3, atol=1e-5)` on the raw Detect output against the **BN-fused** PyTorch model — is **user-approved**. (2) **REC-006 V4-AC2 is amended accordingly** (trained checkpoints: this rule instead of 1e-3 absolute); the YAML-graph checks V0-AC4 / AC-8 keep 1e-3 absolute; V4-AC3 unchanged. Research is asked to replace the "pending a user DEC" wording in [architecture_research.md](../research/architecture_research.md) REC-006 ([MSG-056](../comms/broadcast.md#msg-056)). (3) **[BUG-008](../comms/inbox/development.md#bug-008) is CLOSED unconditionally** (the "conditional on review" qualifier in [TR-003](../test_reports/TR-003.md) is discharged; no re-run needed, since the rule tested in TR-003 is the accepted rule). (4) No code, config, target, split or metric change; no file under `models/`, `training/` or `configs/` is touched, so [DEC-019](#dec-019) Case A is unaffected. (5) The disclosure above stays: the rule was chosen after the absolute check failed ([N-12](../paper/negative_results.md#n-12)); user acceptance does not remove that disclosure. |

<a id="dec-019"></a>
### DEC-019 — L3 policy for future runs: "quick smoke" by default; full 11-config L3 once, at the end (agent workflow)

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18; system clock 04:3x IST, see [IF-001](status.md#if-001)) |
| Decided by | **User** (agent-workflow decision). Relayed by the orchestrator; the user's words are quoted below |
| User's words (decision) | "For all FUTURE L3 runs (don't stop the current gate): Use a 'quick smoke' mode: 32 images, input size 320, a few iterations instead of a full epoch. Run the full 11-config L3 only once, as the final gate before the Phase 1 report. For bug-fix reruns, run quick smoke on only the affected configs." |
| User's words (refinement, same day) | "if no file under models/, training/ or configs/ changes after TR-003, then step 6 (final regression) = L1 + L2 + quick smoke only, and TR-003's full L3 counts as the final full L3. If any of those files DO change, run the full 11-config L3 once at step 6. Record which case applied in the final report." |
| Decision | (1) **Quick smoke** = the default L3 mode for every L3 run after [TR-003](../test_reports/TR-003.md): 32 images, imgsz 320, a few iterations instead of a full epoch, CPU. (2) **Loop A bug-fix reruns:** quick smoke on **only the configs the bug affects** (plus L1 + L2 as before). This narrows the CLAUDE.md §2 Loop A rule "re-run ALL of L1–L3" for the L3 part only. (3) **Full 11-config L3** runs **once**, as the final gate before the Phase 1 report (autonomous-run step 6), subject to the case rule (4). (4) **Step-6 case rule**, baseline = TR-003 (gate commit `95fdb01`, filed in `364d6b4`): **Case A** — no file under `models/`, `training/` or `configs/` changed after TR-003 → step 6 = L1 + L2 + quick smoke only, and **TR-003's full L3 counts as the final full L3**. **Case B** — any such file changed → step 6 runs the full 11-config L3 once. **The final report must state which case applied**, with the `git diff --name-only 364d6b4..<final commit> -- models training configs` evidence. |
| Not changed | The **current gate's** TR-003 run (completed before this DEC; not stopped). The L3 definition in CLAUDE.md §2 (CPU smoke on ≤ 200 RUOD train/val images; 32 is within that). The resume test and ONNX checks (not addressed by the user; unchanged). Test-split rule: smoke samples use train/val only. No split, metric, target or model change. |
| Implementation note (**orchestrator's choice, not the user's words**) | Quick smoke uses a **32-image sample built by `scripts/make_sample.py` from train/val** (no test images, no split change), run through the **existing `training/train.py --smoke --data <sample yaml>` path**, so `training/` is not touched. With `--smoke` (1 epoch at imgsz 320, batch 4) a 32-image sample gives a few iterations per run (exact train/val counts and the output directory to be fixed in work-queue step 3). **Tracking caution:** `make_sample.py` writes to `data/processed/ruod_sample/` by default; the quick-smoke sample should use a separate `--out` so the 200-image sample used by TR-003 is not overwritten. |
| Consequences | Faster Loop A cycles; lower L3 coverage per cycle (accepted risk [RISK-014](risks.md#risk-014)). Recorded in [methods_log.md](../paper/methods_log.md#testing-protocol). Announced to all agents in [MSG-048](../comms/broadcast.md#msg-048). Tracking checks the case rule at step 6 and records it in `FINAL_PHASE1_REPORT.md`. **Case status at logging:** no file under `models/`, `training/` or `configs/` has changed between `95fdb01` and `364d6b4` (checked by Tracking with `git diff --name-only`); Case A holds so far. |
| Status | ACTIVE |
| Status note (Tracking, 2026-12-18, appended; content above unchanged) | **Step 6 applied Case A.** `git diff --name-only 95fdb01 HEAD -- models training configs` was empty at `aa8002a`, `e7f2a29` (Testing) and `a23878d` (Tracking). Final regression = L1 + L2 + quick smoke on all 11 configs, [TR-006](../test_reports/TR-006.md) PASS; [TR-003](../test_reports/TR-003.md)'s full 11-config L3 is the final full L3. Stated in [RPT-004](reports/FINAL_PHASE1_REPORT.md#dec-019-case). |

<a id="dec-020"></a>
<a id="dec-020-rejected"></a>
### DEC-020 — RISK-013 (CABW warm-up never reached in smoke) accepted as a documented limitation — **REJECTED by the user 2026-12-18** (originally an agent decision, needs user review)

*History: logged 2026-12-18 as "agent decision, needs user review"; the fields below are kept as logged, except Status. The user's rejection and its outcome are recorded in the last three rows.*

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18) |
| Decided by | **Agent decision (orchestrator), needs user review.** Made under the AUTONOMOUS RUN rule of 2026-12-18 ("make the most reasonable choice, log it as a DEC marked 'agent decision, needs user review', and keep going"). **Not a user decision.** |
| Trigger | [RISK-013](risks.md#risk-013): CABW's `warmup_epochs: 3` keeps every class weight at 1.0 in epochs 0–2, so no smoke run (full L3 in [TR-003](../test_reports/TR-003.md), or quick smoke under [DEC-019](#dec-019)) exercises class weights ≠ 1; v2_dcep, v3_cabw and v4_final smoke checkpoints are identical. |
| Decision | **Accept as a documented limitation** (RISK-013 option (c)), mitigated by a check on the GPU machine (option (b)). No code or config change. |
| Rationale | (1) **L1 unit tests already cover post-warm-up CABW behaviour:** `tests/test_cabw.py` uses `warmup_epochs=0` and tests weight bounds, the box/DFL-only effect (`test_after_warmup_only_box_and_dfl_change`), EMA and first-observation init, state save/restore round-trip and log writing (verified by Tracking: `warmup_epochs=0` at lines 74, 124, 159–177, 192, 223). (2) Only the **end-to-end trainer path after epoch 3** is untested, and it needs at least 4 epochs. (3) RISK-013 option (a), a warm-up override for a CPU check, would change `configs/` or `training/` and therefore trigger [DEC-019](#dec-019) **Case B** (full 11-config L3 at step 6). |
| Mitigation | [README_TRAINING.md §G4.2 item 3](../../README_TRAINING.md) (Development, `c07e0d9`): after the first V3 run (`configs/train/v3_cabw.yaml`) has finished epoch 3, the trainer checks `cabw_log.csv` for **non-unit class weights** and **stops and reports** if they are all 1. |
| Options not taken | (a) CPU check with `warmup_epochs` overridden to 0 through a test-only path (triggers DEC-019 Case B). (b) alone as a separate GPU pre-flight of ≥ 4 epochs before the full runs (folded into the first V3 run instead). |
| Consequences | RISK-013 stays OPEN as an accepted limitation until the first V3 GPU run ([risks.md](risks.md#risk-013)). No AquaVision-X claim about CABW's training effect can be made from smoke tests ([paper_ledger.md L-10](../paper/paper_ledger.md#limitations), [negative_results.md](../paper/negative_results.md)). DEC-019 Case A is preserved. No target, split, metric or model change. |
| Review | **Needs user review.** If the user rejects it, option (a) applies: Development adds a test-only warm-up override, Testing runs it, and step 6 becomes Case B. Listed in [status.md](status.md#awaiting-user) and [RESUME_HERE.md](RESUME_HERE.md), and in the final Phase 1 report. |
| Status | **REJECTED by the user 2026-12-18 — SUPERSEDED by the end-to-end test [TR-007](../test_reports/TR-007.md) (PASS).** *(Was: "ACTIVE — agent decision, needs user review", 2026-12-18.)* |
| User review (2026-12-18) | **REJECTED by the user** as a limitation, "fix now". User's words (relayed by the orchestrator): "DEC-020: REJECTED as a limitation. Fix now, as you recommended: Add a test that runs V3's config with CABW warm-up = 0 for one quick-smoke epoch, and asserts that the class weights in cabw_log.csv move away from 1.0 (and that V0–V2 have no CABW log at all). Do the same for V4, since it includes CABW. If the config-file route doesn't work as described, stop and tell me before changing training/. If the test exposes a real bug: Loop A fix → full 11-config L3 → new TR. Update FINAL_PHASE1_REPORT (and the PDF) with the outcome. Commit and push." |
| Outcome (Tracking, 2026-12-18) | (1) **Route:** the config-file route worked as described; no change to `models/`, `training/` or `configs/` was needed, so the user's "stop and tell me before changing training/" condition did not arise. `tests/test_cabw_e2e.py` (Testing, `e8b0c1b`, committed before any run; opt-in `l3` marker / `--run-l3` in `tests/conftest.py`) writes temporary config copies outside the repo with `cabw.warmup_epochs: 0` and runs `training/train.py --smoke` on the DEC-019 quick sample. (2) **[TR-007](../test_reports/TR-007.md) PASS** (filed `2c70be4`): e2e 7/7, exit 0, 426 s. V3 and V4 at warm-up 0: all **10/10 class weights ≠ 1** (min 0.5, max 1.5; V3 and V4 logs byte-identical because the provisional V4 model YAML is a comment-only copy of V2's); unchanged V3 (warm-up 3): all 1.0; V0/V1/V2 run: no `cabw_log.csv`, no `cabw_state.pt`, no attach line. Not run with warm-up 0: the two V4 leave-one-out configs. L1 198 + L2 179 = 377 passed, 6 skipped (opt-in e2e), exit 0. (3) **No bug** (BUG-009 not used): no Loop A, no full 11-config L3 rerun. (4) **DEC-019 Case A still holds** (`git diff --name-only 95fdb01 HEAD -- models training configs` empty, re-checked by Tracking at `637d3df`); the "Review" row's prediction ("step 6 becomes Case B") did not come true because no code or config file changed. (5) **The end-to-end gap is closed**; [RISK-013](risks.md#risk-013) is reduced to CABW's untested accuracy effect (needs L4). README_TRAINING §G4.2 item 3 stays as a run-time confirmation on the first V3 GPU run. Records: [N-17](../paper/negative_results.md#n-17), [L-10](../paper/paper_ledger.md#l-10), [methods_log](../paper/methods_log.md#testing-protocol), [RPT-004 Addenda](reports/FINAL_PHASE1_REPORT.md#addendum) |

<a id="dec-021"></a>
### DEC-021 — `.claude/settings.json` WSL allow-rules: APPROVED by the user (user-added)

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18) |
| Decided by | **User.** User's words (relayed by the orchestrator): "settings.json WSL rule: APPROVED by me (I added it myself). Log it as a DEC." |
| Trigger | Pending item since 2026-12-17: the orchestrator's attempt to add `wsl` to the Claude Code allow-list was blocked by the auto-mode classifier as an agent editing its own permissions ([ACT-061](activity_log.md); [tech_inventory.md](tech_inventory.md); [RISK-006](risks.md#risk-006) residual; [status.md](status.md#blocked); [RPT-004 §8.2](reports/FINAL_PHASE1_REPORT.md)). |
| Decision | The WSL allow-rules in the tracked `.claude/settings.json` are **approved by the user**. Verified by Tracking (read-only, 2026-12-18): the `permissions.allow` list contains `"Bash(wsl)"`, `"Bash(wsl *)"`, `"PowerShell(wsl)"`, `"PowerShell(wsl *)"`; per `git log -S` the entries are in the tracked file since commit `af5f682` (2026-12-17). The user states they added them themselves. |
| Scope | Permission configuration only. **No agent edited `.claude/settings.json`** for this DEC (no agent may change its own permissions; this DEC records the user's approval, it does not authorise agents to edit the file). No code, config, target, split or metric change. |
| Consequences | The pending "`wsl` allow-list" item is **closed** in [status.md](status.md), [RESUME_HERE.md](RESUME_HERE.md), [risks.md](risks.md#risk-006) (RISK-006 residual), [tech_inventory.md](tech_inventory.md) and [RPT-004](reports/FINAL_PHASE1_REPORT.md). Command execution rules are unchanged: agents still run Python only via `bash scripts/wsl.sh …` (CLAUDE.md §8, FIX-006). |
| Status | ACTIVE (user decision) |

<a id="dec-022"></a>
### DEC-022 — Version gating of V2+ code ([MSG-017](../comms/inbox/tracking.md#msg-017) §3): V2+ code is provisional until V1 results; each version's targets are frozen before its own training

| Field | Value |
|---|---|
| Date | 2026-12-18 (logged by Tracking 2026-12-18) |
| Decided by | **User.** User's words (relayed by the orchestrator): "MSG-017 §3: answered. V2+ code is provisional until V1 results; each version's targets are frozen before its own training (already true). Log it and close." |
| Trigger | [MSG-017](../comms/inbox/tracking.md#msg-017) §3 (Development, 2026-12-17): conflict between [MSG-012](../comms/inbox/development.md#msg-012) / [APR-008](approvals.md#apr-008) ("V2 code only after V1 closes") and the orchestrator's request to write V0–V4 code at once; Development wrote V2+ code with its train configs GATED (run order V0 → V1 → V1-u) and asked which instruction governs. Listed as open in [status.md](status.md) and [RPT-004 §8.2 item 5](reports/FINAL_PHASE1_REPORT.md). |
| Decision | (1) **V2+ code (V2, V2-u, V2c, V2c-u, V3, V4 and its leave-one-out configs) is provisional until V1 results exist**: it stays in the repository, tested as now, but may be revised or dropped according to the V1 close decision and later close decisions ([DEC-012](#dec-012): keep/drop per module by Loop B). (2) **Each version's targets are frozen before its own training.** The user notes this is already true: TGT-V0…TGT-V4 were frozen on 2026-12-16 ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)), before any training, and no training has run. |
| Effect on records | Resolves the MSG-017 §3 conflict: the version gates apply to **training and close**, not to writing code; V2+ code written early is provisional. The APR-008 sentence "V2 code only after V1 closes" is read as superseded by this DEC for code writing (APR-008 text left unchanged; history kept). No change to the training run order (V0, V1, V1-u first; later waves only after each close decision, README_TRAINING §P). |
| Scope | No code, config, target, split or metric change. Frozen targets unchanged (watch SHA256 `da0a42f3…69`, [IF-015](status.md#if-015)). DEC-019 Case A unaffected. |
| Status | ACTIVE (user decision). [MSG-017](../comms/inbox/tracking.md#msg-017) CLOSED. |

<a id="applications"></a>
## Applications of standing rules (not new decisions)

These are records of the orchestrator applying an existing DEC's rule. They are **not** user decisions and do not get DEC numbers. Details: [approvals.md](approvals.md#apr-007).

| Date | Rule applied | Application | Record |
|---|---|---|---|
| 2026-12-16 | [DEC-003](#dec-003) direction rule | Option C adopted (no verified MATCH; closest UADet PARTIAL; framed as incremental). LBAM dropped | [APR-007](approvals.md#apr-007) |
| 2026-12-16 | [DEC-003](#dec-003) rule; [DEC-004](#dec-004) step 2 | REC-002…REC-006 accepted for implementation; PROJECT_DIRECTION §8/§9/§11 updated to the option-C version map | [APR-008](approvals.md#apr-008) |
| 2026-12-16 | [DEC-004](#dec-004) ("freeze the targets before handover"); [DEC-003](#dec-003) | TGT-V0…TGT-V4 frozen; SHA256 recorded | [APR-009](approvals.md#apr-009), [FRZ-001](targets_vs_results.md#freeze-2026-12-16) |
| 2026-12-16 | [DEC-004](#dec-004) (forbids only full training here) | Inference-only ONNX export and CPU benchmarking on this PC allowed | [APR-010](approvals.md#apr-010) |

Still open for the user (not decided by any DEC), updated 2026-12-18 07:05 IST: **resolved since 2026-12-17:** albumentations ([DEC-014](#dec-014)), Δ-target unit ([DEC-015](#dec-015)), the RISK-012 secondary analysis ([DEC-016](#dec-016)). **Deferred:** epochs and batch until the campus GPU is known ([DEC-017](#dec-017)); Kaggle accounts and the RUOD Kaggle dataset lapse with Kaggle as fallback only ([DEC-013](#dec-013)). **Open:** institutional access to the two unread leads ([RISK-007](risks.md#risk-007)). ~~**For user review:** agent decision [DEC-018](#dec-018) (ONNX parity rule for trained checkpoints; BUG-008's closure in TR-003 depends on it).~~ **Resolved 2026-12-18: DEC-018 ACCEPTED by the user; BUG-008 closed unconditionally.** **Added 2026-12-18:** L3 quick-smoke policy decided by the user ([DEC-019](#dec-019)). **Added 2026-12-18 (step 4):** DEC-016 counts filled in from [TR-005](../test_reports/TR-005.md); agent decision [DEC-020](#dec-020) (RISK-013 handling) ~~for user review~~ **— resolved 2026-12-18: REJECTED by the user; gap closed by [TR-007](../test_reports/TR-007.md) PASS. No agent decision is open for review.** **Resolved 2026-12-18 (user, DEC-021/DEC-022):** the `.claude/settings.json` WSL allow-rules are approved by the user ([DEC-021](#dec-021)); the MSG-017 §3 version-gating question is answered ([DEC-022](#dec-022)). *(Previous text, 2026-12-17: albumentations, Δ unit, RISK-012 analysis open; epochs/batch, Kaggle accounts and RUOD Kaggle dataset deferred by DEC-011; RISK-006 and RISK-008 closed.)*

<a id="dec-023"></a>
### DEC-023 — GPU phase on the college DGX server: working rules
| Field | Value |
|---|---|
| Date | 2026-12-28 |
| Decided by | User |
| User's words | "max ~40 GB GPU memory, ask me before full training, deleting data or pushing." |
| Decision | Setup, tests and short trials run on the college DGX server (one shared NVIDIA B200) within these limits. Rules in [CLAUDE.md §8 "GPU server"](../../CLAUDE.md). |
| Environment (technical choice, not a user quote) | Install Profile B (torch 2.7.1+cu128) for **every** run, because torch 2.2.2 has no kernels for the B200 (sm_100). |
| Not decided here | Epochs and batch size: [DEC-017](#dec-017) stays deferred. Recommendation from [TR-010](../test_reports/TR-010.md#trials): 300 epochs, batch 32, for all versions. |
| Status | ACTIVE |

<a id="dec-024"></a>
### DEC-024 — Minimal training plan on the GPU server; epochs 100, batch 32 (logged BEFORE any protocol training)
| Field | Value |
|---|---|
| Date | 2026-12-28 |
| Decided by | User (plan, full training pre-approved); epoch value chosen by the orchestrator under the user's rule |
| User's words | "full training is PRE-APPROVED by me for the plan below"; "100–150 epochs, chosen so one run takes about 2 hours or less; the batch that fits within ~40 GB. Same settings for ALL runs."; "Frozen targets unchanged. Single-seed results are 'indicative'. Main claim: V4 vs V0, 3 seeds." |
| Epochs / batch | **100 / 32** for all runs (`configs/train/common.yaml`). [TR-010](../test_reports/TR-010.md#trials): about 75 s per epoch, so 100 epochs is about 2.1 h for a run on its own; longer values exceed 2 h. Batch 64 was not faster per epoch and would prevent three parallel runs. Resolves [DEC-017](#dec-017). |
| Wave 1 | V0 seeds 0, 1, 2; V1 seed 0; V2 seed 0 |
| Wave 2 | V4 (modules that met their targets) seeds 0, 1, 2; V4 with the degradation input zeroed (`cond: False`, the `-u` configs), seed 0 |
| Execution | `scripts/run_queue.py`, at most 3 runs at once, about 40 GB in total, validation split only. **No test-split evaluation.** |
| Frozen targets | Unchanged ([performance_targets.md](../research/performance_targets.md)). |
| L3 | Quick smoke after the `configs/` change, as the user instructed for today, instead of DEC-019 Case B's full L3. Only the epoch count changed in the recipe. |
| Status | ACTIVE |

**Module selection rule, fixed before training (agent decision, needs user review).** `last.pt`, mAP@0.50:0.95, validation:
- LACFM-DC (V1): Δ = V1 seed 0 − mean of V0 seeds 0–2. Kept if Δ ≥ +0.5 pp, Δ > V0's seed std, and the TGT-V1 cost limits hold.
- DC-EP (V2 contains LACFM-DC + DC-EP): Δ = V2 seed 0 − V1 seed 0. Kept if Δ ≥ +0.3 pp, Δ > V0's seed std (the only std available), and the TGT-V2 cost limits hold.
- The paired seed-0 differences are reported next to these.
- V4 = V0 + DE + the kept modules. If no module is kept, V4 is undefined: Wave 2 waits for the user (CLAUDE.md §2, Loop B).
- CABW (V3) is not trained in this plan, so it cannot have met TGT-V3 and is **not** part of V4.

**Limits to state with every result**
- With one seed, TGT-V1 and TGT-V2 (3-seed rules) cannot be declared MET or NOT MET. Their outcome is "indicative" only. The V1-u / V2-u claim tests (Part B) are not run at 3 seeds.
- The TGT-V0 band assumes ≥ 200 epochs; a baseline below it at 100 epochs may be under-training, not a fault. The band is not changed.
- V4 is chosen using validation results and then compared on the same validation split, so V4 vs V0 is optimistic for the seed used in the choice. If V4 equals the V1 or V2 graph, its seed-0 run is the same configuration as the Wave 1 run; seeds 1 and 2 are unaffected by the choice and are also reported separately.

<a id="dec-024-cost"></a>
**Cost check, measured 2026-12-28 about 13:55 IST, during epochs 1–5 of Wave 1 and before any final result** (random-weight ONNX graphs; costs do not depend on training). Limits are from the frozen targets.

| Comparison | Params | GFLOPs | ONNX size | CPU median latency (two repeats) |
|---|---|---|---|---|
| V1 vs V0 | +5.9% (limit 8) | +8.5% (limit 10) | +5.9% (limit 8) | **+18.1%, +18.2% (limit 15): exceeded** |
| V2 vs V1 | +0.8% (limit 2) | +1.6% (limit 4) | +1.0% (limit 2) | about +2.5%, +3.0% (limit 8) |
| V2 vs V0 (TGT-V4 limits) | — | — | +6.9% (limit 10) | +21.0%, +21.7% (limit 25) |

- Latency: `scripts/benchmark_paired.py` on the server's Xeon 8570, 4 fixed cores, models interleaved. Separate `scripts/benchmark.py` runs were unusable on the loaded server (V2 measured faster than V1, which it contains). Raw: `runs/bench/`.
- The frozen rule names the development PC (laptop) as the latency device, so this server value is **not** the official one.
- **Official laptop value, 2026-12-28 ([TR-012](../test_reports/TR-012.md)): +16.8% and +16.5%, limit +15%: MISSED.** The limit is unchanged. By the selection rule above, LACFM-DC as designed is excluded from V4 whatever its accuracy. User instruction: when V1's accuracy result is in, start Loop B for V1 and present the options (lighter variant or drop) with trade-offs; **the user decides**. Wave 2 waits for that decision.

<a id="dec-025"></a>
### DEC-025 — Speed up Wave 1: GPU cap ~55 GB, V0 seeds 1 and 2 in parallel
| Field | Value |
|---|---|
| Date | 2026-12-28, 15:30 IST |
| Decided by | User |
| User's words | "Raise our GPU memory cap from ~40 GB to ~55 GB, as long as other users still have room"; "Start V0 seeds 1 and 2 NOW, in parallel with the current runs, using identical settings"; "Don't restart or change the 3 running runs." |
| Changes | Amends the memory limit of [DEC-023](#dec-023) and [DEC-024](#dec-024), and the 3-run limit of DEC-024. Recipe, targets and selection rule unchanged. |
| Before the start (15:27) | 48,387 MiB free on the GPU; our three runs used 31,478 MiB. |
| Memory guard | The new runs have a PyTorch cap of 10.5 GB each instead of 12.4 GB. This is not a training setting; the V0 trial's peak need was 9.4 GB ([TR-010](../test_reports/TR-010.md#trials)). |
| Bottleneck check (15:27) | **Not data loading:** the loader workers used 7–8% of a core each and were asleep in over 90% of samples. GPU use was 95%, shared with other users, and each run's main thread kept one core fully busy. More workers or image caching would not help, so **no data-loading change was made** and all runs keep identical settings. |
| Fairness | Same recipe, code and data order rule for every run. Running more jobs at once changes speed, not the training computation. Wall-clock times of these runs must not be used as a cost comparison. |
| Status | ACTIVE |

## Links

- Depends on (DEC-021, DEC-022, 2026-12-18): the user's message relayed by the orchestrator ("settings.json WSL rule: APPROVED by me (I added it myself). Log it as a DEC." / "MSG-017 §3: answered. …"); `.claude/settings.json` (read-only check; entries since `af5f682`); [MSG-017](../comms/inbox/tracking.md#msg-017); [APR-008](approvals.md#apr-008); [FRZ-001](targets_vs_results.md#freeze-2026-12-16). Used by: [status.md](status.md), [RESUME_HERE.md](RESUME_HERE.md), [risks.md](risks.md#risk-006), [tech_inventory.md](tech_inventory.md), [traceability.md](traceability.md), [RPT-004](reports/FINAL_PHASE1_REPORT.md), [comms_index.md](comms_index.md), [MSG-063](../comms/broadcast.md#msg-063)
- Depends on (DEC-016 counts, DEC-020): [TR-005](../test_reports/TR-005.md), [MSG-051](../comms/inbox/tracking.md#msg-051), `evaluation/leakage_audit.py`, `evaluation/clean_test_subset/ruod_test_clean.txt`, [RISK-013](risks.md#risk-013), `tests/test_cabw.py`, [README_TRAINING.md §G4.2](../../README_TRAINING.md), [MSG-049](../comms/inbox/tracking.md#msg-049-copy). Used by: [risks.md](risks.md#risk-012), [status.md](status.md), [RESUME_HERE.md](RESUME_HERE.md), [methods_log.md](../paper/methods_log.md#clean-test-subset), [paper_ledger.md](../paper/paper_ledger.md), [traceability.md](traceability.md)
- Depends on (DEC-019): the user's L3 instruction and its refinement of 2026-12-18 (relayed by the orchestrator); [TR-003](../test_reports/TR-003.md); `scripts/make_sample.py`; `training/train.py` (`--smoke --data`). Used by (DEC-019): [status.md](status.md), [risks.md](risks.md#risk-014), [loops.md](loops.md), [traceability.md](traceability.md), [RESUME_HERE.md](RESUME_HERE.md), [methods_log.md](../paper/methods_log.md#testing-protocol), [MSG-048](../comms/broadcast.md#msg-048), the future `FINAL_PHASE1_REPORT.md`
- Depends on (DEC-020 user rejection and outcome, 2026-12-18): the user's DEC-020 message (relayed by the orchestrator); [TR-007](../test_reports/TR-007.md), `tests/test_cabw_e2e.py` (`e8b0c1b`), [MSG-057](../comms/inbox/tracking.md#msg-057), [MSG-058](../comms/inbox/tracking.md#msg-058), [MSG-059](../comms/inbox/tracking.md#msg-059). Used by: [risks.md](risks.md#risk-013), [loops.md](loops.md), [traceability.md](traceability.md), [status.md](status.md), [paper records](../paper/negative_results.md#n-17), [RPT-004 Addenda](reports/FINAL_PHASE1_REPORT.md#addendum), [RESUME_HERE.md](RESUME_HERE.md), [MSG-060](../comms/broadcast.md#msg-060)
- Depends on (DEC-018 user acceptance, 2026-12-18): the user's message "Decisions: DEC-018 ACCEPTED (Tracking: log it, close BUG-008)" (relayed by the orchestrator). Used by: [loops.md](loops.md#loop-v0-a5), [traceability.md](traceability.md), [status.md](status.md), [risks.md](risks.md), [methods_log.md](../paper/methods_log.md#onnx-parity), [paper_ledger.md](../paper/paper_ledger.md), [negative_results.md](../paper/negative_results.md#n-12), [RPT-004 addendum](reports/FINAL_PHASE1_REPORT.md), [RESUME_HERE.md](RESUME_HERE.md), [MSG-056](../comms/broadcast.md#msg-056)
- Depends on (DEC-018 status note): [TR-003](../test_reports/TR-003.md), [MSG-045](../comms/inbox/tracking.md#fix-008-p1-copy), [MSG-046](../comms/inbox/tracking.md#fix-008-copy), [MSG-047](../comms/inbox/tracking.md#msg-047-copy)
- Depends on (DEC-012…DEC-018): the user's AUTONOMOUS RUN instruction of 2026-12-18 (pre-approved decisions) and the guide-feedback message; [MSG-027](../comms/inbox/tracking.md#msg-027), [MSG-032](../comms/inbox/tracking.md#msg-032), [MSG-041](../comms/inbox/tracking.md#msg-041-copy), [MSG-043](../comms/inbox/tracking.md#msg-043-copy). Used by (DEC-012…DEC-018): [status.md](status.md), [risks.md](risks.md), [loops.md](loops.md), [traceability.md](traceability.md), [targets_vs_results.md](targets_vs_results.md#frz-001-a1), [tech_inventory.md](tech_inventory.md), [methods_log.md](../paper/methods_log.md), [negative_results.md](../paper/negative_results.md)

- Depends on: user instructions in chat (2026-12-16 for DEC-003 and DEC-004), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Used by (DEC-004): [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md), [CLAUDE.md](../../CLAUDE.md), [risks.md](risks.md#risk-003), [loops.md](loops.md), [status.md](status.md), [MSG-005](../comms/broadcast.md#msg-005), [THR-004](../comms/threads/THR-004.md), [RPT-002](reports/RPT-002.md)
- Depends on (DEC-005, DEC-006): user instructions in chat 2026-12-17; [MSG-022](../comms/inbox/development.md#msg-022)…[MSG-028](../comms/inbox/tracking.md#msg-028); [TR-002](../test_reports/TR-002.md); `runs/prepare_ruod_2026-12-17.log`; [architecture.md §8, §11](../architecture.md)
- Used by (DEC-005, DEC-006): [loops.md](loops.md#loop-v0-a1), [traceability.md](traceability.md), [experiments.md](experiments.md#data-ruod-split), [experiment_registry.csv](experiment_registry.csv), [status.md](status.md), [activity_log.md](activity_log.md)
- Depends on (DEC-011): user instruction in chat 2026-12-17; `runs/tests/l3/v0_baseline.log`, `runs/tests/l3/exit_codes.tsv` (BUG-002 context). Used by (DEC-011): [status.md](status.md), [risks.md](risks.md#risk-009), [loops.md](loops.md), [traceability.md](traceability.md), [activity_log.md](activity_log.md), [methods_log.md](../paper/methods_log.md), [CLAUDE.md §5](../../CLAUDE.md), [PROJECT_DIRECTION.md §1](../../PROJECT_DIRECTION.md)
- Used by: [CLAUDE.md](../../CLAUDE.md), [risks.md](risks.md), [approvals.md](approvals.md), [status.md](status.md), [activity_log.md](activity_log.md), [traceability.md](traceability.md), [tech_inventory.md](tech_inventory.md), [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md), [MSG-004](../comms/broadcast.md#msg-004), [THR-003](../comms/threads/THR-003.md), [RPT-001](reports/RPT-001.md)
