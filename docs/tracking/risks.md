# Risk Register (RISK-###)

| ID | Title | Severity | Status |
|---|---|---|---|
| [RISK-001](#risk-001) | Novelty overlap | High | OPEN — option C adopted by DEC-003 rule (2026-12-16, [APR-007](approvals.md#apr-007)), confirmed by the guide "for now" ([DEC-012](decisions.md#dec-012), 2026-12-18; keep/drop per module by Loop B); framing INCREMENTAL, never "novel"; mandatory unconditioned controls |
| [RISK-002](#risk-002) | Baseline comparability | Medium | OPEN |
| [RISK-003](#risk-003) | Local compute | Medium (residual) | **MITIGATED by [DEC-004](decisions.md#dec-004) (2026-12-16)** — training moves to an external GPU, now the **campus GPU** ([DEC-013](decisions.md#dec-013), 2026-12-18; details unknown); Kaggle = fallback only; residual: unknown GPU/VRAM, cross-machine reproducibility |
| [RISK-004](#risk-004) | YOLOv13 code stability | Medium | OPEN — repo, commit and licence verified statically (HO-001); **execution on CPU now verified** (updated 2026-12-18): the pinned YOLOv13 code runs end to end on CPU for all 11 training configs, resume and ONNX export ([TR-003](../test_reports/TR-003.md); regressions [TR-006](../test_reports/TR-006.md), [TR-007](../test_reports/TR-007.md), [TR-008](../test_reports/TR-008.md)). Remaining: **GPU / AMP (mixed-precision) behaviour untested** (no GPU on this PC). *(Was: "execution checks blocked by RISK-006"; RISK-006 closed 2026-12-17.)* |
| [RISK-005](#risk-005) | No cross-dataset evaluation | Accepted | ACCEPTED — consequence of [DEC-001](decisions.md#dec-001) |
| [RISK-006](#risk-006) | Python not available on this PC | Closed | **RESOLVED 2026-12-17** — WSL2 Ubuntu (user) + uv Python 3.11.18 + `.venv-linux` (CPU torch 2.2.2); import check passed |
| [RISK-007](#risk-007) | Two unread novelty leads could match option C | Medium | OPEN (2026-12-16) — would revert V1–V2 to option A |
| [RISK-008](#risk-008) | AGPL-3.0 licence of the YOLOv13 code | Closed | **CLOSED 2026-12-17** — project licence AGPL-3.0 by user decision [DEC-010](decisions.md#dec-010) |
| [RISK-009](#risk-009) | Frozen protocol rests on unconfirmed epochs/batch | Low | OPEN (2026-12-16) — 300 / 32 are placeholders; **DEFERRED until the campus GPU is known ([DEC-017](decisions.md#dec-017), 2026-12-18)** |
| [RISK-010](#risk-010) | OneDrive syncing venv and dataset | Closed | **RESOLVED 2026-12-17** — repo moved out of OneDrive to `C:\Projects\Aquvision-X`; `.venv-linux` rebuilt there |
| [RISK-011](#risk-011) | albumentations presence changes the augmentation recipe | Closed | **CLOSED 2026-12-18** by [DEC-014](decisions.md#dec-014) (albumentations EXCLUDED); pin/README note **done by Development in `c07e0d9`** (2026-12-18: `requirements.txt` DEC-014 block, README_TRAINING never-install table, `scripts/check_gpu_env.py` fails if albumentations is importable). *(Was: "pin/README note owed by Development (work queue step 3)".)* |
| [RISK-012](#risk-012) | Train/test leakage (exact + near duplicates) in the official RUOD split | Medium | OPEN (2026-12-17; **measured 2026-12-18, [TR-005](../test_reports/TR-005.md)**) — **887 / 4,200 (21.1 %) test images have an exact or near train/val duplicate** (union; exact 349 ⊆ near 887); 224/405 byte-identical pairs have different RUOD labels; split unchanged; mitigation **ACTIVE**: clean test subset 3,313 images, SHA256 `7ad940f5…`, [DEC-016](decisions.md#dec-016) |
| [RISK-013](#risk-013) | CABW (V3) reweighting never exercised in smoke tests (3-epoch warm-up) | **Low** (was Medium) | OPEN (reduced 2026-12-18) — the user REJECTED [DEC-020](decisions.md#dec-020) (accept as limitation); **code path now tested end to end** ([TR-007](../test_reports/TR-007.md) PASS: V3/V4 at warm-up 0, 10/10 class weights ≠ 1; V0–V2 no CABW log). Remaining: **CABW's effect on accuracy** is untested and needs L4 on the GPU; run-time confirmation README_TRAINING §G4.2 item 3 |
| [RISK-014](#risk-014) | Reduced L3 coverage per Loop A cycle (quick smoke) | Low | OPEN (2026-12-18) — accepted with user decision [DEC-019](decisions.md#dec-019); mitigated by the step-6 case rule |
| [RISK-015](#risk-015) | RUOD dataset licence unconfirmed (redistribution) | Low | OPEN (2026-12-18) — no redistribution; the trainer downloads from the official links; reconsider before any Kaggle dataset upload ([DEC-011](decisions.md#dec-011) pause) |
| [RISK-016](#risk-016) | Idle shutdown of the GPU server (~10 min without a browser) kills all processes, including tmux | **High** | OPEN (2026-12-28) — keep the browser connected; request SSH or a longer timeout from the admin |

**Update 2026-12-28 (GPU phase, [TR-010](../test_reports/TR-010.md)):** new RISK-016. RISK-003: the campus GPU is known (one shared NVIDIA B200) and the environment passes the pre-flight. RISK-004: training code now also verified on GPU with AMP (short runs). RISK-009: timing and memory measured; 300 / 32 recommended, **user decision pending**. RISK-013: CABW weights became non-unit from epoch 3 on the GPU in a V4 trial; stays OPEN until the first V3 run.

**Update 2026-12-18 (Tracking, L0 completion, [TR-009](../test_reports/TR-009.md)):** new [RISK-015](#risk-015) (Low): RUOD licence unconfirmed (suggested by Research, [MSG-064](../comms/inbox/tracking.md#msg-064-copy)). [RISK-012](#risk-012) unchanged (TR-009 confirms 0 train–val exact/near pairs, which concerns the train/val side only; train/val → test leakage stays as measured in TR-005). No other severity or status changed.

**Update 2026-12-18 (Tracking, records clean-up after TR-008):** summary rows RISK-004 (execution now verified on CPU; GPU/AMP untested) and RISK-011 (Development's pin/README note done in `c07e0d9`) brought up to date; RISK-006's residual `wsl` allow-list item is closed by the user's [DEC-021](decisions.md#dec-021). No severity or status changed.

**Update 2026-12-18 (Tracking, after TR-003):** new RISK-013 (CABW warm-up not reached in smoke) and RISK-014 (quick-smoke coverage, [DEC-019](decisions.md#dec-019)). RISK-004 note: the pinned YOLOv13 code now executes end to end on CPU for all 11 training configs, resume and ONNX export ([TR-003](../test_reports/TR-003.md)); the "blocked by RISK-006" wording in the table row is out of date (RISK-006 closed 2026-12-17); GPU/AMP behaviour is still untested, so the row stays OPEN.

**Update 2026-12-18 07:05 IST (autonomous run, pre-approved user decisions):** RISK-001 note ([DEC-012](decisions.md#dec-012)); RISK-003 → campus GPU, Kaggle fallback ([DEC-013](decisions.md#dec-013)); RISK-009 deferred until the campus GPU is known ([DEC-017](decisions.md#dec-017)); RISK-011 CLOSED ([DEC-014](decisions.md#dec-014)); RISK-012 mitigation = clean test subset ([DEC-016](decisions.md#dec-016)). No Kaggle-specific risk exists in this register; Kaggle-specific items (BUG-003/BUG-004, Kaggle facts marked VERIFY) are fallback-only.

**Update 2026-12-16 (about 21:25 IST):** RISK-001 → option C adopted (incremental framing), see below. RISK-004 → partly resolved by Development recon ([HO-001](../handoffs/HO-001_reconnaissance.md)).

<a id="risk-001"></a>
### RISK-001 Novelty overlap (High)
The proposed modules closely resemble published work: LACFM vs YOLO-CAB CALSK and FEAPN AFRM; LBAM vs FEAPN DFAM (bidirectional SAM/SEM); Boundary-Preserving Attention vs YOLO-CAB SBAM; category-aware loss vs YOLO-CAB MCAWIoU.
*Status (as seeded, 2026-12-17 stamp): pending Research verification. Mitigation: gate G2.5 before each module.*

**Update 2026-12-16 (Research Stage 1, Cycle 1; [MSG-003](../comms/inbox/tracking.md#msg-003), [THR-002](../comms/threads/THR-002.md)).** Research has verified the overlap against primary sources. Evidence (verdicts from [architecture_comparison.md](../research/architecture_comparison.md)):

| Module | Verdict | One-line reason (Research) |
|---|---|---|
| LACFM | [SUBSTANTIAL OVERLAP](../research/architecture_comparison.md#lacfm) | As specified it is an SKNet-style selective-kernel unit; YOLO-CAB's CALSK already adds multi-scale DW 3/5/7 context to YOLOv13n on RUOD, and the baseline already has 7×7 DW kernels and HyperACE global context. |
| LBAM | [REDUNDANT WITH BASELINE](../research/architecture_comparison.md#lbam) | The YOLOv13n neck is already bidirectional with learnable-gated cross-level distribution (FullPAD tunnels); the LBAM spec adds no mechanism the baseline lacks. |
| Boundary-Preserving Attention | [SUBSTANTIAL OVERLAP](../research/architecture_comparison.md#bpa) | The spec (learned conv branch → spatial attention map → combine with semantics before the head, no edge supervision) matches YOLO-CAB's SBAM. |
| Category-aware localization loss | [SUBSTANTIAL OVERLAP](../research/architecture_comparison.md#loss) | Same purpose as YOLO-CAB's MCAWIoU: per-class difficulty → bounded weight on the IoU loss, training-only. |

Related verification: [VER-002](../research/ai_research_verification.md#ver-002) (FEAPN DFAM is bidirectional SAM/SEM) VERIFIED. Some YOLO-CAB details (equation forms, table values, insertion layers) remain unverified ([could-not-verify](../research/architecture_comparison.md#could-not-verify)).

*Current status: OPEN, severity High. Overlap verified by Research; **user decision pending** on the response — (a) keep the modules as a controlled replication study, (b) revise the modules, or (c) a mix ([options](../research/architecture_comparison.md#overall-assessment)). No DEC logged. Not resolved. Mitigation unchanged: gate G2.5 before each module; [REC-001](../research/architecture_research.md#rec-001) must not be described as novel.*

**Update 2026-12-16 (about 21:25 IST): response chosen by rule.** Research ran the option-C novelty search ([novelty_option_c.md](../research/novelty_option_c.md#verdict), [MSG-009](../comms/inbox/tracking.md#msg-009)). Result: no verified MATCH under criteria fixed before review; closest prior UADet is PARTIAL; DeCoDet, MIP-YOLO11, LSKNet and AquaYOLO26 are also PARTIAL. The orchestrator applied the DEC-003 rule and **adopted option C** ([APR-007](approvals.md#apr-007)). LBAM is dropped. V3 (CABW) is a **labelled replication** of YOLO-CAB's MCAWIoU concept.
- **Residual (still High):** option C is a recombination of published pieces, rated **INCREMENTAL**. It must be framed as building on UADet/DeCoDet and never called "novel" or "first". The claim is defensible only if the mandatory unconditioned controls (V1-u, V2-u; [EXP-003](experiments.md#exp-003), [EXP-005](experiments.md#exp-005)) show an effect. Tracking checks for this wording in every integrity audit.
- Unread leads that could still be a MATCH: [RISK-007](#risk-007).
*Status: OPEN, severity High (framing risk). Mitigated by the incremental framing and the mandatory controls.*

**Update 2026-12-18 ([DEC-012](decisions.md#dec-012)).** The academic guide approved option C "for now"; keep/drop per module is decided by Loop B against the frozen TGTs. This confirms the architecture choice; it does **not** reduce the framing risk and is **not** evidence that any module works. *Status: OPEN, High (unchanged).*

<a id="risk-002"></a>
### RISK-002 Baseline comparability (Medium)
Published RUOD numbers use different splits and frameworks (FEAPN: TOOD with ResNet-50 in MMDetection; YOLO-CAB: 7:2:1 split with a modified head), so they are not directly comparable to our results.

<a id="risk-003"></a>
### RISK-003 Local compute (Unknown)
Training time and feasible batch size depend on hardware found at G0.
*Related decision: [DEC-002](decisions.md#dec-002) — all training and testing run locally on this PC, so no cloud fallback is in scope. Hardware: to be verified at G0 ([tech_inventory.md](tech_inventory.md)).*

**Update 2026-12-16 — ISSUE / REALISED (BLOCKER).** G0 hardware check by the orchestrator at the start of autonomous mode ([tech_inventory.md](tech_inventory.md)): GPU is AMD Radeon(TM) Graphics, integrated (Ryzen 5 7520U), AdapterRAM reported 512 MB; **no NVIDIA GPU** (`nvidia-smi` absent). CPU 4 cores / 8 threads; RAM ~16 GB; disk 400 GB free of 476 GB. **Python is not installed.**
- CUDA training of YOLOv13n is not possible on this PC.
- CPU-only training at RUOD scale is not practical within the 12-hour run cap of [DEC-003](decisions.md#dec-003). *This is an estimate, not measured.*
- Under [DEC-003](decisions.md#dec-003) ("GPU can't train YOLOv13n") this is a stop condition: **the pipeline is paused awaiting the user's decision.** Installing Python is a system-level install not covered by DEC-003.
- Severity raised from Unknown to High. Report: [RPT-001](reports/RPT-001.md).

**Update 2026-12-16 20:57 IST — MITIGATED by [DEC-004](decisions.md#dec-004).** The user moved full training off this PC: the deliverable is a tested codebase plus a handover package, and training (L4) and the per-version test evaluation will be run later by an external trainer on a GPU. The GPU part of this risk no longer blocks the current deliverable. Severity lowered to Medium (residual). **Residual risks:**
- Results depend on a third party's environment (GPU model, drivers, CUDA/PyTorch versions, run discipline) that the project does not control or observe directly.
- Reproducibility across machines: CPU smoke results here and GPU results there may differ (non-determinism, library versions). Mitigation: pinned versions and fixed seeds in the handover package; the results template must capture hardware, versions, commit, config and full logs; metrics enter the registry only from returned logs.
- Loop B and version close are delayed until results return (schedule risk).
- The "no Python" part of the original issue is now tracked separately as [RISK-006](#risk-006).

**Update 2026-12-18 ([DEC-013](decisions.md#dec-013)).** The external training machine is now the **campus GPU**; its model, VRAM, CUDA/driver and PyTorch versions are **not yet known**. Development is writing `scripts/check_gpu_env.py` (pre-flight report) and a generic Linux/NVIDIA `README_TRAINING.md`. The Kaggle package is a **fallback draft, untested**; all Kaggle-specific residual risks (Kaggle session limits, account split, RUOD Kaggle dataset, BUG-003/BUG-004) apply **only if the fallback is activated** by a new DEC. Residual: unknown GPU/VRAM (feasible batch, [RISK-009](#risk-009)), cross-machine reproducibility. *Status: MITIGATED, Medium (residual).*

<a id="risk-004"></a>
### RISK-004 YOLOv13 code stability (Unknown)
Repository maturity, license and dependency versions are to be verified at G0.

**Update 2026-12-16 (Development static recon, [HO-001](../handoffs/HO-001_reconnaissance.md), [MSG-008](../comms/inbox/tracking.md#msg-008)).** Official repo `iMoonLab/yolov13` (verified via the arXiv 2506.17733 abstract), Ultralytics 8.3.63 base, licence AGPL-3.0. Pinned as git submodule `third_party/yolov13` at `73289949533efac82bb5f72ec19b746618656bd2` (confirmed by Tracking with `git ls-files -s`; staged, not committed). Upstream pins torch 2.2.2 and Python 3.11. Its `requirements.txt` has a Linux-only flash-attn wheel and both onnxruntime and onnxruntime-gpu. flash-attn has an automatic fallback and is **disabled** by protocol ([frozen protocol](targets_vs_results.md#frozen-protocol)). **Unverified (needs Python):** that the weights load, the forward pass, ONNX export. Licence obligation: [RISK-008](#risk-008).
*Status: OPEN, severity Medium (was Unknown). Static checks done; execution checks blocked by [RISK-006](#risk-006).*
- *Status note 2026-12-18 (Tracking):* RISK-006 closed 2026-12-17; CPU execution verified ([TR-003](../test_reports/TR-003.md): weights load with remap 847/898, forward, 11/11 L3 smoke, resume, ONNX export; later regressions TR-006/007/008). Still **OPEN** for GPU / AMP behaviour, which cannot be tested on this PC.

<a id="risk-005"></a>
### RISK-005 No cross-dataset evaluation (Accepted)
No cross-dataset evaluation — generalization beyond RUOD cannot be claimed.
*Cause: [DEC-001](decisions.md#dec-001) (2026-12-17). Mitigation: state this limitation in every report and the final write-up; avoid generalization claims. Tracking checks for generalization claims in every integrity audit.*

<a id="risk-006"></a>
### RISK-006 Python not available on this PC (High)
Opened 2026-12-16 20:57 IST. Python is not installed (Microsoft Store alias only; re-checked read-only by tracking at 20:57: `python3 --version` → "Python was not found"). On 2026-12-16 the orchestrator downloaded the official python.org Python 3.11.9 NuGet package (17,478,009 bytes; size confirmed by tracking) to `.tools/dl/python.zip` inside the project, intending a project-local, non-system Python. **Extracting and running it was denied by the Claude Code auto-mode permission classifier** (treated as circumventing the system-install approval rule). Nothing was extracted or run. `.tools/` is listed in `.gitignore`.
- **Impact:** development code can be written, but L1–L3 tests, the ONNX export check and RUOD sample preparation cannot run, so no version can become handover-ready ([DEC-004](decisions.md#dec-004)).
- **Owner / who must act:** the user — approve a Python install (system-level or project-local) or provide one.
- **Mitigation until then:** Development writes code and static checks only; no test result may be claimed.
- *Status (superseded): ISSUE / BLOCKER, awaiting user decision.*

**Update 2026-12-17 — RESOLVED.** On the user's instruction the project moved Python to WSL2: the user installed Ubuntu 26.04.1 (WSL2); the orchestrator installed uv 0.13.17 and Python 3.11.18 (user-level, no sudo), created the git-ignored `.venv-linux`, and installed CPU torch 2.2.2 / torchvision 0.17.2 plus requirements.txt; the import check passed. Workarounds: `GLIBC_TUNABLES=glibc.rtld.execstack=2` (onnxruntime 1.15.1 on glibc 2.43); `huggingface-hub==0.23.2` pinned. `.tools/dl/python.zip` and `.tools/` deleted on the user's instruction (Tracking confirmed `.tools` absent). Residual: the `wsl` allow-list entry in `.claude/settings.json` is pending the user. Details: [tech_inventory.md](tech_inventory.md).
- *Status: CLOSED 2026-12-17.*
- *Residual closed 2026-12-18:* the `wsl` allow-rules are in the tracked `.claude/settings.json` (added by the user) and approved by the user ([DEC-021](decisions.md#dec-021)).

<a id="risk-007"></a>
### RISK-007 Two unread novelty leads could match option C (Medium)
Opened 2026-12-16 (about 21:25 IST). Research could not read two leads ([novelty_option_c.md §3, #14 and #15](../research/novelty_option_c.md#candidates)). Both are UNRESOLVED, and neither one's existence is verified:
1. Springer *Multimedia Systems*, "A lightweight and degradation adaptive transformer for real-time underwater object detection" (paywalled; snippet only).
2. "TriMARF-Net … turbidity-aware fusion …" (ScienceDirect, HTTP 403; exact-name search found no record).
- **Impact:** if either is read later and satisfies the MATCH criteria (E1 + E2 + E3 + E4, fixed before review), the [DEC-003](decisions.md#dec-003) rule reverts **V1–V2 to option A** (controlled replication, labelled as such). TGT-V1 and TGT-V2 would then need re-deriving and re-freezing by a new user DEC **before any V1/V2 training**. Research stated that these leads should be read **before** the TGT-V1 freeze. The freeze went ahead under DEC-004 ([IF-002](status.md#if-002)).
- **Mitigation:** listed as an open item in the handover README (Development). The user has been asked whether anyone has institutional access. V1/V2 training is done by the external trainer, so the leads can still be resolved before it starts.
- **Owner:** user (access); Research (reading and verdict).
- *Status: OPEN.*

<a id="risk-008"></a>
### RISK-008 AGPL-3.0 licence of the YOLOv13 code (Medium)
Opened 2026-12-16 (about 21:25 IST). The YOLOv13 code (`third_party/yolov13`, commit `7328994`) is AGPL-3.0 ([HO-001 §2](../handoffs/HO-001_reconnaissance.md)). AquaVision-X code imports and extends it, so if the project is distributed or served over a network, our code must be AGPL-compatible. Development recommends licensing AquaVision-X under AGPL-3.0.
- **Status:** the user was informed. **The work proceeds unless the user objects.** No DEC has been made on the project licence (HO-001 §8 Q3 is still open).
- **Mitigation:** the code is kept as an unmodified submodule (the AVX-PATCH list is empty); the licence is stated in the handover README.
- *Status (superseded): OPEN / NOTE.*

**Update 2026-12-17 — RESOLVED.** The user decided that the root README states AGPL-3.0, logged as the project licence decision [DEC-010](decisions.md#dec-010). A `LICENSE` file exists at the repo root (presence checked by Tracking; content not reviewed). Residual: none for licence compatibility; third-party dataset (RUOD) licence is still "to be verified" ([tech_inventory.md](tech_inventory.md)).
- *Status: CLOSED 2026-12-17.*

<a id="risk-009"></a>
### RISK-009 Frozen protocol rests on unconfirmed epochs/batch (Low)
Opened 2026-12-16. The targets are frozen ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)). The training protocol uses orchestrator defaults of **300 epochs and batch 32**, pending user confirmation. TGT-V0's sanity band assumes at least 200 epochs. If the user or the trainer needs fewer than 100 epochs, Research must propose a revised band **before** V0 is trained, through a new DEC.
- **Mitigation:** any change before training is a new DEC applied to **all** versions equally, with no per-version changes.
- *Status: CLOSED 2026-12-28 by [DEC-024](decisions.md#dec-024) (100 epochs, batch 32 for all runs, set before any training). Remaining caveat: the TGT-V0 band assumes at least 200 epochs.*
- *Status note 2026-12-17:* the epochs/batch decision is **DEFERRED** by user decision [DEC-011](decisions.md#dec-011) (all Kaggle work paused). The risk stays OPEN; the mitigation (any change is one DEC applied to all versions, settled before V0 training) is unchanged. Not a blocker for the current gate (model build & test).
- *Status note 2026-12-18:* the deferral reason is now "until the campus GPU is known" ([DEC-017](decisions.md#dec-017), [DEC-013](decisions.md#dec-013)); 300 / 32 are placeholders only. Mitigation unchanged: one DEC for all versions, before V0 seed 0. Whether batch 32 at 640 fits the campus GPU is not verified. *Status: OPEN (deferred).*

<a id="risk-010"></a>
### RISK-010 OneDrive syncing venv and dataset (Medium)
Opened 2026-12-17. The project folder is inside OneDrive. `.venv-linux/` (about 1+ GB, many small files) and RUOD (parts + joined tar + extracted, about 11 GB in `data/raw/`) are git-ignored but **not excluded from OneDrive**, so OneDrive may upload them, slow WSL file I/O, or hold file locks during tests and extraction.
- **Owner / who must act:** the user — optionally exclude `.venv-linux/` and `data/` from OneDrive sync (or move them outside OneDrive; moving needs a path change recorded in tech_inventory).
- *Status (superseded): OPEN until the repo move recorded below.* (Tracking 2026-12-17: this line read "CLOSED" above the update, edited in place by the orchestrator; normalised to the RISK-006 pattern so the closing status sits after its evidence. Content of the update unchanged.)

**Update 2026-12-17 — RESOLVED.** On the user's instruction the repo now lives at `C:\Projects\Aquvision-X` (WSL `/mnt/c/Projects/Aquvision-X`), outside OneDrive. The path change is recorded in [tech_inventory.md](tech_inventory.md). Checks by the orchestrator: git tree clean apart from CLAUDE.md, `main` level with `origin/main`, submodule at `7328994`; `data/raw/ruod/RUOD` complete (9,800 train + 4,200 test images, all present per `instances_{train,test}.json`, no zero-byte files, 14,305 files / 3,702,458,659 B, identical to the OneDrive copy; the `.tar.part*` files covered by `ruod_checksums.json` were not copied, so the SHA256 values were not re-checked). `.venv-linux` was rebuilt with uv using the same pins (Python 3.11.18, torch 2.2.2+cpu, torchvision 0.17.2+cpu, huggingface-hub 0.23.2, `requirements.txt`, editable `third_party/yolov13`; no albumentations, flash-attn or PyPI ultralytics). L1+L2 re-run: 222 passed, 5 failed, 14 errors (210 s), the same 19 failing tests as [TR-001](../test_reports/TR-001.md), all [BUG-001](../comms/inbox/development.md#bug-001) (still open). The unused Windows venvs `.venv` and `.venv311` were deleted.
- *Status: CLOSED 2026-12-17* (by the orchestrator, [MSG-025](../comms/inbox/tracking.md); commit `069fbb1`). Tracking consistency check 2026-12-17: path in [tech_inventory.md](tech_inventory.md) and CLAUDE.md §8 = `/mnt/c/Projects/Aquvision-X` (consistent); evidence log `runs/tests/pytest_rebuild_2026-12-17.xml` is an environment-equivalence check, not a TR. Later note: BUG-001 was CLOSED afterwards in [LOOP-V0-A1](loops.md#loop-v0-a1) ([TR-002](../test_reports/TR-002.md)); "still open" above was true at the time of the rebuild check.

<a id="risk-011"></a>
### RISK-011 albumentations presence changes the augmentation recipe (Medium)
Opened 2026-12-17 ([MSG-019](../comms/inbox/tracking.md#msg-019-copy), [MSG-021](../comms/inbox/tracking.md#msg-021)). Ultralytics silently adds albumentations transforms when the package is installed. It is not installed in `.venv-linux`; the frozen protocol does not say whether it is excluded or pinned (2.0.4). If the external trainer's environment differs, V0–V4 recipes could differ from what was smoke-tested.
- **Owner:** Research ruling (asked in MSG-019); a user DEC if the ruling changes the frozen recipe. Must be settled **before V0 seed 0**.
- *Status: OPEN.*
- *Status note 2026-12-17:* **not deferred** by [DEC-011](decisions.md#dec-011); still open (Research ruling pending). Not a gate item for "model build & test complete" (smoke tests run without albumentations); must still be settled before V0 seed 0.

**Update 2026-12-18 — RESOLVED by user decision [DEC-014](decisions.md#dec-014):** "albumentations is EXCLUDED (pin this in requirements and README_TRAINING.md)." The recipe is the Ultralytics default without albumentations, which is what every L3 smoke run used. Residual: Development must state the exclusion in `requirements.txt` and `README_TRAINING.md` (work queue step 3); a pre-flight check on the campus GPU should confirm albumentations is not importable.
- *Status: CLOSED 2026-12-18.*
- *Residual done (Tracking note 2026-12-18):* Development's commit `c07e0d9` added the DEC-014 block to `requirements.txt`, the exclusion to README_TRAINING.md, and the pre-flight check in `scripts/check_gpu_env.py` (exit 1 if albumentations is importable); tested in [TR-004](../test_reports/TR-004.md).

<a id="risk-012"></a>
### RISK-012 Train/test near-duplicate leakage in the official RUOD split (Medium)
Opened 2026-12-17. The leakage audit in `prepare_ruod.py` (run 1, `runs/prepare_ruod_2026-12-17.log`; dHash 9×8, 64-bit, threshold 5 bits per `configs/splits/split_manifest.json`) found that **887 of the 4,200 official RUOD test images have a near-duplicate in the official train set**. The official split is kept (reported, not changed); train/val are grouped near-duplicate-aware, so val does not leak into train ([DEC-003](decisions.md#dec-003) split).
- **Impact:** absolute RUOD test numbers may be optimistic, for **all** AquaVision-X versions and equally for published RUOD results (reported by their papers on the same official test set). Relative V(n) vs V0 comparisons on the same split are less affected. Effect size: not measured.
- **Mitigation:** report as a dataset limitation in every results document and the final report; compare versions only on the same split; do not change the official split without a user DEC. Optional (Research to propose, user to decide): also report test metrics on the 3,313 test images without a train near-duplicate as a secondary analysis, defined **before** any test evaluation.
- **Owner:** Research (analysis and wording; already noted in [RESEARCH_SUMMARY.md](../research/RESEARCH_SUMMARY.md)) / user (any split or metric change needs a DEC).
- *Status: OPEN.*

**Update 2026-12-17 15:00 ([MSG-032](../comms/inbox/tracking.md#msg-032) item 6, Testing).** Exact duplicates by SHA256: **349 of 4,200 official test images are byte-identical to a train/val image** under a different file name (327 train files and 49 val files match a test file; 94 hashes repeat within test; 0 exact duplicates between train and val). 11 of the 200 smoke-sample images are among them (sample is train/val only; no test image is used).

**Update 2026-12-18 — mitigation fixed by user decision [DEC-016](decisions.md#dec-016):** clean test subset = official test minus the **union** of exact and near-duplicates of train/val, fixed **before** any test-split evaluation; reported as a secondary analysis, official split unchanged. The union, overlap and annotation-mismatch counts come from the leakage audit (work queue step 4) and are **not measured yet**; the earlier "3,313" (= 4,200 − 887) is superseded. *Status: OPEN (mitigation defined; counts pending).*

**Update 2026-12-18 — measured by [TR-005](../test_reports/TR-005.md) (leakage audit, run of record at `c5f762c`, filed `f3bdada`; [MSG-051](../comms/inbox/tracking.md#msg-051)).**
- **Leakage:** of the 4,200 official test images, **887 (21.1 %) have an exact or near duplicate in AVX train ∪ val**: exact (SHA256) 349, near (dHash ≤ 5 bits) 887; exact-only 0 + near-only 538 + both 349 = union 887 (every exact duplicate is also a near duplicate). By reference split: 763 match train only, 111 val only, 13 both.
- **Label inconsistency in RUOD:** of the 405 byte-identical test ↔ train/val pairs, **224 (55.3 %) have different annotations** (132 box-count, 6 class, 86 box mismatches at IoU ≥ 0.9); 184 of the 349 exact test images have no label-consistent copy. A raw COCO spot check shows these are in RUOD's original annotations, not introduced by `prepare_ruod.py`.
- **Impact (updated):** absolute RUOD test numbers may be optimistic (leakage), and label noise on duplicated images limits how far any per-image mAP gap on them can be interpreted. Effect size on mAP: not measured (no model has been evaluated on test).
- **Mitigation now ACTIVE:** clean test subset (secondary analysis) **3,313 images**, `evaluation/clean_test_subset/ruod_test_clean.txt`, SHA256 `7ad940f5bb4bb37155d5b678acc8eaa830d4064a9da0386a726c7a1dec87de68` ([DEC-016](decisions.md#dec-016), frozen in [methods_log.md](../paper/methods_log.md#clean-test-subset)). The official test split stays primary and unchanged. Reported in [paper_ledger.md](../paper/paper_ledger.md#limitations).
- *Status: OPEN (measured; mitigation active; residual = dataset limitation, reported).*

<a id="risk-013"></a>
### RISK-013 CABW (V3) reweighting never exercised in smoke tests (Medium)
Opened 2026-12-18 from [TR-003](../test_reports/TR-003.md) and [MSG-047](../comms/inbox/tracking.md#msg-047-copy) (Testing observation, not a defect). In the 1-epoch L3 smoke runs, `v2_dcep`, `v3_cabw` and `v4_final` produce **identical checkpoints** (and identical ONNX parity numbers), because CABW's `warmup_epochs=3` keeps the class weights at w = 1.0 in epoch 0 (`runs/smoke/v3_cabw_s0/cabw_log.csv`). The CABW loss path is therefore covered by L1/L2 unit and hook tests and by the resume smoke (state save/restore), but **its effect on training (w ≠ 1 after warm-up) has never run end to end**. Testing lists "CABW after warm-up (epochs ≥ 3)" as not tested ([TR-003 verdict](../test_reports/TR-003.md)). Quick smoke under [DEC-019](decisions.md#dec-019) (a few iterations) does not reach warm-up either.
- **Impact:** a defect that only appears when w ≠ 1 (e.g. weight update, normalisation, interaction with DFL loss) would first surface on the campus GPU in V3/V4 training. No AquaVision-X claim about CABW can be made from smoke tests.
- **Mitigation options (not decided):** (a) a dedicated CPU check with `warmup_epochs` overridden to 0 through a test-only path (would need Development; must not change the shared recipe); (b) a short pre-flight on the campus GPU that runs ≥ 4 epochs of `v3_cabw` and checks `cabw_log.csv` for w ≠ 1 before the full runs; (c) accept and document as a limitation. Reported in [paper_ledger.md L-10](../paper/paper_ledger.md#limitations).
- **Owner:** Testing / Development (option a or b); orchestrator to choose (agent decision) or ask the user.
- *Status: OPEN.*

**Update 2026-12-18 — handling decided by agent decision [DEC-020](decisions.md#dec-020) (orchestrator; needs user review): option (c), accept as a documented limitation, with option (b) as the mitigation.**
- **Already covered (L1, `tests/test_cabw.py`, `warmup_epochs=0`):** weight bounds, β = 0 and perfect-IoU unit weights, effect limited to box/DFL loss terms, EMA and first-observation init for absent classes, no NaN on empty batches, state save/restore round-trip, log writing. Resume smoke covers state restore in the trainer ([TR-003](../test_reports/TR-003.md)).
- **Not covered:** the end-to-end trainer path with w ≠ 1 (after epoch 3), which needs at least 4 epochs. Option (a) (a warm-up override) was not taken: it would change `configs/` or `training/` and so trigger [DEC-019](decisions.md#dec-019) Case B.
- **Mitigation:** [README_TRAINING.md §G4.2 item 3](../../README_TRAINING.md): after epoch 3 of the first V3 run, the trainer checks `cabw_log.csv` for non-unit class weights and stops and reports if all weights are 1.
- *Status: OPEN — accepted limitation (pending user review of DEC-020); closes when the first V3 GPU run shows non-unit weights, or reopens as a BUG if it does not.*

**Update 2026-12-18 — user REJECTED [DEC-020](decisions.md#dec-020-rejected) ("Fix now"); end-to-end code path tested ([TR-007](../test_reports/TR-007.md) PASS). Severity Medium → Low.**
- **Now covered (end to end, CPU, quick smoke):** `tests/test_cabw_e2e.py` (`e8b0c1b`) runs the real `training/train.py --smoke` entry point on temporary copies of `v3_cabw` and `v4_final` with `warmup_epochs: 0` (option (a) of this risk, done through config copies, so no `configs/` or `training/` change and DEC-019 Case A holds). Result: `cabw_log.csv` written, **10/10 class weights ≠ 1** (0.5–1.5); unchanged V3 (warm-up 3) stays at 1.0; V0/V1/V2 write no CABW log or state. No bug.
- **Still not covered:** CABW's **effect on accuracy** (needs L4, [DEC-004](decisions.md#dec-004)); post-warm-up behaviour over several epochs and on GPU/AMP; the two V4 leave-one-out configs at warm-up 0 (same code path, not run).
- **Mitigation kept:** README_TRAINING §G4.2 item 3 is now a run-time confirmation on the first V3 GPU run (stop and report if all weights are 1 after epoch 3).
- *Status: OPEN (Low) — closes when the first V3 GPU run confirms non-unit weights after warm-up; the accuracy question is answered by L4 / Loop B against [TGT-V3](../research/performance_targets.md#tgt-v3), not by this risk.*

<a id="risk-014"></a>
### RISK-014 Reduced L3 coverage per Loop A cycle under the quick-smoke policy (Low)
Opened 2026-12-18 with user decision [DEC-019](decisions.md#dec-019). After TR-003, L3 runs use a 32-image, few-iteration quick smoke, and bug-fix reruns cover only the affected configs. A regression in an unaffected config, or one that only shows with more images or a full epoch (e.g. epoch-end callbacks, post-training eval, per-epoch logs as in BUG-002/BUG-005), could pass unnoticed until the final regression.
- **Mitigation:** the DEC-019 step-6 case rule: if any file under `models/`, `training/` or `configs/` changes after TR-003, the full 11-config L3 runs once at step 6 (Case B); otherwise TR-003's full L3 stands (Case A). L1 + L2 still run in full in every cycle. Tracking checks the case at step 6 and records it in the final report.
- **Owner:** Testing (runs), Tracking (case check).
- *Status: OPEN (accepted by the user's decision; monitored).*

<a id="risk-015"></a>
### RISK-015 RUOD dataset licence unconfirmed — redistribution (Low)
Opened 2026-12-18 (Tracking, on Research's suggestion in [MSG-064](../comms/inbox/tracking.md#msg-064-copy)). Research found no explicit licence or terms of use for the RUOD images and annotations: the official repository `dlut-dimt/RUOD` has an Apache-2.0 `LICENSE` file that covers the repository and is not stated to cover the dataset; the download mirror `xiaoDetection/RUOD` states no licence; the paper's terms were not verified (ScienceDirect HTTP 403) ([dataset_source_record.md](../research/dataset_source_record.md), `61b2c85`; `data/README.md`, `a574e82`: "Licence: unconfirmed"). Testing confirmed only that the record exists ([TR-009](../test_reports/TR-009.md) Check 5); the licence itself is **unverified**.
- **Risk:** any redistribution of RUOD images or annotations by the project could conflict with the dataset's actual terms. Possible triggers: uploading RUOD as a Kaggle dataset (paused, [DEC-011](decisions.md#dec-011); fallback only, [DEC-013](decisions.md#dec-013)), handing the external trainer a copy instead of letting them download it, or committing data to the repository. Academic use with citation (`fu2023ruod`) is the project's stated position.
- **Mitigation:** no redistribution (the repo ignores `data/raw/` and `data/processed/`; only `data/README.md` and the split lists by file name are committed); the external trainer downloads RUOD from the official links (`scripts/download_ruod.py`, SHA256-checked); **reconsider before any Kaggle dataset upload** or other sharing (needs a user DEC); optionally ask the dataset authors for explicit terms.
- **Owner:** Research (licence status), orchestrator/user (any sharing decision).
- *Status: OPEN (Low).*

<a id="risk-016"></a>
### RISK-016 Idle shutdown of the GPU server kills all processes, including tmux (High)
Opened 2026-12-28 (user's finding). After about 10 minutes without a connected browser, the JupyterHub server is stopped and every process of the user is killed, **including tmux sessions**. It happened on 2026-12-28 and cut off a V4 timing trial. Consistent with this, the session's processes, shells included, belong to the user's Jupyter systemd service (`/proc/self/cgroup`). The 10-minute figure is the user's observation; the server's configuration was not inspected.
- **Impact:** one 300-epoch run takes an estimated 6 h or more ([TR-010](../test_reports/TR-010.md#trials)), so an unattended run would be killed.
- **Mitigation (user):** keep the browser connected; request SSH access or a longer timeout from the admin. Also: a killed run can continue from `last.pt` (last finished epoch), as described in [README_TRAINING.md](../../README_TRAINING.md). Resume was tested on CPU (TR-003), not yet on this GPU.
- **Owner:** user (admin request), orchestrator (resume after a shutdown via [RESUME_HERE](RESUME_HERE.md#gpu-phase)).
- *Status: OPEN; closes when long runs survive a closed browser.*

## Links

- Depends on: [tracking agent §6](../../.claude/agents/tracking.md), [decisions.md](decisions.md), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Depends on (RISK-001 evidence): [architecture_comparison.md](../research/architecture_comparison.md), [MSG-003](../comms/inbox/tracking.md#msg-003)
- Depends on (RISK-013 reduction, 2026-12-18): [TR-007](../test_reports/TR-007.md), [MSG-057](../comms/inbox/tracking.md#msg-057), [DEC-020](decisions.md#dec-020-rejected), `tests/test_cabw_e2e.py`
- Depends on (RISK-012 measured, RISK-013 handling): [TR-005](../test_reports/TR-005.md), [MSG-051](../comms/inbox/tracking.md#msg-051), [DEC-020](decisions.md#dec-020), [README_TRAINING.md §G4.2](../../README_TRAINING.md), `tests/test_cabw.py`
- Depends on (RISK-013, RISK-014): [TR-003](../test_reports/TR-003.md), [MSG-047](../comms/inbox/tracking.md#msg-047-copy), [DEC-019](decisions.md#dec-019)
- Depends on (RISK-015, 2026-12-18): [dataset_source_record.md](../research/dataset_source_record.md), `data/README.md`, [MSG-064](../comms/inbox/tracking.md#msg-064-copy), [MSG-065](../comms/inbox/tracking.md#msg-065-copy), [TR-009](../test_reports/TR-009.md)
- Depends on (2026-12-18): [DEC-012](decisions.md#dec-012), [DEC-013](decisions.md#dec-013), [DEC-014](decisions.md#dec-014), [DEC-016](decisions.md#dec-016), [DEC-017](decisions.md#dec-017), [MSG-032](../comms/inbox/tracking.md#msg-032)
- Used by: [status.md](status.md), [weekly/](weekly/README.md), [reports/](reports/README.md), [MSG-001](../comms/broadcast.md#msg-001), [traceability.md](traceability.md)
