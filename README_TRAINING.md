# AquaVision-X: training handover (for the external GPU trainer)

> **Status (2026-12-17): code complete for V0–V4; L1 + L2 tests pass; L3 smoke pending; no training run yet.**
> - [BUG-001](docs/comms/inbox/development.md#bug-001) (COCO → nc = 10 weight remap) is fixed by [FIX-001](docs/comms/inbox/testing.md#fix-001) (commit `6c364be`) under [DEC-005](docs/tracking/decisions.md#dec-005): every shape-matching COCO tensor is loaded, and only the nc-dependent Detect `cv3` classification branch is skipped. Testing measured **847 of 898 tensors loaded, 51 skipped** ([TR-002](docs/test_reports/TR-002.md)). Each run logs its own counts in `avx_remap_report.json`.
> - L1 + L2: **244/244 pass** ([TR-002](docs/test_reports/TR-002.md)). ONNX export: 8/8 graphs PASS ([TR-001](docs/test_reports/TR-001.md)).
> - **L3** (CPU smoke run on ≤ 200 RUOD train/val images) is **pending**. Do not start training until Tracking marks the version "handover-ready".
> - The Kaggle notebook and scripts (`handover/kaggle/`) are written and statically checked (JSON + syntax, `bash -n`, a dry-run render, and a mock `fetch.sh` test). **They have never run on Kaggle.**
>
> Nothing in this package is a result. Numbers marked **ESTIMATE** are planning guesses with their basis stated. Kaggle facts marked **VERIFY** come from an orchestrator web search on 2026-12-17 (mostly third-party sources). Check them on kaggle.com/docs at run time.

AquaVision-X studies small, ONNX-exportable additions to **YOLOv13n** for underwater detection on **RUOD only** ([DEC-001](docs/tracking/decisions.md#dec-001)). Your job: train each configuration for 3 seeds with an identical recipe, then return the files listed in [handover/results_template/README.md](handover/results_template/README.md). The package index is [handover/README.md](handover/README.md).

**Primary path: Kaggle notebooks** (§K, one T4 GPU per run, team accounts). **Secondary path: any Linux GPU machine** (§G). Both use the same commit, the same pinned environment and the same commands.

## 0. Open items (decide before the first run)

1. **Epochs 300 / batch 32** are orchestrator defaults, **pending user confirmation** ([RISK-009](docs/tracking/risks.md#risk-009), OPEN). They are single values in `configs/train/common.yaml`, so a change applies to every run. Whether batch 32 at 640 fits a 16 GB T4 without flash-attn is **not verified**. An OOM means a user decision for **all** runs, never a local workaround.
2. **Licence:** YOLOv13 is AGPL-3.0, and this code imports it. The project licence is not decided yet ([RISK-008](docs/tracking/risks.md#risk-008)).
3. **Version gating:** run **V0, V1 and V1-u** first. V2 and later configs exist but wait until Tracking closes the previous version (§P).
4. **Handover commit:** the notebook pins one 40-hex commit (`COMMIT`), and every run of every version uses it. It must contain the committed split files `configs/splits/` and the finished DEC-006 EXIF handling in `scripts/prepare_ruod.py` (in progress at the time of writing). Tracking announces the commit.
5. **Team accounts:** the user fills in the Kaggle usernames for accounts A, B, C… (§P.3).

---

## K. Kaggle path (primary)

### K0. Kaggle facts this package relies on

| Fact | Value used here | Status |
|---|---|---|
| GPU | **T4 ×2** (16 GB each). Several 2026 sources say the **P100 was retired on 15 Sep 2026**; an older Kaggle docs snapshot still lists it. | VERIFY |
| GPUs used | **One.** `training/train.py` refuses multi-GPU (DDP would drop the AVX options). The notebook sets `CUDA_VISIBLE_DEVICES=0`, so the second T4 stays idle. | by design |
| GPU type | Same type for every run. The notebook refuses any GPU other than `EXPECTED_GPU = "Tesla T4"` unless `ALLOW_OTHER_GPU=True`, which is recorded as a deviation. | by design |
| Session limit | about **12 h** per GPU session. | VERIFY |
| Weekly GPU quota | about **30 h per account** (sometimes more, depending on demand). The reset day is not officially documented; users report Saturday 00:00 UTC (unconfirmed). | VERIFY |
| Idle timeout | Interactive sessions stop after about 20 min idle (some sources say 60). So real runs must be **committed versions** ("Save & Run All"). `run.sh` → `kaggle kernels push` does exactly that. | VERIFY |
| `/kaggle/working` | about 20 GB. It is **saved as notebook output only for committed versions**. The notebook writes `runs/`, `avx_kaggle/` and the results tarball there. | VERIFY |
| `/kaggle/input` | read-only. Attached datasets and other notebooks' outputs appear here (the notebook searches it recursively, so the exact mount layout does not matter). | VERIFY layout |
| `/kaggle/temp` | unsaved scratch space (named in Kaggle's starter template). The notebook puts the repo clone, the venv and the dataset copy there (`WORK_ROOT`) and checks for ≥ 25 GB free. If it is missing or too small, set `WORK_ROOT` to another local path such as `/tmp/avx`. | VERIFY |
| Internet | must be **on** (clone, pip, weights). `run.sh` sets `enable_internet`. Kaggle may require a phone-verified account. | VERIFY |
| CPU / RAM | not assumed. The notebook records the CPU count and RAM. Few CPUs make YOLO training dataloader-bound (this enters the time ESTIMATE). | recorded |
| Output after an error or a hard 12 h stop | **not known** whether it is saved. The notebook therefore stops training itself after `TRAIN_BUDGET_H = 10.5` h, then packages normally. | VERIFY |
| Preinstalled Python packages | The Kaggle image ships its own (newer) torch, and probably `albumentations`. **Neither is used:** the notebook builds a separate venv (uv, Python 3.11.18) with the pinned torch 2.2.2+cu121. | by design |
| torch 2.2.2+cu121 on T4 (sm_75) | expected to work (cu121 wheels include sm_75). The notebook runs an fp16 matmul on the GPU and fails loudly with "no kernel image" if not. | checked at run time |
| torch 2.2.2+cu121 on P100 (sm_60) | expected but **not verified**. It is irrelevant if the P100 is retired, and in any case all runs must use one GPU type. | VERIFY |
| NVIDIA driver | must support CUDA 12.1 (driver ≥ 530). It is recorded in the manifest. | VERIFY |
| `kernel-metadata.json` | string booleans (`"true"`) as in the Kaggle API docs. `machine_shape` (accelerator choice) exists only in newer CLI versions, so `run.sh` adds it only with `--machine-shape`. | VERIFY |
| Zip uploads | Kaggle may auto-extract a zip uploaded as a dataset. The notebook handles the extracted folder, a zip, or the tar parts. | VERIFY |

### K1. One-time setup (per team member)

1. **Kaggle CLI** on your own machine (Linux, macOS or WSL): `pip install kaggle`. **Credentials** come from `KAGGLE_USERNAME` + `KAGGLE_KEY`, or from `~/.kaggle/kaggle.json` (`chmod 600`), created under Kaggle → Settings → API. **Never put credentials in the repo or the notebook.** `.gitignore` excludes `kaggle.json`, and the scripts refuse a credentials directory inside the repo. The notebook needs no credentials: the repo is public.
2. **Private RUOD dataset** (created once by one person, shared with everyone):
   - Recommended: upload the **two tar parts** `RUOD.tar.partaa` (2,097,152,000 B) and `RUOD.tar.partab` (1,616,302,080 B), about 3.46 GiB, as fetched by `scripts/download_ruod.py`. The notebook verifies their SHA256 against the committed `configs/data/ruod_checksums.json` before extracting. This is the only layout with an end-to-end checksum.
   - Also accepted: the extracted `RUOD/` folder **as is** (it must contain `RUOD_ANN/instances_{train,test}.json` and `RUOD_pic/{train,test}/`; the local copy is `data/raw/ruod/RUOD`, about 3.5 GB), or a zip of it. In this case only the annotation JSONs are checksummed.
   - In every layout, the notebook checks the annotation JSONs' SHA256 against `configs/splits/split_manifest.json` (`source_json_sha256`) **before** conversion. After conversion, it checks that the converted train/val/test image lists equal the committed split files.
   - Create it as **Private** (Kaggle → Datasets → New dataset). Then **share it with every team member's account** (dataset Settings → Sharing → add collaborators; VERIFY the menu names). Its `owner/slug` is the `--dataset` argument. RUOD's own licence terms apply. Do not make it public.
3. Clone this repo locally at the handover commit (`git clone --recursive https://github.com/Hasini-kovvuri/AquaVision-X.git`). The scripts render from your local checkout; Kaggle clones the public repo itself.

### K2. Start a run (session 1)

```bash
handover/kaggle/run.sh configs/train/v0_baseline.yaml 0 --account <your-kaggle-username> --dataset <owner>/<ruod-dataset-slug>
#   --commit <40-hex>   defaults to your local HEAD, which must be clean and pushed
#   --dry-run           renders into runs/external/kaggle_push/<slug>/ without pushing
```
This renders the notebook's parameters cell (`CONFIG`, `SEED`, `SESSION`, `RESUME_FROM`, `COMMIT`, `RUOD_DATASET`, `KAGGLE_ACCOUNT`, `KERNEL_SLUG`), writes a private, GPU-on, internet-on `kernel-metadata.json` with the dataset attached, and runs `kaggle kernels push`. The kernel slug is `avx-<config-name>-s<seed>-k<session>`, for example `avx-v0-baseline-s0-k1`.

What the notebook does (every step fails loudly; see [avx_train.ipynb](handover/kaggle/avx_train.ipynb)):
1. Checks the parameters, the GPU (`nvidia-smi`; expected T4; one GPU used) and the free disk.
2. Clones the repo `--recursive` and checks out `COMMIT`. It verifies HEAD, the YOLOv13 submodule (`7328994…`), a clean tree and the committed split files.
3. Builds a uv venv with Python 3.11.18. It installs `torch==2.2.2 torchvision==0.17.2` from the cu121 index **first**, then `requirements.txt` (the YOLOv13 fork in editable mode). Then it asserts torch `2.2.2+cu121`, one visible CUDA device, `USE_FLASH_ATTN is False`, `albumentations` and `flash_attn` **not** importable, and `ultralytics` imported from `third_party/yolov13`. Finally it writes `pip_freeze.txt`.
4. Downloads `yolov13n.pt` and checks its SHA256 (`6653…d6b7`).
5. Prepares RUOD from the private dataset with `scripts/prepare_ruod.py` (§K-data). It never passes `--recompute-split`.
6. Runs `training/train.py --config <cfg> --seed <s> --device 0` under `timeout` (`TRAIN_BUDGET_H`, default 10.5 h, then SIGINT). The output is tee'd to `avx_kaggle/sessions/session_<k>/train.log`.
7. Packages `/kaggle/working/avx_results_<name>_s<seed>.tar.gz` (+ `.sha256`) with the run directory, logs, `pip_freeze.txt`, `prepare_manifest.json`, `split_manifest.json` and `kaggle_run_manifest.json` (status, sessions, GPU, account, remap and EXIF counts).

**K-data: preparation details.** `prepare_ruod.py` reuses the committed `configs/splits/ruod_{train,val,test}.txt` (8,330 / 1,470 / 4,200 images; the 15% val split from official train, near-duplicate-aware, [DEC-003](docs/tracking/decisions.md#dec-003)). The official test split is kept as is. It also applies the **EXIF-orientation rule** ([DEC-006](docs/tracking/decisions.md#dec-006)): a few RUOD images carry an EXIF rotation tag although their boxes are in the raw pixel frame. The script decides the frame from the boxes, writes such images with the tag normalised, and lists them in `prepare_manifest.json` → `exif_orientation.corrected`. The notebook copies that count into the run manifest (`data.exif_corrected_count`). It must be the same in every run. If `prepare_ruod.py` stops with an "undecidable" EXIF case or a size mismatch, **stop and report it**. Do not add flags yourself.

### K3. Monitor

```bash
handover/kaggle/status.sh <account>/avx-v0-baseline-s0-k1      # queued / running / complete / error
```
Kaggle's "complete" only means that the notebook finished. The training status is in the manifest, which `fetch.sh` prints.

### K4. Fetch and check the output

```bash
handover/kaggle/fetch.sh <account>/avx-v0-baseline-s0-k1        # -> runs/external/<account>__<slug>/
```
It runs `kaggle kernels output`, verifies the tarball's SHA256, checks every file required by the [results template](handover/results_template/README.md), extracts into `extracted/`, and prints the summary: status, epochs, sessions, wall hours, GPU, remap counts, EXIF count, commit and test-eval flag. Exit code 1 means files are missing.

### K5. Resume across sessions (the 12 h limit)

A full run is longer than one session (ESTIMATE in §P). When the time budget stops training, the status is `incomplete_resume_needed` and `last.pt` holds the last finished epoch. Continue the **same run on the same account**:

```bash
handover/kaggle/run.sh configs/train/v0_baseline.yaml 0 --account <same-account> --dataset <owner>/<ruod-slug> \
    --resume <same-account>/avx-v0-baseline-s0-k1 --session 2
```
- `--resume` attaches the previous session's notebook output as an input (`kernel_sources`). The notebook finds `avx_results_<name>_s<seed>.tar.gz` there and checks that it belongs to the same run, the same commit and session k − 1. It restores the run directory to the **identical absolute path** `/kaggle/working/runs/train/<name>_s<seed>/`: Ultralytics' resume reuses the `save_dir` stored in `last.pt`, and the notebook checks this. It then calls `train.py --resume …/weights/last.pt`, which restores the optimizer, the epoch and the EMA.
- **CABW runs (V3/V4, β > 0):** `weights/cabw_state.pt` travels in the same run directory. A resume without it is **refused** (Research MSG-018 D5).
- Each session adds an entry to `sessions_history`. `train.py` overwrites `avx_manifest_resume.json` on each resume, so the notebook keeps a copy per session.
- Repeat with `--session 3`, and so on, until `status: complete`. Never change `--commit`, the config or the GPU type between sessions.
- Fallback (if attaching a notebook output fails): download the tarball with `fetch.sh`, upload it as a **private dataset**, and attach that instead (edit `kernel_sources` → `dataset_sources` in the rendered metadata). The notebook only looks for the tarball name under `/kaggle/input`.

### K6. Test split (once per version, only when Tracking asks)

```bash
handover/kaggle/run.sh configs/train/v1_lacfm_dc.yaml 0 --account <acct> --dataset <owner>/<ruod-slug> \
    --resume <acct>/<last-session-kernel> --session <k+1> --test-eval V1
```
`--test-eval` sets `RUN_TEST_EVAL = True` (the default is off). The notebook skips training because all epochs are done, and runs `scripts/evaluate.py --split test --confirm-test-close` on `last.pt`. The test ledger `runs/test_eval_ledger.json` travels in the tarball and blocks repeats.

### K7. Rules across team accounts

- The same `COMMIT`, notebook, pinned environment (torch 2.2.2+cu121, Python 3.11.18, `requirements.txt`) and GPU type (T4) for **every** run on **every** account. The manifest records the account, GPU, torch/CUDA/driver and commit, and Testing checks them.
- All sessions of one run stay on one account (a private notebook's output is visible only to its owner).
- Do not use the idle second T4 to run another seed in parallel without Tracking's agreement: CPU and dataloader contention between two processes is unmeasured and could change throughput, not the recipe.
- Respect the version gating in §P. An account with free quota does not open a gate.

### K8. Troubleshooting

| Symptom | Likely cause | Action |
|---|---|---|
| `GPU is 'Tesla P100…', expected 'Tesla T4'` | wrong accelerator | Choose T4 in the notebook settings, or use `--machine-shape` (VERIFY). Do not set `ALLOW_OTHER_GPU` alone. |
| `no kernel image is available` | torch build lacks the GPU arch | Report it. Do not change torch for one run (it changes the environment for all runs). |
| `CUDA out of memory` | batch 32 at 640 too large for 16 GB without flash-attn | Report it. Any batch change is a user DEC for all runs (RISK-009). |
| `RUOD annotation JSONs differ` | different RUOD copy | Re-create the dataset from the tar parts. |
| `dataset … is not attached` | not shared with your account, or a wrong slug | Ask the dataset owner to add you as a collaborator. |
| `refusing to resume a CABW run` | `cabw_state.pt` missing | Attach the complete previous output. Never restart mid-run. |
| status `failed` | see `avx_kaggle/sessions/session_<k>/train.log` | Report it with the log. Do not re-run with changed settings. |

---

## G. Generic Linux path (secondary)

### G1. Hardware

| Item | Requirement |
|---|---|
| GPU | 1 NVIDIA GPU. Multi-GPU (DDP) is **not supported** by `training/train.py`. |
| VRAM | **ESTIMATE ≥ 12 GB, 16 GB+ recommended** for batch 32 at 640 with AMP. Basis: n-scale Ultralytics models usually fit batch 16 at 640 in about 3–5 GB, and YOLOv13 runs area attention **without flash-attn** (more memory). Not measured. |
| Disk | about 4 GB for the download, about 4 GB for the converted dataset (less with hardlinks), and about 50–100 MB per run. |
| Internet | needed for the download. Ultralytics also fetches `yolo11n.pt` (AMP check) and `Arial.ttf` (plots) at run time. Offline, the AMP check logs a warning; record it. |

### G2. Setup (Python 3.11)

```bash
git clone --recursive https://github.com/Hasini-kovvuri/AquaVision-X.git AquaVision-X
cd AquaVision-X && git checkout <handover-commit> && git submodule update --init --recursive
git submodule status                               # must show 73289949533efac82bb5f72ec19b746618656bd2
python3.11 -m venv .venv && source .venv/bin/activate      # or: uv venv --python 3.11.18 .venv
python -m pip install --upgrade pip
pip install torch==2.2.2 torchvision==0.17.2 --index-url https://download.pytorch.org/whl/cu121   # torch FIRST
pip install -r requirements.txt                    # includes the YOLOv13 fork in editable mode
export YOLO_AUTOINSTALL=False
python -c "import models, ultralytics, ultralytics.nn.modules.block as b; print(ultralytics.__file__, b.USE_FLASH_ATTN)"
#   -> the path must be inside third_party/yolov13, and USE_FLASH_ATTN must print False
python -c "import importlib.util as u; assert u.find_spec('albumentations') is None"
pip freeze > pip_freeze.txt
```
- Never install `flash-attn`, the PyPI `ultralytics` package, `albumentations` (if it is importable, Ultralytics silently adds augmentations, which changes the recipe) or `third_party/yolov13/requirements.txt`. The reasons are in `requirements.txt`.
- **Profile B (Blackwell / RTX 50xx only):** torch 2.2.2/cu121 cannot run sm_120. Use torch 2.7.x + torchvision 0.22.x with cu128 ([Research MSG-018](docs/comms/inbox/development.md#msg-018)). Pick **one** profile before V0 seed 0 and keep it for every run. Kaggle (T4) uses Profile A.
- glibc ≥ 2.41 (e.g. Ubuntu 26.04): `export GLIBC_TUNABLES=glibc.rtld.execstack=2` before ONNX export/benchmark (the `onnxruntime==1.15.1` wheel requests an executable stack). Training does not import onnxruntime.
- `huggingface-hub==0.23.2` is required by the fork (undeclared upstream) and is pinned in `requirements.txt`.
- Always run from the **repo root**: checkpoints pickle `models.modules.*`.

**Weights** ([DEC-003](docs/tracking/decisions.md#dec-003)):
```bash
mkdir -p weights
curl -L -o weights/yolov13n.pt https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt
sha256sum weights/yolov13n.pt   # 6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7 (train.py refuses otherwise)
```

### G3. Data (RUOD)

```bash
python scripts/download_ruod.py        # ~3.46 GiB, resumable; SHA256 checked against configs/data/ruod_checksums.json
python scripts/prepare_ruod.py         # COCO JSON -> YOLO; reuses configs/splits/; EXIF rule (DEC-006)
```
- **Split:** `prepare_ruod.py` reuses the committed `configs/splits/ruod_{train,val,test}.txt`, so everyone gets the identical split. **Never pass `--recompute-split`** (changing the split needs a user DEC).
- If the script stops (non-COCO input, an undecidable EXIF case, a size mismatch), report it. Do not convert by hand or add flags.
- Output: `data/processed/ruod/ruod.yaml` (absolute paths), `annotations/instances_{val,test}.json` (for AP_S/M/L) and `prepare_manifest.json`.

### G4. Train

```bash
mkdir -p runs
python training/train.py --config configs/train/v0_baseline.yaml --seed 0 --device 0 2>&1 | tee runs/v0_baseline_s0.log
python training/train.py --config configs/train/v0_baseline.yaml --seed 0 --device 0 \
    --resume runs/train/v0_baseline_s0/weights/last.pt            # after an interruption (same config + seed)
```
- The recipe is `configs/train/common.yaml`; version files cannot change it (`training/config.py` enforces this).
- At the end of a run, `train.py` evaluates `last.pt` (the compared checkpoint) and `best.pt` on the **validation** split and writes `avx_val_last.json` / `avx_val_best.json`.
- `train.py` refuses a dirty git tree (unless `--allow-dirty`, which is recorded), CPU training without `--smoke`, multi-GPU, and a wrong weights hash. `--batch` / `--workers` overrides are recorded as deviations; a batch change must apply to all runs.

### G5. Test split (once per version, only when asked)

```bash
python scripts/evaluate.py --weights runs/train/v1_lacfm_dc_s0/weights/last.pt --version V1 --seed 0 --split test --confirm-test-close
```
Run this only when Tracking requests the version close. `runs/test_eval_ledger.json` blocks repeats.

### G6. ONNX export check (the project runs it locally; optional for you)

```bash
python scripts/export_onnx.py --model configs/baseline_yolov13n.yaml --out runs/onnx/v0.onnx --is-baseline
python scripts/export_onnx.py --model runs/train/v1_lacfm_dc_s0/weights/last.pt --out runs/onnx/v1_s0.onnx --baseline-ops runs/onnx/v0.onnx.report.json
```
Every version must export to ONNX (opset 17, static 640; no flash-attn, FFT or deformable conv; [DEC-004](docs/tracking/decisions.md#dec-004)). Edge deployment and the demo app are **out of scope** for now (user decision, 2026-12-17). The export rule is kept so that option stays open.

The exit code is 0 for PASS, 1 for FAIL and 2 for REVIEW. If you run the check, return each `<out>.report.json`. Each report contains:
- `verdict`, plus the op results `forbidden_ops_found` and `ops_needing_review`;
- `parity.rule`, the active rule;
  - YAML graphs (non-trivial random weights) use `abs_1e-3 (V0-AC4/AC-8)`.
  - Trained `.pt` checkpoints use `allclose_rtol1e-3_atol1e-5`: an element passes iff |ORT − ref| ≤ 1e-5 + 1e-3·|ref|. This is REC-006 V4-AC2 as amended by [DEC-018](docs/tracking/decisions.md#dec-018) (agent decision, needs user review).
- `parity.ort_vs_fused`, which carries the pass/fail.
  - The reference is the BN-fused PyTorch model that the exporter actually exports (deepcopy → eval → float → fuse).
  - The input is a seed-0 uniform 1×3×640×640 tensor.
  - Box channels (the first 4) and class channels are reported separately, each with `max_abs`, `max_rel` and `n_elements_violating`. `parity.pass` is true iff no element violates the rule.
- `parity.fold_drift` (unfused vs fused PyTorch) and `parity.ort_vs_unfused`, which are **information only** and never decide the verdict;
- `git` and `env`.

Sub-pixel box differences of about 1e-4 relative (a few thousandths of a pixel at a few hundred pixels) are expected. They are float32 rounding from BN folding and ORT kernels. Pass/fail uses only the stated rule.

The V4 package also applies the same rule on the 20 fixed validation images (V4-AC2). It also runs V4-AC3: ORT-based val mAP50:95 within 0.1 of PyTorch ([REC-006](docs/research/architecture_research.md#rec-006)).

---

## P. Training plan

### P.1 Runs, gating and EXP IDs

Every run is one config × one seed, with seeds 0, 1 and 2. Version files are in `configs/train/`. Run budget: [research_methodology.md §2](docs/research/research_methodology.md#run-budget) (24–27 runs).

| Wave | Config (`configs/train/`) | Version | EXP | Runs | Gate |
|---|---|---|---|---|---|
| 1 | `v0_baseline.yaml` | V0 | [EXP-001](docs/tracking/experiments.md) | 3 | open (TGT-V0 frozen) |
| 1 | `v1_lacfm_dc.yaml` | V1 | EXP-002 | 3 | open (TGT-V1 frozen) |
| 1 | `v1u_lacfm_dc_uncond.yaml` | V1-u (control) | EXP-003 | 3 | open |
| 2 | `v2_dcep.yaml`, `v2u_dcep_uncond.yaml` | V2, V2-u | EXP-004 / EXP-005 | 6 | after the V1-close DEC |
| 2 (alt.) | `v2c_v0base_dcep.yaml`, `v2cu_v0base_dcep_uncond.yaml` | V2c, V2c-u | EXP-004 / EXP-005 | 6 (+3 base only if V0 runs cannot be reused, D6) | only if the V1-close DEC rejects LACFM-DC |
| 3 | `v3_cabw.yaml` (model per the V2-close DEC) | V3 | EXP-006 | 3 (the β = 0 arm reuses wave 2) | after the V2-close DEC |
| 4 | `v4_loo_minus_dcep.yaml`, `v4_loo_minus_lacfm.yaml` (+ `v4_final.yaml` only if it differs from an already-trained config) | V4 / V4-LOO | EXP-007 | ≤ 6 | after the V3-close DEC; pruned per close DECs |

Expected output of **every** run: one results tarball (`avx_results_<name>_s<seed>.tar.gz`) whose run directory has `avx_manifest.json`, `args.yaml`, `results.csv`, `weights/last.pt` + `best.pt`, `avx_val_last.json` + `avx_val_best.json` (+ predictions), `avx_remap_report.json`, and `avx_kaggle/kaggle_run_manifest.json` with `status: complete`. Additional files: `avx_lambda_log.csv` for V1, V2 and V4 configs with AVX layers; `cabw_log.csv` + `weights/cabw_state.pt` for V3/V4 (β > 0). Details: [results template](handover/results_template/README.md).

### P.2 Time per run on one T4 (ESTIMATE)

| Quantity | ESTIMATE | Basis |
|---|---|---|
| V0, 300 epochs, one T4 | **6–27 T4-h** (planning value about 15 h) | Research's 3–9 GPU-h on an RTX 3090/4090-class GPU (80–300 img/s; [MSG-018](docs/comms/inbox/development.md#msg-018)) × 2–3, because T4 fp16 throughput is about 1/3–1/2 of a 3090 (orchestrator ESTIMATE, unmeasured). Kaggle's few CPUs push it towards the upper end (dataloader-bound). About 8,330 train + 1,470 val images per epoch. |
| V1 / V2 / V3 / V4 configs | **7–30 T4-h** (planning about 16.5 h) | V0 × 1.1 (+9–11% GFLOPs, REC-003/REC-004 analytical estimates) |
| Sessions per run | **1–3** (planning 2) | `TRAIN_BUDGET_H` 10.5 h of training per ~12 h session |
| Runs per account-week | **1–4** (planning about 2) | about 30 h/week quota (VERIFY), minus about 0.5–1 h setup per session (install + data preparation; unmeasured) |

**Measure first:** after V0 seed 0's first session, Tracking computes h/epoch = `train_wall_hours / epochs_completed` from its manifest and re-plans. If the measured rate means > 3 sessions per run, or a schedule beyond the team's patience, the epochs question ([RISK-009](docs/tracking/risks.md#risk-009)) goes back to the user. It must never be decided per run.

### P.3 Split across team accounts (N accounts; example N = 3)

**Rule:** inside one wave, list the runs in table order with seeds innermost (V0 s0, V0 s1, V0 s2, V1 s0, …) and deal them round-robin over the N accounts. With N = 3, this puts **seed s on account s**: every paired comparison (for example V1 s0 vs V0 s0) runs on the same account. A later wave starts only after its gate DEC. The user fills in the Kaggle usernames.

| Wave 1 (N = 3) | Account A (`<user A>`) | Account B (`<user B>`) | Account C (`<user C>`) |
|---|---|---|---|
| 1st | V0 s0 (timed first) | V0 s1 | V0 s2 |
| 2nd | V1 s0 | V1 s1 | V1 s2 |
| 3rd | V1-u s0 | V1-u s1 | V1-u s2 |
| T4-h per account (ESTIMATE) | 20–87 (planning ≈ 48) | same | same |
| Kaggle weeks (ESTIMATE, 30 h/week) | 1–3 (planning ≈ 2) | same | same |

Totals (ESTIMATE, T4-h; the planning value is in brackets):

| Wave | Runs | T4-h total | Weeks with N = 1 | N = 3 | N accounts |
|---|---|---|---|---|---|
| 1 | 9 | 60–261 (≈ 144) | 2–9 (≈ 5) | 1–3 (≈ 2) | ≈ T4-h / (30·N), rounded up to whole runs |
| 2 | 6 (–9) | 42–270 (≈ 99–149) | 2–9 (≈ 4) | 1–3 (≈ 2) | same |
| 3 | 3 | 21–90 (≈ 50) | 1–3 (≈ 2) | 1 (≈ 1) | same |
| 4 | ≤ 6 | ≤ 42–180 (≈ 99) | ≤ 2–6 (≈ 4) | ≤ 1–2 (≈ 2) | same |
| **All** | **24–27** | **≈ 165–800 (≈ 390–440)** | **≈ 6–27 (≈ 15)** | **≈ 4–9 (≈ 7)** | plus review time between waves |

N = 1: all runs sequential on account A. N = 2: either assign by seed (seeds 0 and 2 → A, seed 1 → B; pairs stay on one account, but A carries twice the load) or use plain round-robin (balanced load, pairs split across accounts; acceptable for the reason given for N > 3). N > 3: wave 1 can use up to 9 accounts. Pairs then cross accounts, which is acceptable because the GPU type, commit and environment are identical and recorded. No wave can start early, however many accounts there are.

---

## R. What to return

See [handover/results_template/README.md](handover/results_template/README.md): for every run, the last session's results tarball (or, on the generic path, the run directory, console log and `pip_freeze.txt`), the filled `runs_summary.csv` and `per_class.csv`, and the test ledger when a close was requested.

## Links
- Depends on: [PROJECT_DIRECTION.md](PROJECT_DIRECTION.md), [CLAUDE.md §8](CLAUDE.md), [DEC-001](docs/tracking/decisions.md#dec-001), [DEC-003](docs/tracking/decisions.md#dec-003), [DEC-004](docs/tracking/decisions.md#dec-004), [DEC-005](docs/tracking/decisions.md#dec-005), [DEC-006](docs/tracking/decisions.md#dec-006), [RISK-008](docs/tracking/risks.md#risk-008), [RISK-009](docs/tracking/risks.md#risk-009), [frozen protocol](docs/tracking/targets_vs_results.md#frozen-protocol), [research_methodology.md](docs/research/research_methodology.md#protocol), [architecture.md](docs/architecture.md), [HO-002](docs/handoffs/HO-002_v0_v4_implementation.md), [TR-001](docs/test_reports/TR-001.md), [TR-002](docs/test_reports/TR-002.md), [requirements.txt](requirements.txt), [configs/train/common.yaml](configs/train/common.yaml)
- Package: [handover/README.md](handover/README.md) (index), [avx_train.ipynb](handover/kaggle/avx_train.ipynb), [run.sh](handover/kaggle/run.sh), [status.sh](handover/kaggle/status.sh), [fetch.sh](handover/kaggle/fetch.sh), [kernel-metadata.template.json](handover/kaggle/kernel-metadata.template.json), [results template](handover/results_template/README.md)
- Used by: the external trainer and team accounts, Tracking (handover report, experiment registry), Testing (package review, L3 smoke commands)
