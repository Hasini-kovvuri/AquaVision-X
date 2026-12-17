# AquaVision-X: training handover (for the external GPU trainer)

> **Status: code written; only import/build sanity checks executed.** Since 2026-12-17 a CPU-only Linux environment exists (WSL2 Ubuntu 26.04, Python 3.11.18, torch 2.2.2+cpu; [RISK-006](docs/tracking/risks.md#risk-006)). Development has run imports and one V0/V1 forward pass there; no training command below has been run by the project. Testing's L1–L3 and ONNX checks are pending. Do not start training until Tracking marks the version "handover-ready".
> Nothing in this package is a result. Numbers marked **ESTIMATE** are planning guesses with the basis stated.

AquaVision-X studies small, ONNX-exportable additions to **YOLOv13n** for underwater detection on **RUOD only** ([DEC-001](docs/tracking/decisions.md#dec-001)). Your job: train each configuration for 3 seeds with an identical recipe, then return the files listed in [handover/results_template/README.md](handover/results_template/README.md).

## 0. Open items (decide before the first run)

1. **Epochs 300 / batch 32** are orchestrator defaults, **pending user confirmation** ([RISK-009](docs/tracking/risks.md#risk-009)). They are single values in `configs/train/common.yaml`. If they change, they change for every run.
2. **Licence:** YOLOv13 is AGPL-3.0, and this code imports it. The project licence is not decided yet ([RISK-008](docs/tracking/risks.md#risk-008)).
3. **Novelty:** two literature leads are still unread ([RISK-007](docs/tracking/risks.md#risk-007)). This does not affect training.
4. **Version gating:** run **V0, V1, V1-u** first. V2 and later configs exist but must wait until Tracking closes the previous version (Tracking [MSG-012](docs/comms/inbox/development.md#msg-012)).

## 1. Hardware

| Item | Requirement |
|---|---|
| GPU | 1 NVIDIA GPU. Multi-GPU (DDP) is **not supported** by `training/train.py`. |
| VRAM | **ESTIMATE ≥ 12 GB, 16 GB+ recommended** for batch 32 at 640 with AMP. Basis: n-scale Ultralytics models usually fit batch 16 at 640 in about 3–5 GB. YOLOv13 runs area attention **without flash-attn** (the manual softmax path), which uses more memory. Not measured. If you hit OOM, reduce `batch` in `common.yaml` for **all** runs and record it. |
| Disk | About 4 GB for the download, about 4 GB for the converted dataset (less with hardlinks), and about 50–100 MB per run. |
| Internet | Needed for the download. Ultralytics also tries, at run time, to download `yolo11n.pt` (AMP check) and `Arial.ttf` (plots). Offline, the AMP check logs a warning. Record it if this happens. |

**Time per run, ESTIMATE: about 3–6 GPU-hours** (V0, 300 epochs, single high-end consumer GPU). Basis:
- about 8,330 training images per epoch
- an assumed 150–300 img/s training throughput, which is typical of n-scale YOLO on an RTX 3090/4090-class GPU but **not measured for YOLOv13n without flash-attn**
- about 10 s of validation per epoch

So roughly 0.6–1.2 min/epoch × 300. V1 and V2 add an estimated 9–11% GFLOPs (REC-003/REC-004 analytical estimates). The full plan is 24–27 runs ([run budget](docs/research/research_methodology.md#run-budget)). **Please report the real time of the first V0 run** so Tracking can re-plan.

## 2. Setup (Python 3.11, venv)

```bash
git clone --recursive <repo-url> AquaVision-X     # --recursive pulls third_party/yolov13 @ 7328994
cd AquaVision-X
git submodule status                               # must show 73289949533efac82bb5f72ec19b746618656bd2
python3.11 -m venv .venv
source .venv/bin/activate                          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
# 1) torch FIRST (CUDA 12.1 build; see requirements.txt for the CPU variant and newer-GPU caveat)
pip install torch==2.2.2 torchvision==0.17.2 --index-url https://download.pytorch.org/whl/cu121
# 2) everything else, including the YOLOv13 fork in editable mode (its pyproject deps only)
pip install -r requirements.txt
export YOLO_AUTOINSTALL=False                      # Windows: set YOLO_AUTOINSTALL=False
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
python -c "import models, ultralytics, ultralytics.nn.modules.block as b; print(ultralytics.__file__, b.USE_FLASH_ATTN)"
#   -> the path must be inside third_party/yolov13, and USE_FLASH_ATTN must print False
pip freeze > pip_freeze.txt
```

Do **not** install `flash-attn`, the PyPI `ultralytics` package, or `third_party/yolov13/requirements.txt`. The reasons are in `requirements.txt`.

**Linux with a new glibc (>= 2.41, e.g. Ubuntu 26.04):** the pinned `onnxruntime==1.15.1` wheel's shared library requests an executable stack, and glibc >= 2.41 refuses to load it (`ImportError: ... cannot enable executable stack as shared object requires: Invalid argument`). Set this in the shell that runs export, benchmark or the ONNX tests (no binary is patched; the pin stays unchanged):

```bash
export GLIBC_TUNABLES=glibc.rtld.execstack=2
python -c "import onnxruntime as ort; print(ort.__version__)"   # must print 1.15.1
```
Observed in the project's local WSL2 Ubuntu 26.04 environment (glibc 2.43), 2026-12-17. Older glibc (e.g. Ubuntu 22.04/24.04) does not need it. Record it in the manifest notes if you use it.

**`huggingface_hub`:** the YOLOv13 fork imports it unconditionally (`ultralytics/engine/model.py`) but does not declare it in its pyproject, so `import ultralytics` fails without it. `requirements.txt` now pins upstream's `huggingface-hub==0.23.2`.

**Albumentations: not in `requirements.txt`; do not add it on your own.** Ultralytics silently enables extra 1%-probability augmentations (blur, CLAHE, ...) whenever `albumentations` is importable, so its presence changes the training recipe. Upstream's `requirements.txt` lists `albumentations==2.0.4`; the project's environment does not include it. Whatever the final choice is (open item, flagged to Research/Tracking 2026-12-17), it must be the same for every run, and `pip_freeze.txt` records it. All commands run from the **repo root**: checkpoints contain classes from `models/` and only load when the repo root is importable.

**Pretrained weights** (COCO, [DEC-003](docs/tracking/decisions.md#dec-003)):

```bash
mkdir -p weights
curl -L -o weights/yolov13n.pt https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt
sha256sum weights/yolov13n.pt   # must be 6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7
```
`train.py` refuses to start if the hash differs.

## 3. Data (RUOD)

```bash
python scripts/download_ruod.py        # ~3.46 GiB, resumable; records/verifies SHA256 in configs/data/ruod_checksums.json
python scripts/prepare_ruod.py         # COCO JSON -> YOLO; official test kept; 15% val from train
```
- **Split:** if `configs/splits/ruod_{train,val}.txt` are in the repo, `prepare_ruod.py` **reuses** them, so everyone gets the identical split. Never pass `--recompute-split` (that changes the split, which needs a user DEC).
- If RUOD is not COCO JSON, the script stops with a description of what it found. Report this to the project; do not convert by hand.
- Output: `data/processed/ruod/ruod.yaml` (absolute paths), plus `annotations/instances_{val,test}.json` for AP_S/M/L.

## 4. Training commands

Each command trains one version for one seed. The recipe is `configs/train/common.yaml`; version files cannot change it.

| Order | Config | Version | Experiment | Runs |
|---|---|---|---|---|
| 1 | `configs/train/v0_baseline.yaml` | V0 | EXP-001 | seeds 0, 1, 2 |
| 2 | `configs/train/v1_lacfm_dc.yaml` | V1 | EXP-002 | seeds 0, 1, 2 |
| 3 | `configs/train/v1u_lacfm_dc_uncond.yaml` | V1-u (control) | EXP-003 | seeds 0, 1, 2 |
| gated | `configs/train/v2_dcep.yaml`, `v2u_dcep_uncond.yaml` | V2, V2-u | EXP-004/005 | after V1 closes |
| gated | `configs/train/v2c_v0base_dcep.yaml`, `v2cu_...` | contingency | EXP-004/005 | only if the V1-close DEC rejects LACFM-DC |
| gated | `configs/train/v3_cabw.yaml` | V3 | EXP-006 | after V2 closes (β = 0 arm = V2 runs) |
| gated | `configs/train/v4_final.yaml`, `v4_loo_*.yaml` | V4 | EXP-007 | after V3 closes |

```bash
mkdir -p runs
for S in 0 1 2; do
  python training/train.py --config configs/train/v0_baseline.yaml --seed $S --device 0 2>&1 | tee runs/v0_baseline_s$S.log
done
# same pattern for v1_lacfm_dc and v1u_lacfm_dc_uncond
```

- **Resume** after an interruption: `python training/train.py --config <same> --seed <same> --device 0 --resume runs/train/<run>/weights/last.pt`
- At the end of each run, `train.py` evaluates `last.pt` (the compared checkpoint) and `best.pt` on the **validation** split and writes `avx_val_last.json` / `avx_val_best.json`.
- `train.py` refuses: a dirty git tree (unless `--allow-dirty`, which is recorded), CPU training, multi-GPU, and a wrong weights hash.
- Do not change hyperparameters, seeds, image size or the split. Any `--batch` override is written to the manifest as a deviation and must apply to all runs.

## 5. Test split (once per version, only when asked)

```bash
python scripts/evaluate.py --weights runs/train/v1_lacfm_dc_s0/weights/last.pt --version V1 --seed 0 --split test --confirm-test-close
```
Run this only when Tracking requests the version close. The ledger `runs/test_eval_ledger.json` blocks repeats.

## 6. Optional: ONNX export and CPU latency (the project also runs these locally)

```bash
python scripts/export_onnx.py --model configs/baseline_yolov13n.yaml --out runs/onnx/v0.onnx --is-baseline
python scripts/export_onnx.py --model runs/train/v1_lacfm_dc_s0/weights/last.pt --out runs/onnx/v1_s0.onnx --baseline-ops runs/onnx/v0.onnx.report.json
python scripts/benchmark.py --onnx runs/onnx/v1_s0.onnx --pt runs/train/v1_lacfm_dc_s0/weights/last.pt --threads 4 --out runs/bench/v1_s0.json
```
Raspberry Pi latency has **not been measured** by the project.

## 7. What to return

See [handover/results_template/README.md](handover/results_template/README.md): every run directory, `runs_summary.csv`, `per_class.csv`, `pip_freeze.txt`, the logs, and the test ledger.

## Links
- Depends on: [PROJECT_DIRECTION.md](PROJECT_DIRECTION.md), [DEC-003](docs/tracking/decisions.md#dec-003), [DEC-004](docs/tracking/decisions.md#dec-004), [frozen protocol](docs/tracking/targets_vs_results.md#frozen-protocol), [research_methodology.md](docs/research/research_methodology.md#protocol), [architecture.md](docs/architecture.md), [HO-002](docs/handoffs/HO-002_v0_v4_implementation.md)
- Used by: the external trainer, Tracking (final handover report), Testing (L3 smoke commands)
