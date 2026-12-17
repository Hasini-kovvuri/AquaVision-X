<a id="ho-001"></a>
# HO-001 — Project Reconnaissance (PROJECT_DIRECTION §16), static

Author: development agent · Date: 2026-12-16 21:10 IST · Recipients: orchestrator, tracking, research, testing
Mode: **static only.** No Python was installed, extracted or run ([RISK-006](../tracking/risks.md#risk-006)). Nothing was trained. Every graph fact is **derived from the YAML and parser code, not executed**.
Detailed graph and analysis: [docs/architecture.md](../architecture.md).

```text
AQUAVISION-X — PROJECT RECONNAISSANCE
```

## 1. Workspace status

- Git repo on `main`. Last commit `fe11f7f`. Working tree has uncommitted docs from other agents (tracking, comms) and the orchestrator's edits to CLAUDE.md, PROJECT_DIRECTION.md and .gitignore.
- New from this task (uncommitted):
  - `third_party/yolov13`: git submodule, **staged** together with `.gitmodules`, pinned to `7328994`
  - `weights/yolov13n.pt` (git-ignored)
  - [docs/architecture.md](../architecture.md)
  - this file
- No code directories exist yet (`models/`, `configs/`, `training/`, `datasets/`, `tests/`, `evaluation/`).
- `.tools/dl/python.zip` is present but untouched. It awaits the user's decision.

## 2. Existing code and repository structure

- Before this task, the repo had no model, training or dataset code. It held only docs (`docs/research`, `docs/tracking`, `docs/comms`) and `sources/papers/*.pdf` (git-ignored).
- YOLOv13 was cloned from https://github.com/iMoonLab/yolov13 into `third_party/yolov13`:
  - The repo is confirmed official: it is not a fork, and the arXiv 2506.17733 abstract and the local paper PDF both point to it.
  - **Commit `73289949533efac82bb5f72ec19b746618656bd2`** (2025-11-18). This is the same commit Research inspected.
  - **License AGPL-3.0.**
  - Built on Ultralytics 8.3.63, and the package name is still `ultralytics`.
- **Choice: git submodule**, pinned to that commit (plain HTTPS, no login).
  - Why: it keeps the AGPL code byte-identical and separate, avoids committing 63 MB of upstream code (including `paper-yolov13.pdf` and assets), and records the exact commit in the gitlink.
  - The external trainer must run `git clone --recursive`, or `git submodule update --init`.
  - Fallback if the upstream repo disappears: vendor from the local clone at the same commit.
- **License note:** AquaVision-X code imports and extends AGPL-3.0 code. If the project is distributed or served over a network, our code must be AGPL-compatible. Recommendation: license AquaVision-X under AGPL-3.0. This is a user question (§8).

## 3. Hardware and software environment

| Item | Value | Source |
|---|---|---|
| OS | Windows 11 Home Single Language 10.0.26300 | `systeminfo` |
| CPU | AMD Ryzen 5 7520U, 4 cores / 8 threads | `Win32_Processor` |
| RAM | 16,368,721,920 B (about 15.2 GiB) | `Win32_ComputerSystem` |
| GPU | AMD Radeon(TM) Graphics (integrated), AdapterRAM 536,870,912 B (512 MiB), driver 32.0.11020.16 | `Win32_VideoController` |
| NVIDIA / CUDA | **None** (`nvidia-smi` not found) | `where` |
| Python | **None usable.** `python.exe`/`python3.exe` in `WindowsApps` are Microsoft Store alias stubs and were not run. `py` is not found. | `where` |
| PyTorch | not installed (no Python) | — |
| Disk | C: 476 GB total, **401 GB free** | `df` |
| Tools | git 2.56.1, curl (Git and System32) | `where` |

Implication ([DEC-004](../tracking/decisions.md#dec-004)): this PC can host code, static review, and later (once Python exists) CPU L1–L3 tests and ONNX export. It cannot train.

## 4. YOLOv13n implementation findings

Full detail is in [architecture.md §2–§5](../architecture.md).

- **Model YAML:** `ultralytics/cfg/models/v13/yolov13.yaml`, scale `n` = [0.50, 0.25, 1024].
  - The graph has 33 layers.
  - Backbone: Conv, DSC3k2, DSConv and A2C2f (area attention, area=4 at P4 and 1 at P5).
  - Head: HyperACE (L9) → DownsampleConv/Upsample → **7 FullPAD_Tunnel gates** → PAN with DSC3k2 → Detect.
- **Tap points (n scale, 640 input):**
  - L4 P3 **128 @ 80×80** (s8)
  - L6 P4 **128 @ 40×40** (s16)
  - L8 P5 **256 @ 20×20** (s32)
  - L9 HyperACE **128 @ 40×40**
- **Detect inputs:** layers 23/27/31, i.e. the FullPAD outputs, with **64/128/256 @ 80/40/20**.
- **Detect head details:** reg_max 16; non-legacy DWConv cls branch; box hidden 64; cls hidden 64 at nc=10.
- **Answers to MSG-002's five checks:**
  - (a) The channel values above agree with Research's derived values. They are not measured.
  - (b) Flash-attn is optional. There is an automatic fallback (plain matmul + softmax) on CPU, without CUDA, on SM < 8, or when `flash_attn` is missing.
  - (c) There are **4 hyperedges** for n (YAML 8 × 0.5 in the parser).
  - (d) **There is no FuseModule mismatch at n**: 128 + 128 + 256 = 512 = 4·128. The code implicitly requires C(P3) = C(P4) and C(P5) = 2·C(P4).
  - (e) The loss is `v8DetectionLoss`: BCE cls + **CIoU** box + DFL, with the TAL assigner (topk 10, α 0.5, β 6), gains 7.5/0.5/1.5.
- **Entry points:**
  - `YOLO().train/val/predict/export` (`engine/model.py`)
  - `DetectionTrainer`, `DetectionValidator` and `DetectionPredictor` in `models/yolo/detect/`
  - `engine/exporter.py`
  - Dataset: `data/dataset.py` `YOLODataset`, which expects YOLO txt labels
- **ONNX:** once flash-attn is bypassed, no op in the YOLOv13n graph is expected to block export.
  - Constraints: fixed imgsz that is a multiple of 32 (because of the area-attention reshape and the 2× pooling/upsampling).
  - `einsum` and deformable ops exist in the code base but are not in the v13 graph.
  - **Not verified by execution.**
- **Upstream `requirements.txt` hazards:**
  - It lists a Linux-only cp311 flash-attn wheel filename, so it fails on Windows.
  - It lists both `onnxruntime` and `onnxruntime-gpu`, which conflict.
  - It pins torch 2.2.2 and Python 3.11.
  - AquaVision-X will need its own `requirements.txt`, with no flash-attn and with the fork installed via `pip install -e third_party/yolov13`. **Do not `pip install ultralytics`** from PyPI: same package name, different code. The checkpoints unpickle `HyperACE` and related classes only from this fork.
- **Weights:**
  - `weights/yolov13n.pt` downloaded from the GitHub release (`https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt`).
  - Size 10,570,688 B.
  - **SHA256 `6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7`**, which matches the GitHub API `digest` for the asset.
  - Whether the weights load into the code at `7328994` is **not verified** (needs Python). The model code last changed before the weights upload, and that change was docstrings only.

## 5. Dataset status (RUOD)

- **Not present locally. Not downloaded** (per instruction).
- Official repo: https://github.com/dlut-dimt/RUOD (Apache-2.0 for the repo files). Its README lists:
  - DLUT Pan `http://pan.dlut.edu.cn/share?id=ynp3v2tkkiiq` (browser share page)
  - an "alternate link" to https://github.com/xiaoDetection/
  - Baidu Pan `https://pan.baidu.com/s/1NohHMM_2zVhgi-CljIHHdw` (passcode in RUOD.txt; needs a browser/account)
- https://github.com/xiaoDetection/RUOD (linked from the official README) provides:
  - Google Drive (3.4 GB, browser or large-file confirmation)
  - **GitHub release assets with direct, non-interactive URLs**:
    - `RUOD.tar.partaa`, 2,097,152,000 B: https://github.com/xiaoDetection/RUOD/releases/download/untagged-4f7c7ab75187d68b6449/RUOD.tar.partaa
    - `RUOD.tar.partab`, 1,616,302,080 B: https://github.com/xiaoDetection/RUOD/releases/download/untagged-4f7c7ab75187d68b6449/RUOD.tar.partab
    - Total **3,713,454,080 B (about 3.46 GiB)**. Reassemble with `cat RUOD.tar.part* > RUOD.tar && tar -xf RUOD.tar`.
    - **No checksums are published** (API `digest: null`). We should record our own SHA256 on first download.
- **Format, class list and split sizes: unverified until downloaded.** The literature describes COCO-style JSON, 10 classes, and a 9,800/4,200 train/test split; this must be checked on the actual files. A COCO→YOLO conversion step is needed in either case. Validation split: 15% of train, fixed seed ([DEC-003](../tracking/decisions.md#dec-003)).

## 6. Risks and blockers

1. **No Python** ([RISK-006](../tracking/risks.md#risk-006)). This blocks every check above that needs execution: the weights load, parser graph, forward pass, ONNX export and RUOD conversion.
2. **AGPL-3.0** obligations for derived code (§2).
3. **Flash-attn precision divergence:** if the external trainer has flash-attn on an Ampere+ GPU, training uses fp16 attention while the exported ONNX uses the fp32 fallback.
4. **Parser limits for custom modules:** they must be channel-preserving and single-input, and their arguments are not width-scaled. Inserting a layer forces renumbering of every downstream index ([architecture.md §7](../architecture.md)).
5. Taps 4/6/8 must keep 128/128/256 channels, or HyperACE's FuseModule breaks.
6. The upstream `requirements.txt` is not installable on Windows as written.
7. `check_amp` downloads `yolo11n.pt` on CUDA. An offline trainer gets a warning, and AMP may be disabled.
8. The RUOD mirror has no checksums, and the GitHub "untagged" release URL could change.

## 7. Recommended next action

1. The user resolves the Python blocker. Python 3.11 matches upstream pins; it needs a project-local venv.
2. Then Development creates `requirements.txt`, `models/registry.py` (no modules) and `configs/models/avx_v0_yolov13n.yaml` (a verbatim upstream copy, n scale only).
3. Testing runs: weights load + parser graph dump (to confirm §4 numbers), CPU forward pass, and ONNX export of V0.
4. In parallel, download RUOD via the GitHub release parts (pre-approved by [DEC-003](../tracking/decisions.md#dec-003), about 3.5 GiB, disk is ample) once the orchestrator says go.

## 8. Questions requiring user input

1. Python: approve a project-local Python 3.11 (for example, extracting `.tools/dl/python.zip`) or install one yourself?
2. Flash-attn for the external trainer: **disable it in training too** (recommended, for numerical parity with ONNX export), or allow it for speed?
3. License: is the project OK with AGPL-3.0 obligations (recommended: license AquaVision-X under AGPL-3.0)?
4. Is the submodule approach OK, or do you prefer vendoring the source into the repo?
5. RUOD download: go ahead now via the GitHub release parts (about 3.46 GiB)?

## 9. Proposed handover repo layout ([DEC-004](../tracking/decisions.md#dec-004))

```text
AquaVision-X/
├── third_party/yolov13/            # submodule @7328994, pristine (AGPL-3.0)              [dev, read-only]
├── requirements.txt                # CPU/dev env; no flash-attn; -e third_party/yolov13     [dev]
├── requirements-gpu.txt            # trainer env (CUDA torch), still no flash-attn by default [dev]
├── README_TRAINING.md              # handover: setup, commands, GPU needs, time per run     [dev]
├── configs/
│   ├── data/ruod.yaml              # generated paths, names (10 classes, verified later)   [dev]
│   ├── models/avx_v0_yolov13n.yaml # V0 = upstream copy, n scale only                      [dev]
│   ├── models/avx_v{1..4}_yolov13n.yaml  # one per approved REC, renumbered indices          [dev]
│   ├── baseline_yolov13n.yaml      # V0 experiment config (hyp, imgsz, epochs, seeds)       [dev]
│   └── experiments/v{0..4}_seed{0,1,2}.yaml  # 3 seeds per version (DEC-004)                [dev]
├── models/
│   ├── registry.py                 # injects AVX modules into ultralytics.nn.tasks; USE_FLASH_ATTN=False [dev]
│   └── modules/*.py                # one file per approved REC (none yet)                  [dev]
├── training/train.py, losses.py, callbacks.py   # trainer subclass, V4 loss flag, JSON logging [dev]
├── datasets/download_ruod.py, prepare_ruod.py (COCO→YOLO, 15% val seed), inspect_dataset.py, validate_annotations.py [dev]
├── inference/export_onnx.py (CPU, static imgsz), predict_image.py, predict_video.py   [dev]
├── evaluation/evaluate.py, metrics.py, benchmark.py                                    [testing]
├── tests/test_*.py (L1 unit, L2 graph invariants, L3 smoke, ONNX export)               [testing]
├── handover/results_template/      # files the trainer fills and returns (schema agreed with tracking) [dev + tracking]
├── data/ (raw, processed; ignored) · weights/ (ignored) · runs/ (ignored)
└── docs/ (architecture.md, handoffs/, research/, tracking/, test_reports/, comms/)
```

Module flags: the version is selected by choosing the model YAML. Module hyperparameters are YAML args. The V4 loss is a training flag in the experiment config. Hook mechanism and constraints: [architecture.md §7](../architecture.md).

## Links

- Depends on: [PROJECT_DIRECTION.md §10, §11, §16](../../PROJECT_DIRECTION.md), [CLAUDE.md](../../CLAUDE.md), [DEC-001](../tracking/decisions.md#dec-001), [DEC-003](../tracking/decisions.md#dec-003), [DEC-004](../tracking/decisions.md#dec-004), [MSG-002](../comms/inbox/development.md#msg-002), [MSG-005](../comms/broadcast.md#msg-005), [RISK-006](../tracking/risks.md#risk-006)
- Used by: [architecture.md](../architecture.md), Research REC drafting (tap channels, parser constraints), Testing L1–L3 planning, Tracking ([status.md](../tracking/status.md), [tech_inventory.md](../tracking/tech_inventory.md), [traceability.md](../tracking/traceability.md))
