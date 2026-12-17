# Technology Inventory

What the project uses. Values not yet inspected are "to be verified at G0" (Development recon, PROJECT_DIRECTION §16). Updated whenever anything changes.

## Hardware and OS (this PC: development, L1–L3 and CPU smoke tests only; no full training — [DEC-004](decisions.md#dec-004) replaces [DEC-002](decisions.md#dec-002); [RISK-003](risks.md#risk-003))

Full training and the per-version test evaluation run on an **external GPU machine** operated by a third party; its hardware and software are not yet known and must be captured in the returned results template.

**Deployment target constraint (DEC-004):** every version must export to ONNX (future Raspberry Pi); no flash-attn, no FFT, no deformable convolution. **Update 2026-12-17 ([DEC-007](decisions.md#dec-007)):** Raspberry Pi deployment and the demo app are out of scope for now; the ONNX-export rule is kept.
| Item | Value | Source |
|---|---|---|
| OS | Windows 11 Home | Orchestrator / session environment, 2026-12-17 |
| CPU | AMD Ryzen 5 7520U, 4 cores / 8 threads | Orchestrator G0 hardware check, 2026-12-16 |
| RAM | 16,368,721,920 bytes (~16 GB) | Orchestrator G0 hardware check, 2026-12-16 |
| GPU | AMD Radeon(TM) Graphics (integrated, Ryzen 5 7520U), driver 32.0.11020.16. **No NVIDIA GPU:** `nvidia-smi` absent, no `C:\Program Files\NVIDIA Corporation`. **No CUDA.** | Orchestrator G0 hardware check, 2026-12-16 |
| VRAM | AdapterRAM reported 512 MB (integrated) | Orchestrator G0 hardware check, 2026-12-16 |
| Disk C: | 476 GB total, 400 GB free | Orchestrator G0 hardware check, 2026-12-16 |

## Software
| Item | Value | Source |
|---|---|---|
| Git | 2.56.1 for Windows | Orchestrator, 2026-12-17 |
| WSL2 / Linux | **WSL2, distro Ubuntu 26.04.1 LTS** (`wsl -l -v`: Ubuntu, version 2), Linux user `gunji`, glibc 2.43, 8 vCPU / ~7 GB RAM visible. Installed and set up **by the user** (2026-12-17). **All Python, PyTorch, tests and ONNX export run inside WSL** on the same folder, `/mnt/c/Projects/Aquvision-X` (moved out of OneDrive 2026-12-17, see [RISK-010](risks.md#risk-010); was `/mnt/c/Users/gunji/OneDrive/Desktop/Aquvision-X`); files are still edited from Windows. Ubuntu's own `python3` is 3.14.4 and is **not** used | User instruction + orchestrator check, 2026-12-17 |
| uv | 0.13.17 (x86_64-unknown-linux-gnu), installed inside Ubuntu with the official `astral.sh/uv/install.sh` into `~/.local/bin` (user-level, no sudo) | Orchestrator, 2026-12-17 |
| Python | **3.11.18** (uv-managed CPython, `~/.local/share/uv/python/cpython-3.11-linux-x86_64-gnu`), chosen to match the upstream pin (3.11). deadsnakes was not used: Ubuntu 26.04 already ships Python 3.14, and uv installs into the user's home without sudo. **Project venv `.venv-linux/`** in the repo root, created with `uv venv --python 3.11 .venv-linux`, git-ignored (`.gitignore` updated). Windows side: still no Python. The earlier Windows attempt is withdrawn: `.tools/dl/python.zip` (Python 3.11.9 NuGet package, 17,478,009 B, never extracted or run) and the empty `.tools/` folder were **deleted on the user's instruction** on 2026-12-17. The stale Windows stubs `.venv/` and `.venv311/` (no working interpreter) remained until 2026-12-17, when they were **deleted on the user's instruction** ([APR-011](approvals.md#apr-011)). Resolves the blocker in [RISK-006](risks.md#risk-006) | Orchestrator, 2026-12-17 |
| PyTorch | **torch 2.2.2+cpu, torchvision 0.17.2+cpu** (CPU-only build from `https://download.pytorch.org/whl/cpu`), `torch.cuda.is_available()` = False, 4 intra-op threads. Same versions as the GPU Profile A pins | Orchestrator, import check 2026-12-17 |
| CUDA / cuDNN | Not available (no NVIDIA GPU); not needed on this PC | Orchestrator G0 check, 2026-12-16 |
| Other packages (in `.venv-linux`) | Installed with `uv pip install -r requirements.txt`. Import-verified: numpy 1.26.4, opencv-python 4.9.0.80, onnx 1.14.0 (checker OK), onnxruntime 1.15.1 (CPUExecutionProvider only), onnxslim 0.1.31, pycocotools 2.0.7, scipy 1.13.0, PyYAML 6.0.1, pytest 8.2.2, ultralytics 8.3.63 (editable, from `third_party/yolov13`; prints "FlashAttention is not available … Using scaled_dot_product_attention", as the protocol requires). Unpinned transitive package: pandas 3.0.6 (fork floor >= 1.1.4). `protobuf==7.37.0` is now **pinned** in requirements.txt (locally checked; fallback 4.25.x unverified). `huggingface-hub==0.23.2` (upstream pin) was first added by hand because the fork imports it undeclared; Development has now **pinned it in requirements.txt** ([MSG-021](../comms/inbox/tracking.md#msg-021), uncommitted). `albumentations` is deliberately **not installed** (Ultralytics silently adds augmentations when present; protocol question open, [RISK-011](risks.md#risk-011)) | Orchestrator, 2026-12-17 |
| Known environment quirk | onnxruntime 1.15.1's Linux `.so` requests an executable stack, which glibc ≥ 2.41 refuses ("cannot enable executable stack … Invalid argument"). Workaround: environment variable **`GLIBC_TUNABLES=glibc.rtld.execstack=2`** for every Python run. No binary was patched and no pin was changed. Documented in requirements.txt and README_TRAINING.md §2 by Development ([MSG-021](../comms/inbox/tracking.md#msg-021)) | Orchestrator, 2026-12-17 |
| How to run | `wsl --cd /mnt/c/Projects/Aquvision-X -- env GLIBC_TUNABLES=glibc.rtld.execstack=2 .venv-linux/bin/python <script>` | Orchestrator, 2026-12-17 |
| `.venv-linux` rebuild | **2026-12-17**, after the repo move: rebuilt with `uv venv --python 3.11.18` + `uv pip install` (torch 2.2.2 / torchvision 0.17.2 from the CPU index, then `-r requirements.txt`). Verified: Python 3.11.18, torch 2.2.2+cpu, numpy 1.26.4, onnx 1.14.0, onnxruntime 1.15.1, huggingface-hub 0.23.2, ultralytics 8.3.63 editable from `/mnt/c/Projects/Aquvision-X/third_party/yolov13`, `USE_FLASH_ATTN=False`; albumentations and flash_attn not importable. L1+L2 reproduce TR-001 (222 passed / 5 failed / 14 errors, the same BUG-001 set; `runs/tests/pytest_rebuild_2026-12-17.xml`). Windows `.venv` / `.venv311` deleted (unused) | Orchestrator, 2026-12-17 |
| Claude Code allow-list | Adding `wsl` to `.claude/settings.json` was **blocked by the auto-mode classifier** (an agent editing its own permissions) and is pending the user | Orchestrator, 2026-12-17 |
| Profilers / loggers | not chosen yet | — |

## Code
| Item | Value |
|---|---|
| Project repository | https://github.com/Hasini-kovvuri/AquaVision-X (public); branch `main`; **licence AGPL-3.0** ([DEC-010](decisions.md#dec-010); `LICENSE` at the repo root). `origin/main` = `20feb5c` "Research summary for the academic guide + PDFs in handover/for_guide" (checked by Tracking 2026-12-17). Uncommitted at that time: `scripts/prepare_ruod.py` and `docs/architecture.md` §11 (DEC-006, in progress), `configs/splits/` (untracked) |
| YOLOv13 implementation (repo, commit, license) | **Official `iMoonLab/yolov13`** (https://github.com/iMoonLab/yolov13; verified via the arXiv 2506.17733 abstract), git **submodule** `third_party/yolov13` pinned at **`73289949533efac82bb5f72ec19b746618656bd2`** (2025-11-18; confirmed by Tracking 2026-12-16 with `git ls-files -s`; `.gitmodules` + gitlink staged, not committed). **Licence AGPL-3.0** (LICENSE header read by Tracking; user informed, proceeding unless they object, [RISK-008](risks.md#risk-008)). Base Ultralytics 8.3.63 (package name `ultralytics`; install with `pip install -e third_party/yolov13`, never PyPI). Upstream pins torch 2.2.2 and Python 3.11. No upstream edits (AVX-PATCH list empty). flash-attn: optional, auto-fallback; **disabled** in training, evaluation and export by the frozen protocol. Source: [HO-001](../handoffs/HO-001_reconnaissance.md), [MSG-008](../comms/inbox/tracking.md#msg-008) |
| Pretrained weights | `weights/yolov13n.pt` (COCO), from https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt, 10,570,688 B, SHA256 `6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7`. This matches GitHub's release digest and was re-computed by Tracking 2026-12-16. Git-ignored. Loading into nc = 10 models follows [DEC-005](decisions.md#dec-005): 847/898 tensors loaded, 51 nc-dependent Detect cv3 tensors at random init (verified in [TR-002](../test_reports/TR-002.md)) |
| Frozen targets file | `docs/research/performance_targets.md`, frozen 2026-12-16, SHA256 `d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59`, git blob `b1881f7dd71f9d2a05580d3d4cb2c8a1b5ce0c36` ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) |

## Data ([DEC-001](decisions.md#dec-001))
| Item | Value |
|---|---|
| Dataset | RUOD (only dataset; no DUO, no cross-dataset evaluation) |
| Version / source / license | Official: github.com/dlut-dimt/RUOD. Download source in use: GitHub release parts at `xiaoDetection/RUOD` (linked from the official README), 2,097,152,000 B + 1,616,302,080 B (about 3.46 GiB), **no published checksums**; SHA256 recorded on first verified download in `configs/data/ruod_checksums.json`: partaa `a2ca5015…84c6bb`, partab `e71df1af…325f43` (nothing to compare against). Other mirrors (Baidu, DLUT Pan, Google Drive) need a browser. Licence: to be verified |
| Present locally? | **Download COMPLETE** (2026-12-17, under [APR-002](approvals.md#apr-002)) in `data/raw/ruod_download/`; both part sizes match (2,097,152,000 / 1,616,302,080 B) and SHA256 recorded (see above; checked by Tracking against `configs/data/ruod_checksums.json`). **Join + extraction into `data/raw/ruod/` RUNNING** (`scripts/download_ruod.py`). Not yet validated: `prepare_ruod.py` (dHash split) and `make_sample.py` not run; **G1 not passed**. Storage: parts + tar + extracted about 11 GB inside the OneDrive folder ([RISK-010](risks.md#risk-010)) **Update 2026-12-17:** extraction complete in `data/raw/ruod/RUOD` (9,800 train + 4,200 test images; checked at the repo move, [RISK-010](risks.md#risk-010)); storage now outside OneDrive. `prepare_ruod.py` run 1 wrote `data/processed/ruod/` and the split files but stopped on `008431.jpg` ([DEC-006](decisions.md#dec-006)); `make_sample.py` not yet run; G1 not passed |
| Splits | Official train 9,800 / test 4,200 (confirmed from `instances_{train,test}.json`, 2026-12-17). **Frozen DEC-003 split generated 2026-12-17:** train 8,330 / val 1,470 (15% of official train, near-duplicate-aware dHash groups, seed 0), test 4,200 unchanged; files `configs/splits/` (SHA256 in [experiments.md](experiments.md#data-ruod-split)). Leakage: 887/4,200 test images have a train near-duplicate ([RISK-012](risks.md#risk-012)). Any change requires a DEC |
| Class mapping | 10 classes by category id: holothurian, echinus, scallop, starfish, fish, corals, diver, cuttlefish, turtle, jellyfish (`split_manifest.json`). Formal G1 check not yet done. Any change requires a DEC |

## Agents
| Agent | Role | Writes to |
|---|---|---|
| orchestrator (main session) | Runs the pipeline, delivers messages, relays questions and approvals to the user | — |
| research | Literature, overlap analysis, performance targets, hypotheses, experiment design, root-cause analysis | `docs/research/` |
| development | Recon, baseline, approved modules, bug fixes, configs, inference, demo (out of scope for now, DEC-007) | `models/`, `configs/`, `training/`, `datasets/`, `inference/`, `app/`, `docs/architecture.md` |
| testing | Data validation, tests, controlled runs, evaluation, comparison against targets, bug trace-back | `tests/`, `evaluation/`, `runs/`, `docs/test_reports/` |
| tracking | Records activity, messages, loops, decisions, tools, environment, traceability, reports; paper-ready records and the final paper draft ([DEC-009](decisions.md#dec-009)) | `docs/tracking/`, `docs/paper/` |

## Links
- Depends on: [CLAUDE.md §1](../../CLAUDE.md), [decisions.md](decisions.md), Development recon report (not yet produced), orchestrator G0 hardware check 2026-12-16 ([RPT-001](reports/RPT-001.md))
- Used by: [experiment_registry.csv](experiment_registry.csv), [risks.md](risks.md), RPT-process in [reports/](reports/README.md)
