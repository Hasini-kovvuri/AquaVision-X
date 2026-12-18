<a id="rpt-004"></a>
# AquaVision-X: Final Phase 1 Report (RPT-004)

| | |
|---|---|
| Report ID | **RPT-004** (kind: phase report; file `FINAL_PHASE1_REPORT.md`) |
| Date | 2026-12-18 (body updated the same day after the user's decisions on DEC-018 and DEC-020, after the IF-018 fix / [TR-008](../../test_reports/TR-008.md), the L0 sign-off and the user's DEC-021/DEC-022, and again after the completed L0 dataset validation [TR-009](../../test_reports/TR-009.md); original wording kept in the [Addenda](#addendum)) |
| Written by | Tracking agent |
| Audience | The project owner and the academic guide (written for readers who are not ML-tooling experts) |
| Code state described | **Last verified code/test commit: `054973b`** (files [TR-008](../../test_reports/TR-008.md), which tested `0d31f58`, the last code change: a label string in `scripts/export_onnx.py`). Final regression of the model code: `e7f2a29` ([TR-006](../../test_reports/TR-006.md)). Final full L3 gate: `95fdb01` ([TR-003](../../test_reports/TR-003.md)). No file under `models/`, `training/` or `configs/` changed after `95fdb01`. *(2026-12-18: the later L0 dataset commits `3af5ac2` (a data-check tool under `evaluation/` and its tests) and `2762c0e` ([TR-009](../../test_reports/TR-009.md)) changed no model, training or config file. After them, `6e08dff` (2026-12-18, Development, user go-ahead) changed **only the docstring** of `scripts/download_ruod.py` (status line now "executed 2026-12-17"); `py_compile` exit 0; no test references the script; not re-tested by a TR. `054973b` stays the last code/test-verified commit; see the [Addenda](#addendum-2026-12-18-docstring).)* A report cannot contain the hash of the commit that adds it, so **the final pushed commit hash (GitHub == local) is recorded in [RESUME_HERE.md](../RESUME_HERE.md) and [status.md](../status.md)** by the orchestrator after the push |
| Scope of Phase 1 | Build and test the models on a CPU-only PC. **No real training was done and no accuracy numbers exist** (see §7) |

**In one paragraph.** We built five versions of an underwater object detector (V0 to V4) on top of the unmodified YOLOv13n code, plus six control and ablation variants, giving **11 training configurations**. All of them build, train for a short "smoke" run, save and reload checkpoints, resume after interruption, and export to ONNX. The final regression passed 376 of 376 unit and graph tests and 11 of 11 quick smoke runs ([TR-006](../../test_reports/TR-006.md)); a later end-to-end test of the CABW loss weighting also passed ([TR-007](../../test_reports/TR-007.md), see the [Addenda](#addendum)), and so did a re-test after a one-line label fix in the ONNX export script ([TR-008](../../test_reports/TR-008.md)). Eight bugs were found: six are fixed and closed, and two (Kaggle only) are deferred because Kaggle work is paused. We also audited the RUOD dataset and found that **887 of the 4,200 official test images (21.1 %) are duplicates or near-duplicates of training images** ([TR-005](../../test_reports/TR-005.md)). Whether any of the new modules actually improves detection is **not known yet**. That needs GPU training on the campus machine, which is the next phase.

<a id="dec-019-case"></a>
> **DEC-019 case: Case A applied.** Under the user's L3 rule ([DEC-019](../decisions.md#dec-019)), the final full 11-config smoke run is required again only if a file under `models/`, `training/` or `configs/` changed after the TR-003 gate. None did. Evidence: `git diff --name-only 95fdb01 HEAD -- models training configs` gave **no output (exit 0)**. Testing ran it at `aa8002a` and at the tested commit `e7f2a29` ([TR-006 §Case A evidence](../../test_reports/TR-006.md)), and Tracking re-ran it at `a23878d` for this report (no output; `git diff --stat 95fdb01 a23878d` = 45 files changed, none of them in those three folders). So the final regression was **L1 + L2 + quick smoke** ([TR-006](../../test_reports/TR-006.md)), and **[TR-003](../../test_reports/TR-003.md)'s full 11-config L3 counts as the final full L3**.

---

## 1. What was built

### 1.1 The idea in brief
Underwater images are blurred, low in contrast and tinted blue-green, and the strength of these effects varies from place to place within one image. The project adds small modules to the YOLOv13n detector that first **measure the local image degradation** and then use that measurement to **adjust the detector's features**. The framing is incremental, never "novel": similar ideas exist in published work ([RISK-001](../risks.md#risk-001); option C, [DEC-012](../decisions.md#dec-012)).

### 1.2 The modules

| Module | What it does, in plain words | Where it sits | Trainable? |
|---|---|---|---|
| **DegradationEstimator (DE)** | Computes a 5-channel "degradation map" D from the input image, at 1/8 of the image size: local brightness, local contrast, two colour-cast channels (red-minus-green, blue-minus-green) and local sharpness (Laplacian). | Reads the input image through `ImageTap` (layer 0), which simply passes the image through | No (no parameters; fixed formulas) |
| **LACFM-DC** (V1) | At three feature scales (P3, P4, P5), runs three depthwise filters of different sizes (3, 5, 7) and lets a small gate choose, pixel by pixel, how much of each to use. The choice is informed by D. The result is added back with a learnable strength λ that **starts at 0**, so at initialisation the model behaves exactly like V0. | Backbone, 3 places | Yes |
| **DC-EdgePrior** (V2) | Computes edges with fixed Sobel filters and adds an edge-emphasis term at two detection-head scales, again steered by D and again starting at strength 0. | Detection head, 2 places | Yes |
| **CABW** (V3) | Class-aware box-loss weighting: during training only, it gives more weight in the box loss to classes the model finds hard. It adds **nothing** to the model, so the exported model is identical to the one without it. It is a **labelled replication** of a published idea, not a new module. Weights stay at 1 during a 3-epoch warm-up. | Training loss only | n/a |

Parameter counts (unfused, measured in [TR-003 §L3](../../test_reports/TR-003.md)): V0 2,461,861; V1 2,607,747; V2/V3/V4 2,628,907; V2c 2,483,021. GFLOPs at 640: V0 6.38, V1 6.93, V2 7.04, V2c 6.49. These are size measurements, not accuracy.

### 1.3 Versions and the 11 training configurations
All 11 files are in `configs/train/` (plus the shared recipe `common.yaml`).

| Config | Version | Purpose |
|---|---|---|
| `v0_baseline` | V0 | Unmodified YOLOv13n with 10 RUOD classes: the reference |
| `v1_lacfm_dc` | V1 | V0 + DE + LACFM-DC |
| `v1u_lacfm_dc_uncond` | V1-u | **Control:** same as V1 but LACFM-DC does not see D. Separates "extra layers" from "degradation information" |
| `v2_dcep` | V2 | V1 + DC-EdgePrior |
| `v2u_dcep_uncond` | V2-u | **Control:** DC-EdgePrior without D |
| `v2c_v0base_dcep` | V2c | **Contingency:** DC-EdgePrior on top of V0, used only if LACFM-DC is rejected at V1 close |
| `v2cu_v0base_dcep_uncond` | V2c-u | Contingency control |
| `v3_cabw` | V3 | V2 model + CABW loss (β = 0.5) |
| `v4_final` | V4 | Consolidated model (provisionally a copy of V2 + CABW; pruned by the close decisions) |
| `v4_loo_minus_dcep` | V4 LOO | Leave-one-out ablation: V4 without DC-EdgePrior |
| `v4_loo_minus_lacfm` | V4 LOO | Leave-one-out ablation: V4 without LACFM-DC |

### 1.4 How the modules hook into unmodified YOLOv13n
- **No upstream file is edited.** YOLOv13 is a git submodule pinned at `7328994` (`third_party/yolov13`). The project's patch register is empty ([architecture.md §6–7](../../architecture.md)).
- Every hook is added at run time when `import models` runs (`models/registry.py`): it registers the new module names so the YAML model files can use them, wraps the YAML parser so modules with two inputs (features X and degradation map D) parse correctly, and switches flash-attention off (it cannot be exported to ONNX).
- Each version is a YAML file in `configs/`. Inserting layers shifts layer numbers, so each YAML carries an explicit map that loads the COCO-pretrained YOLOv13n weights into the right layers (`models/weight_remap.py`). The remap fails loudly on any mismatch. Result for every config: **847 of 898 tensors loaded, 51 skipped** (the class-count-dependent detection-head tensors), as decided in [DEC-005](../decisions.md#dec-005) and measured in [TR-003](../../test_reports/TR-003.md) and [TR-006](../../test_reports/TR-006.md).
- One shared training recipe (`configs/train/common.yaml`); version files may set only the model, seeds, pretrained layout and CABW, and `training/config.py` enforces this so that versions are compared fairly.
- Every version must export to ONNX without flash-attention, FFT, deformable convolution or `grid_sample` ([DEC-004](../decisions.md#dec-004), [DEC-007](../decisions.md#dec-007)).

---

## 2. How it was done

### 2.1 The agent team
The work was done by one **orchestrator** (the main Claude Code session) and four specialised agents. Agents cannot talk to the user or to each other directly; the orchestrator relays every message, question and approval.

| Agent | Role | Writes to |
|---|---|---|
| Research | Literature, overlap with published work, module specs (REC), **performance targets (TGT)**, hypotheses | `docs/research/` |
| Development | Implements exactly the approved spec; fixes bugs | `models/`, `configs/`, `training/`, `scripts/`, … |
| Testing | Tests at levels L1–L3, ONNX checks, data audits, bug reports with full traces | `tests/`, `evaluation/`, `docs/test_reports/` |
| Tracking | Records everything: decisions, risks, loops, messages, traceability, reports | `docs/tracking/`, `docs/paper/` |

### 2.2 Pipeline and loops
Each version goes Research → Development → Testing → Close ([CLAUDE.md §2](../../../CLAUDE.md)). Test levels: **L1** unit tests, **L2** whole-model graph tests, **L3** smoke training on a small real RUOD sample (train/val images only).
- **Loop A (defect loop):** Testing files a BUG with the failing command and trace → Development commits a FIX for that bug only → Testing re-runs the whole regression. Cap: 5 cycles per bug. In Phase 1 every bug closed in **1 cycle** ([loops.md](../loops.md)).
- **Loop B (performance loop):** if a version misses its frozen target on the validation split, Research finds the root cause; at most 3 iterations, then the user decides. **Loop B has not started**: it needs GPU training results ([DEC-004](../decisions.md#dec-004)).
- **L3 policy ([DEC-019](../decisions.md#dec-019)):** after TR-003, L3 runs use a **quick smoke** (32 train/val images, image size 320, a few iterations) to save time; the full 11-config L3 runs once at the end unless nothing relevant changed (Case A, see the box above).

### 2.3 Communication and records
- Messages go into per-agent inboxes in `docs/comms/` (format `MSG-###`), and every message is copied to Tracking. Messages MSG-001…MSG-067 (MSG-055 announced this report; MSG-063 the 2026-12-18 records clean-up; MSG-067 the L0 completion) are indexed in [comms_index.md](../comms_index.md).
- **Decisions** are logged as `DEC-###` with options, evidence and who decided ([decisions.md](../decisions.md)). Decisions made by an agent under the autonomous-run rule are marked "agent decision, needs user review" (§5).
- **Targets were frozen before any code was written** (2026-12-16, [FRZ-001](../targets_vs_results.md#freeze-2026-12-16)). The frozen file is protected by a SHA256 checksum; two later edits changed wording and links only, never values ([FRZ-001-A1](../targets_vs_results.md#frz-001-a1), [FRZ-001-A2](../targets_vs_results.md#frz-001-a2); current SHA256 `da0a42f3…69`).
- A **traceability matrix** follows each requirement from research gap to spec, target, decision, commit, bug/fix and test report ([traceability.md](../traceability.md)). Risks: [risks.md](../risks.md) (RISK-001…RISK-015). Approvals: [approvals.md](../approvals.md). Paper-ready notes: [docs/paper/](../../paper/paper_ledger.md).

### 2.4 Tools and environment ([tech_inventory.md](../tech_inventory.md))

| Item | Value |
|---|---|
| Machine | Windows 11 laptop, AMD Ryzen 5 7520U, **no NVIDIA GPU** |
| Where Python runs | **WSL2, Ubuntu 26.04** (all Python runs in Linux, none on Windows) |
| Python environment | `.venv-linux` in the repo (uv, Python 3.11.18), **CPU-only PyTorch 2.2.2**, torchvision 0.17.2, Ultralytics 8.3.63 (the YOLOv13 fork, installed from the submodule), onnx 1.14.0, onnxruntime 1.15.1, pytest 8.2.2 |
| How commands are run | Only through `bash scripts/wsl.sh <command>` (added by FIX-006). It passes arguments unchanged and returns the real Linux exit code |
| Provenance | Every training run writes a manifest with the git commit and a `dirty` flag; training refuses to start on a modified tree. Every L3 manifest in TR-003 and TR-006 records `dirty = false` |
| Pretrained weights | COCO `yolov13n.pt`, SHA256 checked at start (`66530350…d6b7`) |
| Licence | AGPL-3.0, matching YOLOv13 ([DEC-010](../decisions.md#dec-010)) |

---

## 3. Test evidence

| TR | Date | Commit tested | What | Result |
|---|---|---|---|---|
| [TR-001](../../test_reports/TR-001.md) | 2026-12-17 | `cf6ad52` (dirty tree) | First L1 + L2 run, ONNX export of 8 model graphs | **FAIL**: 241 tests, 222 passed, 5 failed, 14 errors, all from one cause (BUG-001). L1 87/87; L2 135/154. ONNX 8/8 PASS |
| [TR-002](../../test_reports/TR-002.md) | 2026-12-17 | `6b82802` | Loop A retest of BUG-001 | **PASS**: 244/244 (L1 87, L2 157). BUG-001 closed |
| [TR-003](../../test_reports/TR-003.md) | 2026-12-18 | `95fdb01` (gate commit) | **Full gate: L1 + L2 + full L3 (11 configs) + resume + ONNX** | **PASS**: L1 128 + L2 176 = 304/304; **full L3 11/11** (160 train / 40 val images, 1 epoch each), all manifests clean; resume 26/26; ONNX 8/8 model graphs and 11/11 trained checkpoints (checkpoints under the [DEC-018](../decisions.md#dec-018) rule); a "discrimination" test showed the check still catches deliberately corrupted models. BUG-002/005/006/007/008 closed |
| [TR-004](../../test_reports/TR-004.md) | 2026-12-18 | `5092798` | Tests for the GPU pre-flight script `check_gpu_env.py`; quick-smoke path (V0) | **PASS**: 368/368; on this PC the script correctly reports "no GPU" (exit 2); V0 quick smoke exit 0 |
| [TR-005](../../test_reports/TR-005.md) | 2026-12-18 | `c5f762c` | RUOD leakage audit (data only, no model) | **PASS**: 8/8 audit tests; counts in §6 |
| [TR-006](../../test_reports/TR-006.md) | 2026-12-18 | `e7f2a29` | **Final regression: L1 + L2 + quick smoke (11 configs)**, Case A | **PASS**: L1 198 + L2 178 = **376/376**; quick smoke **11/11** exit 0, all manifests clean, remap 847/898 |
| [TR-007](../../test_reports/TR-007.md) | 2026-12-18 | `e8b0c1b` (adds only `tests/test_cabw_e2e.py` and an opt-in `--run-l3` marker) | **CABW end to end** (after the user rejected [DEC-020](../decisions.md#dec-020)): V3 and V4 config copies with warm-up 0, one quick-smoke epoch each; V0/V1/V2 run to confirm they write no CABW log; L1 + L2 regression | **PASS**: e2e 7/7 (exit 0, 426 s): V3 and V4 class weights moved away from 1.0 for **10 of 10 classes** (range 0.5–1.5, the clamp bounds); unchanged V3 (warm-up 3) stays at 1.0; V0/V1/V2 write no `cabw_log.csv`. L1 198 + L2 179 = **377 passed**, 6 skipped (the opt-in e2e tests). No bug |
| [TR-008](../../test_reports/TR-008.md) | 2026-12-18 | `0d31f58` (changes only comments and the parity-rule label string in `scripts/export_onnx.py`; [IF-018](../status.md#if-018)) | Re-test after the label fix: L1 + L2 regression; ONNX export of the V0 model graph and of the V0 and V4 smoke checkpoints, plus the discrimination test | **PASS**: 383 collected, **377 passed**, 6 skipped (opt-in), exit 0; ONNX 5/5 exit 0, every parity number and file size **identical to TR-003**; the reports now label the rule "V4-AC2 as amended by DEC-018 (accepted by the user 2026-12-18)"; `git.dirty = false`. No bug. Filed `054973b` |
| [TR-009](../../test_reports/TR-009.md) | 2026-12-18 | `3af5ac2` (adds only `evaluation/l0_dataset_checks.py` and its tests) | **L0 dataset validation, completed** (data only, no model): decode every image, check every label, per-class counts, train–val duplicates; licence record referenced | **PASS**: 14,000/14,000 images decode; 74,904 label lines, **0 violations**; per-class counts recorded (largest/smallest class 4.95× overall); **0** exact and **0** near-duplicate train–val pairs; licence record says "licence unconfirmed". New tests 25/25; L1+L2 401 passed (one live-tree test skipped because a file was edited during the run; re-run on a clean tree passed). No bug. Filed `2762c0e` |

- **TR-003 is the final full L3** (all 11 configs, full smoke sample). **TR-006 is the final regression.** Resume and ONNX checks were not repeated in TR-006 because the code did not change after TR-003 (Case A); their evidence is TR-003.
- **TR-007** changed only `tests/`; no file under `models/`, `training/` or `configs/` changed, so **DEC-019 Case A still holds** and no full L3 rerun was needed (`git diff --name-only 95fdb01 HEAD -- models training configs` empty, re-checked by Tracking at `637d3df`). The V3/V4 smoke runs in TR-007 used temporary copies of the configs (warm-up 0) written outside the repository.
- **TR-008** changed only `scripts/export_onnx.py` (a label); Case A still holds (`git diff --name-only 95fdb01 HEAD -- models training configs` empty at `0d31f58` (Testing) and `054973b` (Tracking)).
- **Dataset check (L0): PASS, complete.** [TR-009](../../test_reports/TR-009.md) ran the checks that the earlier scoped sign-off ([TR-003 #l0-signoff](../../test_reports/TR-003.md#l0-signoff)) did not cover: every image decodes, every label is valid, per-class counts over all three splits, and no train–val duplicates. The RUOD source record exists (`data/README.md`), and its licence status is **"licence unconfirmed"** (§6). The G1 data gate is therefore passed without restriction ([TR-003 #l0-complete](../../test_reports/TR-003.md#l0-complete)).
- **Smoke runs are not results.** One epoch on 24–160 images tells us only that the code runs; their detection metrics are deliberately not reported anywhere.

---

## 4. Bugs found and fixed

| Bug | Severity | Problem (plain words) | Fix | Status |
|---|---|---|---|---|
| [BUG-001](../../comms/inbox/development.md#bug-001) | Blocker | Loading COCO weights into a 10-class model failed: 51 head tensors change shape with the number of classes, not 6 as the spec assumed | FIX-001 `6c364be`, rule set by the user in [DEC-005](../decisions.md#dec-005) | **CLOSED** ([TR-002](../../test_reports/TR-002.md)) |
| [BUG-002](../../comms/inbox/development.md#bug-002) | Blocker | Evaluation after training crashed (`TypeError`) because an upstream function returns nothing | FIX-002 `9a3a3a2` | **CLOSED** ([TR-003](../../test_reports/TR-003.md)) |
| [BUG-003](../../comms/inbox/development.md#bug-003) | Major | Kaggle notebook: the test-evaluation session cannot find the run folder of a finished checkpoint | none | **DEFERRED** (Kaggle paused, [DEC-011](../decisions.md#dec-011); fallback only, [DEC-013](../decisions.md#dec-013)) |
| [BUG-004](../../comms/inbox/development.md#bug-004) | Minor | Kaggle `fetch.sh` does not check some conditional output files | none | **DEFERRED** (as BUG-003) |
| [BUG-005](../../comms/inbox/development.md#bug-005) | Minor | Per-epoch λ and CABW log files got a duplicate last row; resume produced epochs `[0, 1, 1]` | FIX-005 `e66d623` | **CLOSED** ([TR-003](../../test_reports/TR-003.md)) |
| [BUG-006](../../comms/inbox/development.md#bug-006) | Major (process) | The way commands were sent from Windows into WSL could report the wrong exit code (it printed success when the command had failed) and could mangle quoted arguments | FIX-006 `3f5fc22`: the `scripts/wsl.sh` wrapper | **CLOSED** ([TR-003](../../test_reports/TR-003.md)) |
| [BUG-007](../../comms/inbox/development.md#bug-007) | Major (provenance) | The "modified tree" flag was wrongly raised by Windows line-ending differences in the YOLOv13 submodule | FIX-007 `6ea9257`: `scripts/setup_repo.sh` + line-ending-aware dirty check | **CLOSED** ([TR-003](../../test_reports/TR-003.md)) |
| [BUG-008](../../comms/inbox/development.md#bug-008) | Major | ONNX check failed for all 11 trained checkpoints: box outputs differed by 0.0030–0.0057 px, above the 0.001 absolute tolerance | FIX-008 `bac7448` + `5bf1070`: compare against the BN-fused model, with a relative + absolute tolerance per [DEC-018](../decisions.md#dec-018) | **CLOSED** ([TR-003](../../test_reports/TR-003.md)); unconditional since the user accepted DEC-018 on 2026-12-18 ([Addenda](#addendum)) |

No bug needed more than one Loop A cycle (cap 5), so no escalation was needed ([loops.md](../loops.md#loop-a-closure-2026-12-18)). After TR-006 there is **no open bug** apart from the deferred Kaggle bugs BUG-003 and BUG-004.

---

## 5. Decisions (DEC-001 … DEC-022)

"User" = decided by the user (including the decisions the user pre-approved in the autonomous-run instruction of 2026-12-18). **Agent** = decided by the orchestrator under the autonomous-run rule. Both agent decisions (DEC-018, DEC-020) have since been reviewed by the user (2026-12-18); **none is open** ([Addenda](#addendum)).

| DEC | By | Decision (one line) | Status |
|---|---|---|---|
| [DEC-001](../decisions.md#dec-001) | User | RUOD is the only dataset; no cross-dataset evaluation | Active |
| [DEC-002](../decisions.md#dec-002) | User | Run everything locally on this PC | Superseded by DEC-004 |
| [DEC-003](../decisions.md#dec-003) | User | Standing approvals: venv installs, downloads (code, weights, RUOD), val = 15 % of train with a fixed seed, test once per version, smoke runs | Active (amended by DEC-004) |
| [DEC-004](../decisions.md#dec-004) | User | Deliverable = tested code + training handover; no full training on this PC; every version must export to ONNX | Active |
| [DEC-005](../decisions.md#dec-005) | User | COCO → 10-class weight remap: load every shape-matching tensor, skip only the class-count-dependent head tensors (51) | Active |
| [DEC-006](../decisions.md#dec-006) | User | Train image `008431.jpg`: neutralise its EXIF rotation so image and boxes agree; split unchanged | Active (verified by tests in TR-003) |
| [DEC-007](../decisions.md#dec-007) | User | Raspberry Pi and demo app out of scope; ONNX rule kept | Active |
| [DEC-008](../decisions.md#dec-008) | User | Definition of "Phase 1 complete" | Amended by DEC-011 |
| [DEC-009](../decisions.md#dec-009) | User | Tracking keeps paper-ready records and drafts the paper at the end | Active |
| [DEC-010](../decisions.md#dec-010) | User | Licence AGPL-3.0 | Active |
| [DEC-011](../decisions.md#dec-011) | User | Pause all Kaggle work; current gate "model build & test complete" | Active |
| [DEC-012](../decisions.md#dec-012) | User (guide) | Keep option C for now; keep or drop each module later by Loop B against the frozen targets | Active |
| [DEC-013](../decisions.md#dec-013) | User | Training will run on a campus GPU; the Kaggle package is a fallback draft only | Active |
| [DEC-014](../decisions.md#dec-014) | User | albumentations is excluded from every training environment | Active |
| [DEC-015](../decisions.md#dec-015) | User | Δ targets are in mAP percentage points (wording only; values unchanged) | Active |
| [DEC-016](../decisions.md#dec-016) | User | Clean test subset = official test minus exact and near-duplicates of train/val, fixed before any test evaluation | Active (counts in §6) |
| [DEC-017](../decisions.md#dec-017) | User | Epochs and batch size deferred until the campus GPU is known; then one value for all versions | Active (deferred) |
| [DEC-018](../decisions.md#dec-018-accepted) | Agent → **User (accepted 2026-12-18)** | ONNX check for trained checkpoints: compare with the BN-fused model, pass if `allclose(rtol=1e-3, atol=1e-5)`. Chosen **after** the 1e-3 absolute check failed (disclosed as [N-12](../../paper/negative_results.md#n-12)). BUG-008 closed unconditionally | **Accepted** by the user; active ([Addenda](#addendum)) |
| [DEC-019](../decisions.md#dec-019) | User | L3 policy: quick smoke by default; full 11-config L3 once at the end unless Case A | Active (**Case A applied**) |
| [DEC-020](../decisions.md#dec-020) | Agent → **User (rejected 2026-12-18)** | Proposed: accept as a documented limitation that no smoke run exercises CABW after its 3-epoch warm-up ([RISK-013](../risks.md#risk-013)). The user rejected this and asked for a test instead | **Rejected → tested ([TR-007](../../test_reports/TR-007.md) PASS, no bug)** ([Addenda](#addendum)) |
| [DEC-021](../decisions.md#dec-021) | User | The WSL allow-rules in `.claude/settings.json` (added by the user) are approved; no agent edits that file | Active |
| [DEC-022](../decisions.md#dec-022) | User | Version gating: V2+ code is provisional until V1 results; each version's targets are frozen before its own training (already true) | Active |

No other DEC is marked as an agent decision ([decisions.md](../decisions.md)). No agent decision awaits review.

---

## 6. Dataset findings (RUOD)

- **Split (frozen, [DEC-003](../decisions.md#dec-003)):** train **8,330** / val **1,470** / test **4,200**. Val is 15 % of the official 9,800 training images, chosen with seed 0 and **near-duplicate-aware grouping** (images that look almost identical are kept on the same side), so train and val share no exact duplicates ([methods_log.md](../../paper/methods_log.md)). The split files are committed in `configs/splits/` with SHA256 checksums (e.g. `ruod_train.txt` `79d474ae…0aac2c`, `ruod_val.txt` `90335af9…86cd7b2fa`, `ruod_test.txt` `05821b3b…145a6e876`; full values in [TR-005](../../test_reports/TR-005.md)).
- **EXIF fix ([DEC-006](../decisions.md#dec-006)):** one training image (`008431.jpg`) was stored rotated by a camera tag while its boxes were in the unrotated frame. The tag was neutralised so image and boxes agree; no image was dropped and the split did not change. Regression tests pass ([TR-003](../../test_reports/TR-003.md)).
- **Leakage audit ([TR-005](../../test_reports/TR-005.md)):** of the 4,200 official test images, **887 (21.1 %)** have an exact or near duplicate in our train or val set: **887 = 0 exact-only + 538 near-only + 349 both** (every byte-identical copy is also a near-duplicate). Of the 405 byte-identical test/train pairs, **224 (55.3 %) carry different labels** in RUOD's own annotations (checked against the original COCO files).
- **Clean test subset ([DEC-016](../decisions.md#dec-016)):** 4,200 − 887 = **3,313** images, listed in `evaluation/clean_test_subset/ruod_test_clean.txt`, frozen by SHA256 `7ad940f5bb4bb37155d5b678acc8eaa830d4064a9da0386a726c7a1dec87de68`. It is a **secondary** analysis; the official 4,200-image test set stays the primary one.
- **Dataset validation (L0, [TR-009](../../test_reports/TR-009.md)):** all 14,000 images decode, all 74,904 boxes are valid, and train and val share **no** exact or near-duplicate images (so the duplicates above concern test only). The classes are unevenly represented: from fish (13,091 boxes) down to jellyfish (2,645), a ratio of 4.95; on val the ratio is 7.14 and jellyfish has only 201 boxes in 91 images (full table: [TAB-12](../../paper/figures_tables.md#tab-12)). These are counts only; no model effect is claimed.
- **Licence: unconfirmed** ([data/README.md](../../../data/README.md), [dataset_source_record.md](../../research/dataset_source_record.md), [RISK-015](../risks.md#risk-015)). The official repository's Apache-2.0 file covers the repository, not stated for the dataset; the download mirror states no licence. RUOD is used for academic research, cited, and not redistributed.
- **Status as a contribution: CANDIDATE only.** Research's first search found no earlier RUOD leakage analysis, but the search is incomplete ([GAP-005](../../research/research_gap_analysis.md#gap-005), UNCERTAIN; [I-5](../../paper/paper_ledger.md#i-5)). It must not be called "first" or a contribution until the fuller search is done.

---

## 7. What is NOT done or NOT tested

- **No GPU training and no test-set evaluation of any model.** There are **no accuracy or speed numbers** for any version. Nothing in this report shows that any module improves detection.
- **L4 (controlled training runs) and Loop B are deferred** to the campus GPU ([DEC-004](../decisions.md#dec-004), [DEC-013](../decisions.md#dec-013)). No version can be "closed" yet.
- **CABW: accuracy effect only (needs GPU).** The code path is now tested end to end: with warm-up 0, one quick-smoke epoch of V3 and of V4 moved all 10 class weights away from 1.0, and V0–V2 write no CABW log ([TR-007](../../test_reports/TR-007.md)). Whether the reweighting **improves detection** is not measured and needs L4 on the GPU ([RISK-013](../risks.md#risk-013)). The two V4 leave-one-out configs were not run with warm-up 0 (same code path). The epoch-3 check in the first V3 GPU run stays as a run-time confirmation (README_TRAINING §G4.2 item 3).
- **`check_gpu_env.py` GPU success path:** only tested with simulated GPUs; on this PC it correctly reports "no GPU" ([TR-004](../../test_reports/TR-004.md)).
- **CUDA install options** in README_TRAINING §G2.3 (cu121, cu118, cu128 for RTX 50xx) are **not verified** on any GPU.
- **Kaggle:** paused; the package is an **untested draft** with two deferred bugs ([DEC-011](../decisions.md#dec-011)).
- **Raspberry Pi deployment and the demo app:** out of scope ([DEC-007](../decisions.md#dec-007)).
- **Not covered by smoke tests:** multi-seed variance, GPU/mixed-precision behaviour, full 640-pixel training, the V4 ONNX parity check on 20 fixed val images, latency targets ([TR-003 verdict](../../test_reports/TR-003.md)).
- **Dataset licence not confirmed:** no explicit licence or terms of use for the RUOD images and annotations were found (§6, [RISK-015](../risks.md#risk-015)). The project uses RUOD for academic research with citation and does not redistribute it. *(The earlier item "Dataset checks not done" was closed by [TR-009](../../test_reports/TR-009.md); see the [Addenda](#addendum).)*

---

## 8. Next steps on the campus GPU, and open questions

### 8.1 Steps, in order ([README_TRAINING.md](../../../README_TRAINING.md))
1. **Set up and run `scripts/check_gpu_env.py`** (§G2, §G4); it must pass before any training. Record GPU model, VRAM, driver, CUDA and PyTorch.
2. **Prepare the data** (`download_ruod.py` → `prepare_ruod.py`, which reuses the committed split; §G3).
3. **Decide epochs and batch size** once for all versions (DEC-017), then **run the training plan** (§P): wave 1 = V0, V1, V1-u × seeds 0, 1, 2; later waves only after each close decision.
4. **Return results in the results template** (`handover/results_template/`, §G8 and §R).
5. **Compare with the frozen targets on the validation split** ([targets_vs_results.md](../targets_vs_results.md)); run Loop B (max 3 iterations per version) where a target is missed.
6. **Evaluate on the test split once per version**, at close, plus the secondary clean-subset analysis (DEC-016).

Frozen targets in brief (the frozen file governs): V1 must gain ≥ +0.5 mAP50:95 points over V0 and ≥ +0.3 over V1-u; V2 ≥ +0.3 over its base and ≥ +0.2 over V2-u; V3 ≥ +1.0 on the hard-class mean without losing more than 0.1 overall; V4 within 0.2 of the best closed version, with CPU latency ≤ 1.25 × V0 and ONNX size ≤ 1.10 × V0 ([TGT-V0…V4](../../research/performance_targets.md)).

### 8.2 Open questions for the guide
*(The two review items for DEC-018 and DEC-020 were removed on 2026-12-18 after the user decided both; see the [Addenda](#addendum).)*

1. **Epochs and batch size** ([DEC-017](../decisions.md#dec-017), [RISK-009](../risks.md#risk-009)): one value for all versions, decided once the GPU is known. The placeholders are 300 epochs / batch 32.
2. **Campus GPU specification:** model, VRAM, CUDA driver and PyTorch version are unknown; they decide the install option and whether batch 32 fits.
3. **Prior-work search for the leakage audit ([I-5](../../paper/paper_ledger.md#i-5), [GAP-005](../../research/research_gap_analysis.md#gap-005)):** a fuller search (Google Scholar, citations of the RUOD paper, the RUOD-R full text) before it can be claimed as a contribution.
4. **Two unread related papers ([RISK-007](../risks.md#risk-007)):** institutional access is needed to rule out a closer overlap with V1/V2 ([IF-002](../status.md#if-002)).

*(Former items 5 and 6 were resolved on 2026-12-18 and removed; see the [Addenda](#addendum): version gating → [DEC-022](../decisions.md#dec-022); `wsl` allow-list → [DEC-021](../decisions.md#dec-021); G1 sign-off wording → [TR-003 #l0-signoff](../../test_reports/TR-003.md#l0-signoff).)* **Nothing else is outstanding in Phase 1.**

---

<a id="addendum"></a>
## Addenda (dated)
*Until 2026-12-18 the body above was unchanged and these addenda recorded later events. On 2026-12-18 (after the DEC-020 outcome) the body was updated in the places a reader looks first (header, summary paragraph, §3 TR-007 row, §4 BUG-008 status, §5 DEC-018/DEC-020 rows, §7 CABW and export-label items, §8.2 open questions). The superseded original wording is quoted below so it stays traceable.*

- **2026-12-18 (Tracking):** [DEC-018](../decisions.md#dec-018-accepted) was **ACCEPTED by the user on 2026-12-18** ("Decisions: DEC-018 ACCEPTED (Tracking: log it, close BUG-008)"), and **[BUG-008](../../comms/inbox/development.md#bug-008) is closed unconditionally**. The trained-checkpoint ONNX parity rule (`allclose(rtol=1e-3, atol=1e-5)` against the BN-fused model; REC-006 V4-AC2 amended accordingly) is now user-approved. The body's "REVIEW NEEDED" marks for DEC-018 (§5 table, §8.2 item 1) are superseded by this line. [DEC-020](../decisions.md#dec-020) is still awaiting the user's decision. No code changed ([MSG-056](../../comms/broadcast.md#msg-056)).
- **2026-12-18 (Tracking) — DEC-020 rejected, then fixed by a test.** The user **rejected** [DEC-020](../decisions.md#dec-020) and asked for a test now. User's words: "DEC-020: REJECTED as a limitation. Fix now, as you recommended: Add a test that runs V3's config with CABW warm-up = 0 for one quick-smoke epoch, and asserts that the class weights in cabw_log.csv move away from 1.0 (and that V0–V2 have no CABW log at all). Do the same for V4, since it includes CABW. If the config-file route doesn't work as described, stop and tell me before changing training/. If the test exposes a real bug: Loop A fix → full 11-config L3 → new TR. Update FINAL_PHASE1_REPORT (and the PDF) with the outcome. Commit and push."
  - **Route:** the config-file route worked. `tests/test_cabw_e2e.py` (commit `e8b0c1b`, committed before any run) writes temporary copies of the configs outside the repository with `cabw.warmup_epochs: 0` and runs the normal `training/train.py --smoke` entry point. No file under `models/`, `training/` or `configs/` changed.
  - **Result: [TR-007](../../test_reports/TR-007.md) PASS** (filed `2c70be4`): e2e 7/7, exit 0, 426 s. V3 and V4 at warm-up 0: `cabw_log.csv` written, **all 10 class weights ≠ 1** (min 0.5, max 1.5). The V3 and V4 logs are byte-identical because the provisional V4 model YAML is a comment-only copy of V2's. Unchanged V3 (warm-up 3): all weights 1.0 after 1 epoch. V0, V1, V2 actually run: no `cabw_log.csv`, no `cabw_state.pt`, no CABW attach line. The V4 leave-one-out configs were not run with warm-up 0. L1 198 + L2 179 = 377 passed, 6 skipped (opt-in e2e), exit 0.
  - **No bug**, so no Loop A and no full L3 rerun. **DEC-019 Case A still holds** (`git diff --name-only 95fdb01 HEAD -- models training configs` empty; re-checked by Tracking at `637d3df`).
  - **Remaining gap ([RISK-013](../risks.md#risk-013), reduced):** only CABW's effect on accuracy is untested; it needs L4 on the GPU.
  - Wording follow-ups: RESEARCH_SUMMARY v1.3, architecture_research v0.3.3 (Research, [MSG-059](../../comms/inbox/tracking.md#msg-059)); README_TRAINING §G4.2 item 3 now a run-time confirmation and §G6 "accepted" (Development, [MSG-058](../../comms/inbox/tracking.md#msg-058)); TR-003 addendum (Testing, [MSG-057](../../comms/inbox/tracking.md#msg-057)); all in `637d3df`/`2c70be4`.
- **Original wording superseded on 2026-12-18 (quoted for traceability):**
  - §5 intro: "**Agent** = decided by the orchestrator under the autonomous-run rule; **these need your review.**"
  - §5 DEC-018 row: "**Agent — REVIEW NEEDED** | … **BUG-008's closure depends on it** | Active, awaiting user review".
  - §5 DEC-020 row: "**Agent — REVIEW NEEDED** | Accept as a documented limitation that no smoke run exercises CABW after its 3-epoch warm-up (RISK-013); checked instead on the first V3 GPU run (README_TRAINING §G4.2 item 3) | Active, awaiting user review".
  - §4 BUG-008 status: "**CLOSED, conditional** on the user's review of DEC-018 (TR-003)".
  - §7 CABW item: "**CABW end to end:** its weighting logic is unit-tested with warm-up 0 (`tests/test_cabw.py`), but no training run reached epoch 3, so the weights never left 1.0 in a real run (RISK-013, DEC-020)."
  - §8.2 items 1–2: "**Review DEC-018** (ONNX parity tolerance for trained checkpoints). If rejected, BUG-008 reopens; only the tolerance and the 11 checkpoint checks are re-run." and "**Review DEC-020** (CABW warm-up limitation). If rejected, a test-only warm-up override is added; that changes `training/`/`configs/`, so a full 11-config L3 is needed again (DEC-019 Case B)." (The second prediction did not come true: the test used temporary config copies, so Case A held.) Items 3–8 were renumbered 1–6.
  - Summary paragraph: "The final automated test run passed 376 of 376 unit and graph tests and 11 of 11 quick smoke runs (TR-006)."
- <a id="addendum-2026-12-18-cleanup"></a>**2026-12-18 (Tracking) — small items closed; records brought up to date (user-approved task).** User's words (relayed by the orchestrator): "IF-018: fix the stale DEC-018 label in the ONNX export script. IF-016: add a formal PASS line to the dataset check report. settings.json WSL rule: APPROVED by me (I added it myself). Log it as a DEC. MSG-017 §3: answered. V2+ code is provisional until V1 results; each version's targets are frozen before its own training (already true). Log it and close."
  - **IF-018 closed.** Development changed only comments and the label string in `scripts/export_onnx.py` (`0d31f58`). [TR-008](../../test_reports/TR-008.md) PASS (filed `054973b`): L1 + L2 377 passed, 6 opt-in skipped, exit 0; ONNX V0 graph + V0/V4 checkpoints + discrimination 5/5 exit 0, numbers identical to TR-003; new label in the reports. No bug; Case A holds.
  - **IF-016 closed.** Testing added "L0 dataset validation: PASS" to TR-003 as a scoped addendum (no new check run); the items it does not cover are listed in §3 and §7.
  - **New user decisions:** [DEC-021](../decisions.md#dec-021) (`.claude/settings.json` WSL allow-rules, added and approved by the user) and [DEC-022](../decisions.md#dec-022) (version gating; answers MSG-017 §3).
  - **Body changes:** header "Code state described" (now `054973b` as the last verified code/test commit; the final pushed hash is kept in RESUME_HERE/status because a report cannot contain its own commit hash); summary paragraph (TR-008 sentence); §2.3 message range; §3 TR-008 row and two notes; §5 heading and DEC-021/DEC-022 rows; §7 and §8.2 as quoted below. The verdict is unchanged; no new result or claim was added.
  - **Original wording superseded on 2026-12-18 (quoted for traceability):**
    - Header "Code state described": "`main` at `a23878d` (pushed; GitHub == local, verified by the orchestrator). Last code tested: `e7f2a29` (TR-006). Final full L3 gate: `95fdb01` (TR-003)".
    - §7: "**G1 (data) gate** is not formally signed off: the evidence exists in TR-003/TR-005, but no TR states "L0 dataset validation PASS" (IF-016)." and "**Stale label in `scripts/export_onnx.py`** (lines 54 and 56): the `PT_PARITY_RULE` label still says "DEC-018 (agent decision, needs user review)", … left for the next approved code change (low priority, IF-018)."
    - §8.2 item 5: "**Version gating (MSG-017):** V2–V4 code was written before V1 closed, at the orchestrator's request; the guide may confirm this is acceptable (training still follows the version gates)."
    - §8.2 item 6: "**Housekeeping (user only):** adding `wsl` to the command allow-list in `.claude/settings.json` (agents may not edit their own permissions); formal G1 sign-off wording (IF-016)."
    - §5 heading: "Decisions (DEC-001 … DEC-020)"; §2.3: "Messages MSG-001…MSG-055 (this report's announcement)".
- <a id="addendum-2026-12-18-l0"></a>**2026-12-18 (Tracking) — L0 dataset validation completed ([TR-009](../../test_reports/TR-009.md)).** User's request (relayed by the orchestrator): "Before the GPU phase, run the 5 missing L0 dataset checks (CPU only, no model, no changes to models/, training/ or configs/) … File the result as a TR and update the L0 PASS line. Commit and push."
  - **Result: [TR-009](../../test_reports/TR-009.md) PASS** (Testing, run at `3af5ac2`, `git.dirty = false`, exit 0, 881 s; filed `2762c0e`): split membership 8,330 / 1,470 / 4,200 with 0 missing or orphan files; 14,000/14,000 images decode; 74,904 label lines with 0 violations (info only: 3,075 box edges outside [0, 1] by ≤ 5e-7 from rounding, 2 boxes under 1 px); per-class counts (max/min 4.95 overall, 7.14 on val); 0 exact and 0 near train–val pairs; split unchanged. Licence/source record by Research (`61b2c85`) and Development (`a574e82`): **licence unconfirmed**. TR-003 annotated [#l0-complete](../../test_reports/TR-003.md#l0-complete); TR-008's broken MSG-061 link fixed.
  - **Gate effect:** G1 Data is now passed without the earlier scope restriction ([IF-016](../status.md#if-016)). Nothing under `models/`, `training/`, `configs/` or `scripts/` changed; **DEC-019 Case A still holds** (`git diff --name-only 95fdb01 HEAD -- models training configs` empty at `2762c0e`, Tracking). New low risk [RISK-015](../risks.md#risk-015) (licence/redistribution). Process note [IF-019](../status.md#if-019): a file was edited during the L1+L2 run, so one live-tree test skipped; a clean-tree re-run passed.
  - **Body changes:** header Date and "Code state described" (one sentence); §2.3 message and risk ranges; §3 new TR-009 row and the L0 bullet; §6 two new bullets (L0 counts, licence); §7 dataset item. No new result or claim beyond TR-009 and the licence record; the verdict is unchanged.
  - **Original wording superseded on 2026-12-18 (quoted for traceability):**
    - §3: "**Dataset check (L0):** a dated addendum to TR-003 states **"L0 dataset validation: PASS"**, limited to the evidence it cites (split and box counts, split checksums, the EXIF fix, duplicate counts, the smoke sample). It does **not** cover: a documented source/licence record, per-class counts over the full splits, a decode check of every image, an independent check of class IDs and box bounds over all labels, or train–val near-duplicates ([TR-003 #l0-signoff](../../test_reports/TR-003.md#l0-signoff))."
    - §7: "**Dataset checks not done** (outside the scoped L0 PASS, [TR-003 #l0-signoff](../../test_reports/TR-003.md#l0-signoff)): a documented source/licence record for RUOD; per-class image and instance counts over the full train/val splits; a decode check of every image; an independent check of class IDs and box bounds over all labels; train–val near-duplicates."
    - Header Date: "2026-12-18 (body updated the same day after the user's decisions on DEC-018 and DEC-020, and again after the IF-018 fix / TR-008, the L0 sign-off and the user's DEC-021/DEC-022; original wording kept in the Addenda)"; §2.3: "Messages MSG-001…MSG-063 (MSG-055 announced this report; MSG-063 the 2026-12-18 records clean-up)" and "RISK-001…RISK-014".

- <a id="addendum-2026-12-18-docstring"></a>**2026-12-18 (Tracking) — header correction after the read-only Phase 1 gate status check.** User go-ahead (relayed by the orchestrator): "Yes, fix the download_ruod.py docstring, commit and push", then "Yes, fix the stale records, rebuild the PDF, commit and push".
  - **Fact recorded:** `6e08dff` (Development, [MSG-068](../../comms/inbox/tracking.md#msg-068)) replaced the docstring line "Status: written, not executed (RISK-006)" in `scripts/download_ruod.py` with "Status: executed 2026-12-17 (…)". Docstring text only; outside `models/`, `training/`, `configs/` (DEC-019 Case A unaffected: `git diff --name-only 95fdb01 HEAD -- models training configs` empty at `780f849`, Tracking); `py_compile` exit 0; no test references the script. `054973b` remains the last code/test-verified commit. Last orchestrator-verified push at the time of this addendum: `780f849`.
  - **Body change:** header "Code state described", one sentence. No new result or claim; the verdict is unchanged.
  - **Original wording superseded on 2026-12-18 (quoted for traceability):** header "Code state described": "*(2026-12-18: the later L0 dataset commits `3af5ac2` (a data-check tool under `evaluation/` and its tests) and `2762c0e` ([TR-009](../../test_reports/TR-009.md)) changed no model, training, config or script file.)*" — the words "or script file" were true for those two commits but could be read as covering all later commits; `6e08dff` changed a script file (docstring only).

---

## Links
- **Depends on:** [TR-001](../../test_reports/TR-001.md) · [TR-002](../../test_reports/TR-002.md) · [TR-003](../../test_reports/TR-003.md) · [TR-004](../../test_reports/TR-004.md) · [TR-005](../../test_reports/TR-005.md) · [TR-006](../../test_reports/TR-006.md) · [TR-007](../../test_reports/TR-007.md) · [TR-008](../../test_reports/TR-008.md) · [TR-009](../../test_reports/TR-009.md) · [TR-003 #l0-signoff](../../test_reports/TR-003.md#l0-signoff) · [TR-003 #l0-complete](../../test_reports/TR-003.md#l0-complete) · [RISK-015](../risks.md#risk-015) · [TAB-12](../../paper/figures_tables.md#tab-12) · [MSG-066](../../comms/inbox/tracking.md#msg-066) · [MSG-067](../../comms/broadcast.md#msg-067) · [DEC-021](../decisions.md#dec-021) · [DEC-022](../decisions.md#dec-022) · [MSG-062](../../comms/inbox/tracking.md#msg-062-copy) · [MSG-063](../../comms/broadcast.md#msg-063) · [decisions.md](../decisions.md) · [risks.md](../risks.md) · [loops.md](../loops.md) · [traceability.md](../traceability.md) · [targets_vs_results.md](../targets_vs_results.md) · [tech_inventory.md](../tech_inventory.md) · [status.md](../status.md) · [comms_index.md](../comms_index.md) · [architecture.md](../../architecture.md) · [README_TRAINING.md](../../../README_TRAINING.md) · [performance_targets.md](../../research/performance_targets.md) · [docs/paper/](../../paper/paper_ledger.md) · [MSG-054](../../comms/inbox/tracking.md#msg-054) · [MSG-057](../../comms/inbox/tracking.md#msg-057)…[MSG-059](../../comms/inbox/tracking.md#msg-059) · git `95fdb01`, `e7f2a29`, `a23878d`, `e8b0c1b`, `2c70be4`, `637d3df`, `6e08dff` · [MSG-068](../../comms/inbox/tracking.md#msg-068)
- **Used by:** the user and the guide; the PDF copy in `handover/for_guide/` (made by the orchestrator); [RESUME_HERE.md](../RESUME_HERE.md); [status.md](../status.md); [reports/README.md](README.md); the later RPT-final and paper draft ([DEC-009](../decisions.md#dec-009))
