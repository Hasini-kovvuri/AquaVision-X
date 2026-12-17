# Technology Inventory

What the project uses. Values not yet inspected are "to be verified at G0" (Development recon, PROJECT_DIRECTION §16). Updated whenever anything changes.

## Hardware and OS (this PC: development, L1–L3 and CPU smoke tests only; no full training — [DEC-004](decisions.md#dec-004) replaces [DEC-002](decisions.md#dec-002); [RISK-003](risks.md#risk-003))

Full training and the per-version test evaluation run on an **external GPU machine** operated by a third party; its hardware and software are not yet known and must be captured in the returned results template.

**Deployment target constraint (DEC-004):** every version must export to ONNX (future Raspberry Pi); no flash-attn, no FFT, no deformable convolution.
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
| Python | **Not installed** (only the Microsoft Store alias in WindowsApps; re-checked by tracking 2026-12-16 20:57: `python3 --version` → "Python was not found"); no conda or uv found. Installing Python is a system-level install, not covered by [DEC-003](decisions.md#dec-003) or [DEC-004](decisions.md#dec-004). **Project-local attempt 2026-12-16:** the orchestrator downloaded the official python.org Python 3.11.9 NuGet package (17,478,009 bytes, size confirmed by tracking) to `.tools/dl/python.zip` (git-ignored). Extracting and running it was **denied by the Claude Code auto-mode permission classifier** (treated as circumventing the system-install approval rule); nothing was extracted or run. Blocks L1–L3, ONNX export check and sample preparation until the user approves an install or provides Python ([RISK-006](risks.md#risk-006)). | Orchestrator G0 check and orchestrator report, 2026-12-16 |
| PyTorch | Not installed (no Python) | Orchestrator G0 check, 2026-12-16 |
| CUDA / cuDNN | Not available (no NVIDIA GPU) | Orchestrator G0 check, 2026-12-16 |
| Other packages | None installed (pymupdf install not started) | Orchestrator G0 check, 2026-12-16 |
| Profilers / loggers | not chosen yet | — |

## Code
| Item | Value |
|---|---|
| Project repository | https://github.com/Hasini-kovvuri/AquaVision-X (public); branch `main`; latest commit at initialization `03ac212` "Initial agent setup" |
| YOLOv13 implementation (repo, commit, license) | **Official `iMoonLab/yolov13`** (https://github.com/iMoonLab/yolov13; verified via the arXiv 2506.17733 abstract), git **submodule** `third_party/yolov13` pinned at **`73289949533efac82bb5f72ec19b746618656bd2`** (2025-11-18; confirmed by Tracking 2026-12-16 with `git ls-files -s`; `.gitmodules` + gitlink staged, not committed). **Licence AGPL-3.0** (LICENSE header read by Tracking; user informed, proceeding unless they object, [RISK-008](risks.md#risk-008)). Base Ultralytics 8.3.63 (package name `ultralytics`; install with `pip install -e third_party/yolov13`, never PyPI). Upstream pins torch 2.2.2 and Python 3.11. No upstream edits (AVX-PATCH list empty). flash-attn: optional, auto-fallback; **disabled** in training, evaluation and export by the frozen protocol. Source: [HO-001](../handoffs/HO-001_reconnaissance.md), [MSG-008](../comms/inbox/tracking.md#msg-008) |
| Pretrained weights | `weights/yolov13n.pt` (COCO), from https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt, 10,570,688 B, SHA256 `6653035017b0f111f80ec11ed914874ea85699b104aeac1e46e517d16889d6b7`. This matches GitHub's release digest and was re-computed by Tracking 2026-12-16. Git-ignored. Loading is **unverified** (needs Python) |
| Frozen targets file | `docs/research/performance_targets.md`, frozen 2026-12-16, SHA256 `d8cdd563a0a5f3a4d841b7550d7120371f43f8981019a8de60215fc87d0f7a59`, git blob `b1881f7dd71f9d2a05580d3d4cb2c8a1b5ce0c36` ([FRZ-001](targets_vs_results.md#freeze-2026-12-16)) |

## Data ([DEC-001](decisions.md#dec-001))
| Item | Value |
|---|---|
| Dataset | RUOD (only dataset; no DUO, no cross-dataset evaluation) |
| Version / source / license | Official: github.com/dlut-dimt/RUOD. Download source in use: GitHub release parts at `xiaoDetection/RUOD` (linked from the official README), 2,097,152,000 B + 1,616,302,080 B (about 3.46 GiB), **no published checksums**. Other mirrors (Baidu, DLUT Pan, Google Drive) need a browser. Licence: to be verified |
| Present locally? | **Download in progress, partial; checksums pending** (under [APR-002](approvals.md#apr-002)) into `data/raw/ruod_download/`. The first attempt was interrupted by a connection reset at about 180 MB / 112 MB of 2,097,152,000 / 1,616,302,080 B, and is being resumed with `curl -C -`. Tracking observed `partaa` 187,461,801 B and `partab` 111,803,072 B at 2026-12-17 06:38 IST. Not extracted, not validated (G1 not passed) |
| Splits | Official train (9,800) / test (4,200), as reported by FEAPN; to be confirmed. AVX val = 15% of official train, fixed seed ([DEC-003](decisions.md#dec-003)); split files not yet created. Any change requires a DEC |
| Class mapping | 10 classes (per Research); mapping to be verified at G1. Any change requires a DEC |

## Agents
| Agent | Role | Writes to |
|---|---|---|
| orchestrator (main session) | Runs the pipeline, delivers messages, relays questions and approvals to the user | — |
| research | Literature, overlap analysis, performance targets, hypotheses, experiment design, root-cause analysis | `docs/research/` |
| development | Recon, baseline, approved modules, bug fixes, configs, inference, demo | `models/`, `configs/`, `training/`, `datasets/`, `inference/`, `app/`, `docs/architecture.md` |
| testing | Data validation, tests, controlled runs, evaluation, comparison against targets, bug trace-back | `tests/`, `evaluation/`, `runs/`, `docs/test_reports/` |
| tracking | Records activity, messages, loops, decisions, tools, environment, traceability, reports | `docs/tracking/` |

## Links
- Depends on: [CLAUDE.md §1](../../CLAUDE.md), [decisions.md](decisions.md), Development recon report (not yet produced), orchestrator G0 hardware check 2026-12-16 ([RPT-001](reports/RPT-001.md))
- Used by: [experiment_registry.csv](experiment_registry.csv), [risks.md](risks.md), RPT-process in [reports/](reports/README.md)
