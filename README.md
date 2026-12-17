# AquaVision-X

**Small, ONNX-exportable additions to YOLOv13n for underwater object detection on RUOD.**

AquaVision-X is an academic research project. It asks whether a few lightweight, degradation-aware modules improve the YOLOv13n detector on underwater images without making it much larger or slower. Each idea is tested as a separate version against the unmodified baseline, with matched control models and 3 seeds per configuration.

> **Status (2026-12-17): model build and testing.** The code and its CPU test suite (unit, graph, 1-epoch smoke and ONNX-export tests) are the current focus; see [docs/test_reports/](docs/test_reports/). **No model has been trained yet, so this repository contains no accuracy results.** The GPU training handover (Kaggle notebook and scripts) is an **untested draft** and Kaggle work is paused ([DEC-011](docs/tracking/decisions.md#dec-011)). Any figure from a published paper is "reported by" that paper and is not an AquaVision-X result.

## Versions

| Version | What it adds | Control |
|---|---|---|
| V0 | Unmodified YOLOv13n (COCO-pretrained), 10 RUOD classes | n/a |
| V1 | A degradation estimator (a fixed map of brightness, contrast, colour cast and blur, with no learned weights) plus **LACFM-DC**, which uses that map to choose between 3×3, 5×5 and 7×7 context filters at P3–P5 | V1-u (same model, degradation map replaced by zeros) |
| V2 | V1 plus **DC-EdgePrior**, a fixed Sobel edge prior gated by the degradation map at P3–P4 | V2-u |
| V3 | **CABW**, a category-adaptive box-loss weight used only during training (a controlled replication of the MCAWIoU idea) | the same model without CABW |
| V4 | Consolidation and leave-one-out ablations | n/a |

Every new module starts as an exact identity, so at initialisation each version computes the same output as V0. Every version must export to ONNX: no flash-attention, FFT or deformable convolution.

The research basis, the overlap analysis against prior work, and the frozen performance targets are in [docs/research/RESEARCH_SUMMARY.md](docs/research/RESEARCH_SUMMARY.md) (PDF: [handover/for_guide/](handover/for_guide/)).

## Repository structure

| Path | Contents |
|---|---|
| `models/` | AquaVision-X modules (`modules/`), runtime registration with Ultralytics (`registry.py`), COCO→version weight remapping (`weight_remap.py`) |
| `configs/` | Model YAMLs per version, the shared training recipe (`train/common.yaml`), per-version run files, frozen RUOD split files (`splits/`) |
| `training/` | `train.py` entry point, trainer subclass (remapped init, CABW), losses, run manifests |
| `scripts/` | RUOD download and preparation, smoke-sample builder, evaluation, ONNX export with op policy, CPU benchmark |
| `tests/` | pytest suite: L1 unit tests and L2 graph tests (CPU, synthetic data) |
| `handover/` | Training handover package (draft, untested): Kaggle notebook and run/status/fetch scripts (`kaggle/`), results template, guide PDFs ([handover/README.md](handover/README.md)) |
| `third_party/yolov13` | Upstream YOLOv13 as a git submodule pinned at `7328994`, **unmodified** |
| `docs/` | Architecture notes, research, test reports, decision and experiment tracking, paper-ready records, agent message log |
| `PROJECT_DIRECTION.md` | The authoritative project specification |

The YOLOv13 code is never edited. AquaVision-X modules hook in at runtime when `import models` runs (see [docs/architecture.md](docs/architecture.md)).

## Setup

Python 3.11, Linux (on Windows, use WSL2). Clone with the submodule:

```bash
git clone --recursive https://github.com/Hasini-kovvuri/AquaVision-X.git
cd AquaVision-X
python3.11 -m venv .venv-linux && source .venv-linux/bin/activate
pip install torch==2.2.2 torchvision==0.17.2 --index-url https://download.pytorch.org/whl/cpu   # or the cu121 index for GPU
pip install -r requirements.txt          # installs third_party/yolov13 in editable mode
export GLIBC_TUNABLES=glibc.rtld.execstack=2   # only on glibc >= 2.41 (e.g. Ubuntu 26.04), for onnxruntime 1.15.1
```

Do not install `flash-attn`, the PyPI `ultralytics` package or `albumentations`. The reasons are in [requirements.txt](requirements.txt).

## Running the tests

Run from the repository root:

```bash
python -m pytest tests/ -p no:cacheprovider -rA     # full L1 + L2 suite
python -m pytest tests/ -m l1                       # unit tests only (-m l2: graph tests)
python -m pytest tests/test_lacfm.py                # one file
```

L3 smoke tests train each version for one epoch on CPU on a 200-image RUOD sample drawn from the train and val splits only. They need the prepared dataset (`scripts/prepare_ruod.py`, then `scripts/make_sample.py`):

```bash
python training/train.py --config configs/train/v1_lacfm_dc.yaml --seed 0 --smoke --device cpu
```

Test reports are in [docs/test_reports/](docs/test_reports/).

## Training

Full training needs a GPU and is not run in this repository. The recipe is in **[README_TRAINING.md](README_TRAINING.md)**; its Kaggle path is an untested draft, and epochs/batch size, Kaggle accounts and the Kaggle RUOD dataset are still to be decided. It covers environment pins, RUOD preparation with the frozen split, the Kaggle notebook and scripts, the run plan with version gating, resuming across sessions, and what to return in the results template.

## Licence

AquaVision-X is licensed under the **GNU Affero General Public License v3.0** ([LICENSE](LICENSE)). It builds on YOLOv13, which is AGPL-3.0 licensed.

## Credits

- **YOLOv13:** Lei et al., *YOLOv13: Real-Time Object Detection with Hypergraph-Enhanced Adaptive Visual Perception*, arXiv:2506.17733, 2025. Code: [iMoonLab/yolov13](https://github.com/iMoonLab/yolov13) (AGPL-3.0), based on [Ultralytics](https://github.com/ultralytics/ultralytics) 8.3.63.
- **RUOD dataset:** Fu et al., *Rethinking general underwater object detection: Datasets, challenges, and solutions*, Neurocomputing, 2023. Release mirror used: [xiaoDetection/RUOD](https://github.com/xiaoDetection/RUOD). Please follow the dataset's own terms of use.
- **COCO-pretrained YOLOv13n weights:** from the YOLOv13 release.
- Prior work this project builds on and compares against (YOLO-CAB, FEAPN, UADet, DeCoDet, SKNet, LSKNet and others) is listed in [docs/research/references.bib](docs/research/references.bib).
