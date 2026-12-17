# Methods Log — AquaVision-X

**Maintained by:** Tracking ([DEC-009](../tracking/decisions.md#dec-009)) · **State as of:** 2026-12-17

The exact experimental setup as known now. "Pending" items must be fixed before the first training run; any change after that needs a user DEC.

## Dataset
| Item | Value | Evidence |
|---|---|---|
| Dataset | RUOD only, 10 classes (holothurian, echinus, scallop, starfish, fish, corals, diver, cuttlefish, turtle, jellyfish) | [DEC-001](../tracking/decisions.md#dec-001), `configs/splits/split_manifest.json` |
| Official split | train 9,800 / test 4,200 | `instances_{train,test}.json`, [tech_inventory.md](../tracking/tech_inventory.md) |
| AVX split (frozen) | **train 8,330 / val 1,470 / test 4,200**; val = 15% of official train, near-duplicate-aware grouping (dHash 9×8, 64 bit, threshold 5 bits; 8,493 groups), seed 0 | [DEC-003](../tracking/decisions.md#dec-003), [data record](../tracking/experiments.md#data-ruod-split) |
| Boxes | train 43,938 · val 7,996 · test 22,969 | `runs/prepare_ruod_2026-12-17.log` |
| Leakage note | 887 of 4,200 official test images have a near-duplicate in the official train set; reported, split not changed | [RISK-012](../tracking/risks.md#risk-012) |
| Preprocessing | COCO → YOLO labels; EXIF orientation neutralised for raw-frame images (1 image, `008431.jpg`) | [DEC-006](../tracking/decisions.md#dec-006) (implementation pending verification) |
| Test-split use | once per version, at close, by the external trainer; smoke tests use train/val samples only | [CLAUDE.md §6](../../CLAUDE.md), [DEC-004](../tracking/decisions.md#dec-004) |

## Training protocol
| Item | Value | Evidence |
|---|---|---|
| Input size | 640 (L3 smoke: 320, 1 epoch, ≤ 200 images) | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Seeds | 0, 1, 2 (mean ± std) | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Epochs / batch | 300 / 32 — **orchestrator defaults; decision DEFERRED by [DEC-011](../tracking/decisions.md#dec-011)** (not fixed; must be one DEC for all versions before V0 training) | [RISK-009](../tracking/risks.md#risk-009) |
| Optimizer / schedule | repo default (SGD; lr0 0.01; close_mosaic 10; AMP; deterministic) — as registered | [experiment_registry.csv](../tracking/experiment_registry.csv) |
| Checkpoint compared | `last.pt` | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Initialisation | COCO `yolov13n.pt` (SHA256 `66530350…d6b7`); nc = 10 → 847/898 tensors loaded, 51 nc-dependent Detect cv3 tensors at random init | [DEC-005](../tracking/decisions.md#dec-005), [TR-002](../test_reports/TR-002.md) |
| Shared recipe | `configs/train/common.yaml`; version files may set only model, seeds, pretrained layout, CABW | [CLAUDE.md §8](../../CLAUDE.md) |
| flash-attn | disabled in training, evaluation and export | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Augmentation | Ultralytics defaults; albumentations **not installed** — ruling pending | [RISK-011](../tracking/risks.md#risk-011) |
| Targets | frozen before code: TGT-V0…V4, SHA256 `d8cdd563…7a59` | [FRZ-001](../tracking/targets_vs_results.md#freeze-2026-12-16) |

## Hardware
| Use | Hardware | Evidence |
|---|---|---|
| Development, L1–L3 CPU smoke, ONNX export, CPU latency | AMD Ryzen 5 7520U (4C/8T), ~16 GB RAM, no NVIDIA GPU; WSL2 Ubuntu 26.04.1 | [tech_inventory.md](../tracking/tech_inventory.md) |
| Full training, test evaluation | **Deferred** ([DEC-011](../tracking/decisions.md#dec-011), 2026-12-17: all Kaggle work paused; Kaggle accounts and the RUOD Kaggle dataset are deferred decisions). Earlier plan: external GPU trainer on Kaggle T4 (handover package `a8a967e`, untested draft). Actual hardware: not yet known; to be captured in the returned results template | [DEC-004](../tracking/decisions.md#dec-004), [DEC-011](../tracking/decisions.md#dec-011) |

## Software (this PC)
| Item | Version | Evidence |
|---|---|---|
| Python | 3.11.18 (uv 0.13.17), venv `.venv-linux` | [tech_inventory.md](../tracking/tech_inventory.md) |
| PyTorch | torch 2.2.2+cpu, torchvision 0.17.2+cpu | same |
| YOLOv13 | `iMoonLab/yolov13` @ `7328994` (Ultralytics 8.3.63 fork, editable), AGPL-3.0, no upstream edits | same, [DEC-010](../tracking/decisions.md#dec-010) |
| Others | numpy 1.26.4, opencv-python 4.9.0.80, onnx 1.14.0, onnxruntime 1.15.1 (needs `GLIBC_TUNABLES=glibc.rtld.execstack=2`), onnxslim 0.1.31, pycocotools 2.0.7, scipy 1.13.0, pytest 8.2.2, huggingface-hub 0.23.2, protobuf 7.37.0 | same |
| ONNX | opset 17, static 640, parity ≤ 1e-3 | [TR-001](../test_reports/TR-001.md) |

## Links
- Depends on: [DEC-011](../tracking/decisions.md#dec-011), [tech_inventory.md](../tracking/tech_inventory.md), [experiments.md](../tracking/experiments.md), [targets_vs_results.md](../tracking/targets_vs_results.md), [decisions.md](../tracking/decisions.md), [risks.md](../tracking/risks.md), [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md)
- Used by: [paper_ledger.md](paper_ledger.md#experimental-setup), [figures_tables.md](figures_tables.md) (TAB-1, TAB-2), the future `draft.md`
