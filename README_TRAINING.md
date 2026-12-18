# AquaVision-X: training handover (any Linux machine with an NVIDIA GPU)

> **Status (2026-12-18): code complete for V0–V4. No training run yet, and nothing in this package is a result.**
> - The gate "model build & test complete" passed at commit `95fdb01` ([TR-003](docs/test_reports/TR-003.md)). It covered L1 + L2 (304/304), a full L3 on this project's CPU PC (all 11 training configs, 1 epoch at imgsz 320 on 200 RUOD train/val images), a resume smoke run, and ONNX checks (8/8 YAML graphs, 11/11 smoke checkpoints). These are **software checks, not accuracy results**.
> - **Target machine:** the campus GPU ([DEC-013](docs/tracking/decisions.md#dec-013)). Its GPU model, VRAM, driver, CUDA and PyTorch versions are **not known yet**. `scripts/check_gpu_env.py` (§G4) records them.
> - **Epochs and batch size: DEFERRED** ([DEC-017](docs/tracking/decisions.md#dec-017)); see §0.
> - The Kaggle notebook path is kept only as a fallback draft in the [appendix](#appendix-kaggle-fallback-untested-draft-paused-per-dec-011). It has **never run** on Kaggle, and Kaggle work is paused ([DEC-011](docs/tracking/decisions.md#dec-011)).
>
> Numbers marked **ESTIMATE** are planning guesses, and each one states its basis. Nothing in this file was measured on a GPU.

AquaVision-X studies small, ONNX-exportable additions to **YOLOv13n** for underwater detection on **RUOD only** ([DEC-001](docs/tracking/decisions.md#dec-001)). Your job: train each configuration for 3 seeds with an identical recipe, then return the files listed in [handover/results_template/README.md](handover/results_template/README.md). The package index is [handover/README.md](handover/README.md).

## 0. Open items (decide before the first run)

1. **Epochs and batch size are DEFERRED (TBD by DEC).** The values `epochs: 300` and `batch: 32` in `configs/train/common.yaml` are **placeholders**, not decisions ([DEC-017](docs/tracking/decisions.md#dec-017), [RISK-009](docs/tracking/risks.md#risk-009)). They will be set once the campus GPU is known: **one** user DEC applied to **every** version, committed by the project to `configs/train/common.yaml` before V0 seed 0. Do not edit `common.yaml` yourself, and do not start a protocol run before that DEC exists. Whether batch 32 at 640 fits in memory without flash-attn is **not verified**. An out-of-memory error is reported and decided for **all** runs, never worked around for one run.
2. **torch / CUDA build:** the exact combination for the campus GPU is **not verified**. Pick it once with §G2.3 and §G4, before V0 seed 0, and use it for every run.
3. **Version gating:** run **V0, V1 and V1-u** first. V2 and later configs exist, but wait until Tracking closes the previous version (§P).
4. **Handover commit:** every run of every version uses one 40-hex commit, which Tracking announces.
5. **Licence:** YOLOv13 is AGPL-3.0, this code imports it, and the project licence is AGPL-3.0 ([DEC-010](docs/tracking/decisions.md#dec-010)).

---

## G. Generic Linux + NVIDIA path (main)

### G1. Hardware

| Item | Requirement |
|---|---|
| OS | Linux x86_64 (the project environment is Ubuntu under WSL2; any recent distribution with an NVIDIA driver should do, but none is verified with a GPU yet). |
| GPU | **One** NVIDIA GPU. Multi-GPU (DDP) is **not supported** by `training/train.py`, which refuses it. On a multi-GPU machine, pin one with `CUDA_VISIBLE_DEVICES`. |
| VRAM | **ESTIMATE ≥ 12 GB, 16 GB+ recommended** for batch 32 at 640 with AMP. Basis: n-scale Ultralytics models usually fit batch 16 at 640 in about 3–5 GB, and YOLOv13 runs area attention **without flash-attn** (more memory). Not measured. |
| Disk | about 4 GB for the download, about 4 GB for the converted dataset (less with hardlinks), and about 50–100 MB per run. |
| Internet | needed for cloning, pip and the download. Ultralytics also fetches `yolo11n.pt` (AMP check) and `Arial.ttf` (plots) at run time. Offline, the AMP check logs a warning; record it. |

### G2. Setup (Python 3.11)

#### G2.1 Clone (with submodules)

```bash
git clone --recursive https://github.com/Hasini-kovvuri/AquaVision-X.git AquaVision-X
cd AquaVision-X
git checkout <handover-commit>
git submodule update --init --recursive
bash scripts/setup_repo.sh          # once per clone; safe to re-run (see below)
git submodule status                # must show 73289949533efac82bb5f72ec19b746618656bd2 third_party/yolov13
```
`scripts/setup_repo.sh` sets `core.autocrlf=false` inside the `third_party/yolov13` submodule. On a Linux clone it only sets that config. On a Windows clone it also rewrites CRLF working files from the index, so git does not report the untouched submodule as modified. `training/train.py` refuses a dirty tree. The script refuses to run if the submodule has real content changes.

#### G2.2 Python environment

```bash
python3.11 -m venv .venv && source .venv/bin/activate      # or: uv venv --python 3.11.18 .venv
python -m pip install --upgrade pip
```

#### G2.3 PyTorch FIRST, from the index that matches your CUDA driver

Install torch and torchvision **before** `requirements.txt`, from the PyTorch wheel index for your CUDA version. `requirements.txt` deliberately does not list torch, so that the CUDA build can be chosen.

**The exact torch / CUDA combination for the campus GPU is NOT verified.** Choose one of these options. The header of `nvidia-smi` shows the highest CUDA version your driver supports, so pick an index that is not newer than that:

| Option | When | Command |
|---|---|---|
| **A** (default profile) | the driver supports CUDA 12.1 or newer; GPUs before Blackwell | `pip install torch==2.2.2 torchvision==0.17.2 --index-url https://download.pytorch.org/whl/cu121` |
| A-cu118 | the driver is too old for CUDA 12.x | `pip install torch==2.2.2 torchvision==0.17.2 --index-url https://download.pytorch.org/whl/cu118` (same torch version; **not** a documented profile, so record it as a deviation) |
| **B** | Blackwell / RTX 50xx (sm_120), which torch 2.2.2 cannot run | `pip install "torch==2.7.*" "torchvision==0.22.*" --index-url https://download.pytorch.org/whl/cu128` ([Research MSG-018](docs/comms/inbox/development.md#msg-018)) |

- torch 2.2.2 / torchvision 0.17.2 are the versions pinned by upstream YOLOv13 and used for every local test. Profile B has never been tested here.
- Choose **one** option before V0 seed 0 and keep it for **every** run of every version. Changing torch later changes the environment for all runs and needs a user DEC.
- After installing, `scripts/check_gpu_env.py` (§G4) must report `cuda_kernel: OK`. A "no kernel image" failure means the build lacks your GPU's architecture.

#### G2.4 Project requirements

```bash
pip install -r requirements.txt      # includes the YOLOv13 fork (third_party/yolov13) in editable mode
export YOLO_AUTOINSTALL=False
python -c "import models, ultralytics, ultralytics.nn.modules.block as b; print(ultralytics.__file__, b.USE_FLASH_ATTN)"
#   -> the path must be inside third_party/yolov13, and USE_FLASH_ATTN must print False
pip freeze > pip_freeze.txt          # return this file with the results
```

#### G2.5 Never install

| Package | Why |
|---|---|
| `flash-attn` | Disabled for training, evaluation and ONNX export ([DEC-004](docs/tracking/decisions.md#dec-004)). |
| `ultralytics` from PyPI | It has the same import name but different code. The YOLOv13 fork in `third_party/yolov13` must be the one that is imported. |
| `albumentations` | **Excluded by [DEC-014](docs/tracking/decisions.md#dec-014).** If it is importable, Ultralytics silently adds albumentations transforms, which changes the augmentation recipe. Every local test ran without it. Some images (for example cloud or Kaggle images) preinstall it: run `pip uninstall -y albumentations` in that case. |
| `third_party/yolov13/requirements.txt` | It names a Linux-only flash-attn wheel and both onnxruntime packages. |
| `onnxruntime-gpu` next to `onnxruntime` | The two conflict. |

`scripts/check_gpu_env.py` fails (exit 1) if `albumentations` or `flash_attn` is importable, or if `ultralytics` is not the vendored fork.

#### G2.6 Notes

- glibc ≥ 2.41 (for example Ubuntu 26.04): run `export GLIBC_TUNABLES=glibc.rtld.execstack=2` before ONNX export or benchmarking, because the `onnxruntime==1.15.1` wheel requests an executable stack. Training does not import onnxruntime.
- `huggingface-hub==0.23.2` is required by the fork (undeclared upstream) and is pinned in `requirements.txt`.
- Always run from the **repo root**: checkpoints pickle `models.modules.*`.

#### G2.7 Pretrained weights ([DEC-003](docs/tracking/decisions.md#dec-003))

```bash
mkdir -p weights
curl -L -o weights/yolov13n.pt https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt
sha256sum weights/yolov13n.pt   # 6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7 (train.py refuses otherwise)
```

### G3. Data (RUOD)

```bash
python scripts/download_ruod.py        # ~3.46 GiB, resumable; part SHA256 checked against configs/data/ruod_checksums.json
python scripts/prepare_ruod.py         # COCO JSON -> YOLO in data/processed/ruod/; REUSES configs/splits/; EXIF rule (DEC-006)
```
- **Split: reuse the committed files, never recompute.** `prepare_ruod.py` reuses `configs/splits/ruod_{train,val,test}.txt`, so every machine gets the identical split: the official test set as is, and a 15% validation split from official train that respects near-duplicates ([DEC-003](docs/tracking/decisions.md#dec-003)). **Never pass `--recompute-split`.** Changing the split needs a user DEC.
- **Verify the split files before preparing.** Run `sha256sum configs/splits/ruod_*.txt configs/splits/split_manifest.json` and compare with this table (the LF-line-ending files as committed):

  | File | Names | SHA256 |
  |---|---|---|
  | `ruod_train.txt` | 8,330 | `79d474aec4046a21e04a2819f7f406d3f376d9c56cc7088c06932860230aac2c` |
  | `ruod_val.txt` | 1,470 | `90335af967f51ff4066739f3b2ffd5842e7372424a9f293dad3275486cd7b2fa` |
  | `ruod_test.txt` | 4,200 | `05821b3b6dd564b930ac963bc34bbb970517889b6d775edbabdcc41145a6e876` |
  | `split_manifest.json` | – | `92cd51e3b77cf0505a2757f67f44f68c8d3d3f3b4bfe10107d5f887487badb96` |

  `prepare_ruod.py` also checks the two RUOD annotation JSONs against `split_manifest.json` → `source_json_sha256` before converting. A mismatch means a different RUOD copy: stop and report it.
- **Prepare on the training machine itself.** `data/processed/ruod/ruod.yaml` holds absolute paths, so do not copy a processed dataset from another machine. To keep the data on another disk, make `data/` a symlink to it **before** downloading. `configs/train/common.yaml` always reads `data/processed/ruod/ruod.yaml`.
- If the script stops (non-COCO input, an undecidable EXIF case, a size mismatch), report it. Do not convert by hand or add flags.
- Output: `data/processed/ruod/ruod.yaml`, `images/` + `labels/{train,val,test}/`, `annotations/instances_{val,test}.json` (for AP_S/M/L) and `prepare_manifest.json`. Its `exif_orientation.corrected` count must be the same on every machine.

### G4. Pre-flight check (before ANY training)

#### G4.1 `scripts/check_gpu_env.py`

```bash
python scripts/check_gpu_env.py                       # human-readable report
python scripts/check_gpu_env.py --json > preflight.json   # keep this file and return it with the results
#   --data-root <dir>   processed RUOD dir (default: data/processed/ruod)
```

| Exit | Verdict | Meaning |
|---|---|---|
| 0 | READY | A CUDA GPU works and nothing blocking was found. Read any warnings anyway. |
| 1 | BLOCKED | A GPU is present, but at least one check failed. Fix it, or report it. |
| 2 | NO_GPU | No NVIDIA GPU is visible. The other checks still run and are reported. |

It reports or checks the following:
- the GPU model(s), VRAM, compute capability and driver;
- CUDA availability, the CUDA version of the torch build, cuDNN, and an fp16 matmul on GPU 0;
- Python, PyTorch (and which install profile matches), torchvision and ultralytics (it must be the vendored fork, at the submodule commit the repo records);
- that `albumentations` and `flash_attn` are **absent**;
- the free disk space at the repo and the data root (it warns below 10 GB, a heuristic);
- the split files' SHA256 and line counts (the table in §G3);
- the processed dataset: `ruod.yaml` points at the data root, `images/{train,val,test}` hold exactly the file names in the split lists (8,330 / 1,470 / 4,200), every image has a label, and the annotation JSONs and `prepare_manifest.json` exist;
- the SHA256 of `weights/yolov13n.pt`, against `configs/train/common.yaml` (`pretrained_sha256`).

For the test split it only lists and counts file names. It never opens a test image or runs a model.

**Do not start training unless it exits 0.**

#### G4.2 Acceptance items on the GPU machine

1. `check_gpu_env.py` exits 0, and `preflight.json` is kept.
2. **V0 seed 0 is timed first.** After its first epochs, return the console log; Tracking computes h/epoch from it and re-plans. If the rate makes the schedule impractical, the epochs question goes back to the user ([DEC-017](docs/tracking/decisions.md#dec-017)). It is never decided per run.
3. **CABW check ([RISK-013](docs/tracking/risks.md#risk-013)).** CABW keeps every class weight at exactly 1.0 during its warm-up (`warmup_epochs: 3`, epochs counted from 0). The default 1-epoch smoke tests never leave the warm-up. The reweighting code path is instead covered end to end on CPU by [TR-007](docs/test_reports/TR-007.md) (V3/V4 config copies with warm-up 0: all 10 class weights move away from 1.0; V0–V2 write no CABW log), after the user rejected [DEC-020](docs/tracking/decisions.md#dec-020) on 2026-12-18. This item is a **run-time confirmation** on the real recipe: after the **first V3 run** (`configs/train/v3_cabw.yaml`) has finished epoch 3 (`cabw_log.csv` has a row with `epoch` ≥ 3), confirm that the log shows **non-unit class weights**:
   ```bash
   python - runs/train/v3_cabw_s0/cabw_log.csv <<'EOF'
   import csv, sys
   rows = [r for r in csv.DictReader(open(sys.argv[1])) if int(r["epoch"]) >= 3]
   ws = [float(v) for r in rows for k, v in r.items() if k.startswith("w_") and v != ""]
   print(f"{len(rows)} rows with epoch >= 3; w range {min(ws, default=None)} .. {max(ws, default=None)}")
   sys.exit(0 if rows and any(abs(w - 1.0) > 1e-6 for w in ws) else 1)
   EOF
   ```
   If every `w_<class>` is still 1.0 (exit 1), **stop the run and report it** with `cabw_log.csv` and the console log. Do not change any setting yourself.

### G5. Train (one command per run)

Every run is one config × one seed:
```bash
mkdir -p runs
python training/train.py --config configs/train/<v>.yaml --seed <N> --device 0 2>&1 | tee runs/<v>_s<N>.log
#   e.g. python training/train.py --config configs/train/v0_baseline.yaml --seed 0 --device 0 2>&1 | tee runs/v0_baseline_s0.log
```
- `<v>` is one of the files in `configs/train/` (§P), and `<N>` ∈ {0, 1, 2}.
- The recipe is `configs/train/common.yaml`. Version files cannot change it (`training/config.py` enforces this).
- `train.py` refuses a dirty git tree (unless `--allow-dirty`, which is recorded), CPU training without `--smoke`, multi-GPU, and a wrong weights hash. `--batch` / `--workers` overrides are recorded as deviations. A batch change must apply to all runs.
- At the end of a run, `train.py` evaluates `last.pt` (the compared checkpoint) and `best.pt` on the **validation** split.

#### G5.1 Resume after an interruption

```bash
python training/train.py --config configs/train/<v>.yaml --seed <N> --device 0 \
    --resume runs/train/<name>_s<N>/weights/last.pt 2>&1 | tee -a runs/<v>_s<N>.log
```
- Use the **same** config, seed, commit, environment and GPU type. `last.pt` holds the last finished epoch, with the optimizer, the epoch counter and the EMA.
- Ultralytics resumes into the `save_dir` stored inside `last.pt`. Keep the repo at the **same absolute path**, or the resume writes elsewhere.
- **CABW runs (V3 / V4 with β > 0):** the side-car `weights/cabw_state.pt` must sit next to `last.pt`. A CABW resume without it is **refused** ([Research MSG-018](docs/comms/inbox/development.md#msg-018) D5). Never delete or move it, and never restart a CABW run from scratch midway.
- Each resume **overwrites** `avx_manifest_resume.json`. Copy it after each session, for example `cp runs/train/<name>_s<N>/avx_manifest_resume.json runs/train/<name>_s<N>/avx_manifest_resume_<k>.json`.

#### G5.2 Where results go

`runs/train/<name>_s<N>/` (`project: runs/train` in `common.yaml`; `<name>` is the `name:` field of the version file):
- `avx_manifest.json`, `args.yaml`, `results.csv`;
- `weights/last.pt` + `best.pt`;
- `avx_val_last.json` + `avx_val_best.json` (with predictions);
- `avx_remap_report.json`;
- `avx_lambda_log.csv` (configs with AVX layers);
- `cabw_log.csv` + `weights/cabw_state.pt` (CABW runs).

The field list is in the [results template](handover/results_template/README.md). Keep the console log `runs/<v>_s<N>.log` next to it.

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
  - Trained `.pt` checkpoints use `allclose_rtol1e-3_atol1e-5`: an element passes iff |ORT − ref| ≤ 1e-5 + 1e-3·|ref|. This is REC-006 V4-AC2 as amended by [DEC-018](docs/tracking/decisions.md#dec-018) (accepted by the user 2026-12-18).
- `parity.ort_vs_fused`, which carries the pass/fail.
  - The reference is the BN-fused PyTorch model that the exporter actually exports (deepcopy → eval → float → fuse).
  - The input is a seed-0 uniform 1×3×640×640 tensor.
  - Box channels (the first 4) and class channels are reported separately, each with `max_abs`, `max_rel` and `n_elements_violating`. `parity.pass` is true iff no element violates the rule.
- `parity.fold_drift` (unfused vs fused PyTorch) and `parity.ort_vs_unfused`, which are **information only** and never decide the verdict;
- `git` and `env`.

Sub-pixel box differences of about 1e-4 relative (a few thousandths of a pixel at a few hundred pixels) are expected. They are float32 rounding from BN folding and ORT kernels. Pass/fail uses only the stated rule.

The V4 package also applies the same rule on the 20 fixed validation images (V4-AC2). It also runs V4-AC3: ORT-based val mAP50:95 within 0.1 of PyTorch ([REC-006](docs/research/architecture_research.md#rec-006)).

### G7. Test split (once per version, only when asked)

```bash
python scripts/evaluate.py --weights runs/train/v1_lacfm_dc_s0/weights/last.pt --version V1 --seed 0 --split test --confirm-test-close
```
Run this only when Tracking requests the version close. `runs/test_eval_ledger.json` blocks repeats. Return the ledger with the results.

### G8. Bring the results back

Use [handover/results_template/README.md](handover/results_template/README.md). For every run, return:
- the whole run directory `runs/train/<name>_s<N>/` (§G5.2);
- the console log `runs/<v>_s<N>.log`;
- `pip_freeze.txt` (§G2.4) and `preflight.json` (§G4.1);
- any `avx_manifest_resume_<k>.json` copies (§G5.1);
- `data/processed/ruod/prepare_manifest.json` (once per machine).

Also fill `runs_summary.csv` and `per_class.csv` from the template, one row per run and checkpoint. Leave a cell **empty** if a value was not measured, and never write 0 for a missing value. Add the test ledger when a close was requested (§G7).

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
| 3 | `v3_cabw.yaml` (model per the V2-close DEC) | V3 | EXP-006 | 3 (the β = 0 arm reuses wave 2) | after the V2-close DEC; CABW check §G4.2 item 3 |
| 4 | `v4_loo_minus_dcep.yaml`, `v4_loo_minus_lacfm.yaml` (+ `v4_final.yaml` only if it differs from an already-trained config) | V4 / V4-LOO | EXP-007 | ≤ 6 | after the V3-close DEC; pruned per close DECs |

- Run wave 1 in this order: V0 s0 first (timed, §G4.2 item 2), then the remaining runs, seeds innermost (V0 s1, V0 s2, V1 s0, …). A later wave starts only after its gate DEC.
- **Time per run on the campus GPU: not measured.** Research's planning ESTIMATE for V0 at 300 epochs is 3–9 GPU-h on an RTX 3090/4090-class GPU ([MSG-018](docs/comms/inbox/development.md#msg-018); 80–300 img/s, unmeasured here). V1 to V4 configs are about V0 × 1.1 (+9–11% GFLOPs, analytical estimates in REC-003/REC-004). The epoch count is still DEFERRED (§0).
- The same commit, environment (§G2.3 option, `requirements.txt`, Python 3.11) and GPU type for **every** run. Every manifest records them, and Testing checks them.

Expected output of every run: §G5.2.

---

## R. What to return

See §G8 and [handover/results_template/README.md](handover/results_template/README.md).

---

## Appendix: Kaggle (fallback, UNTESTED draft, paused per DEC-011)

> **Do not use this path unless a new user DEC activates it.** Training runs on the campus GPU ([DEC-013](docs/tracking/decisions.md#dec-013)), and all Kaggle work is paused ([DEC-011](docs/tracking/decisions.md#dec-011): no Kaggle datasets, kernel pushes or Kaggle API use). The notebook and scripts in `handover/kaggle/` were written and statically checked (JSON + syntax, `bash -n`, a dry-run render, and a mock `fetch.sh` test), but they have **never run on Kaggle**. Open defects BUG-003 and BUG-004 (Kaggle package) are DEFERRED. The text below is kept as written on 2026-12-17. Kaggle facts marked **VERIFY** come from an orchestrator web search on that date (mostly third-party sources).
>
> The Kaggle path uses the same commit, pinned environment (Profile A, torch 2.2.2+cu121) and commands as §G. Apart from the GPU and session handling, §G is authoritative: [DEC-014](docs/tracking/decisions.md#dec-014) (no albumentations) and [DEC-017](docs/tracking/decisions.md#dec-017) (epochs/batch deferred) apply here too.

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

A full run is longer than one session (ESTIMATE in §K9). When the time budget stops training, the status is `incomplete_resume_needed` and `last.pt` holds the last finished epoch. Continue the **same run on the same account**:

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

### K9. Time per run on one T4 (ESTIMATE)

| Quantity | ESTIMATE | Basis |
|---|---|---|
| V0, 300 epochs, one T4 | **6–27 T4-h** (planning value about 15 h) | Research's 3–9 GPU-h on an RTX 3090/4090-class GPU (80–300 img/s; [MSG-018](docs/comms/inbox/development.md#msg-018)) × 2–3, because T4 fp16 throughput is about 1/3–1/2 of a 3090 (orchestrator ESTIMATE, unmeasured). Kaggle's few CPUs push it towards the upper end (dataloader-bound). About 8,330 train + 1,470 val images per epoch. |
| V1 / V2 / V3 / V4 configs | **7–30 T4-h** (planning about 16.5 h) | V0 × 1.1 (+9–11% GFLOPs, REC-003/REC-004 analytical estimates) |
| Sessions per run | **1–3** (planning 2) | `TRAIN_BUDGET_H` 10.5 h of training per ~12 h session |
| Runs per account-week | **1–4** (planning about 2) | about 30 h/week quota (VERIFY), minus about 0.5–1 h setup per session (install + data preparation; unmeasured) |

**Measure first:** after V0 seed 0's first session, Tracking computes h/epoch = `train_wall_hours / epochs_completed` from its manifest and re-plans. If the measured rate means > 3 sessions per run, or a schedule beyond the team's patience, the epochs question ([RISK-009](docs/tracking/risks.md#risk-009)) goes back to the user. It must never be decided per run.

### K10. Split across team accounts (N accounts; example N = 3)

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

## Links
- Depends on: [PROJECT_DIRECTION.md](PROJECT_DIRECTION.md), [CLAUDE.md §8](CLAUDE.md), [DEC-001](docs/tracking/decisions.md#dec-001), [DEC-003](docs/tracking/decisions.md#dec-003), [DEC-004](docs/tracking/decisions.md#dec-004), [DEC-005](docs/tracking/decisions.md#dec-005), [DEC-006](docs/tracking/decisions.md#dec-006), [DEC-010](docs/tracking/decisions.md#dec-010), [DEC-011](docs/tracking/decisions.md#dec-011), [DEC-013](docs/tracking/decisions.md#dec-013), [DEC-014](docs/tracking/decisions.md#dec-014), [DEC-017](docs/tracking/decisions.md#dec-017), [DEC-018](docs/tracking/decisions.md#dec-018), [DEC-020](docs/tracking/decisions.md#dec-020), [RISK-009](docs/tracking/risks.md#risk-009), [RISK-013](docs/tracking/risks.md#risk-013), [frozen protocol](docs/tracking/targets_vs_results.md#frozen-protocol), [research_methodology.md](docs/research/research_methodology.md#protocol), [architecture.md](docs/architecture.md), [HO-002](docs/handoffs/HO-002_v0_v4_implementation.md), [TR-003](docs/test_reports/TR-003.md), [TR-007](docs/test_reports/TR-007.md), [requirements.txt](requirements.txt), [configs/train/common.yaml](configs/train/common.yaml), [configs/splits/](configs/splits/split_manifest.json)
- Package: [handover/README.md](handover/README.md) (index), [scripts/check_gpu_env.py](scripts/check_gpu_env.py) (pre-flight, §G4), [results template](handover/results_template/README.md); Kaggle fallback draft (appendix): [avx_train.ipynb](handover/kaggle/avx_train.ipynb), [run.sh](handover/kaggle/run.sh), [status.sh](handover/kaggle/status.sh), [fetch.sh](handover/kaggle/fetch.sh), [kernel-metadata.template.json](handover/kaggle/kernel-metadata.template.json)
- Used by: the campus GPU trainer, Tracking (handover report, experiment registry), Testing (package review, pre-flight tests, L3 commands)
