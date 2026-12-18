# Methods Log — AquaVision-X

**Maintained by:** Tracking ([DEC-009](../tracking/decisions.md#dec-009)) · **State as of:** 2026-12-18 07:10 IST

The exact experimental setup as known now. "Pending" items must be fixed before the first training run; any change after that needs a user DEC.

## Dataset
| Item | Value | Evidence |
|---|---|---|
| Dataset | RUOD only, 10 classes (holothurian, echinus, scallop, starfish, fish, corals, diver, cuttlefish, turtle, jellyfish) | [DEC-001](../tracking/decisions.md#dec-001), `configs/splits/split_manifest.json` |
| Official split | train 9,800 / test 4,200 | `instances_{train,test}.json`, [tech_inventory.md](../tracking/tech_inventory.md) |
| AVX split (frozen) | **train 8,330 / val 1,470 / test 4,200**; val = 15% of official train, near-duplicate-aware grouping (dHash 9×8, 64 bit, threshold 5 bits; 8,493 groups), seed 0 | [DEC-003](../tracking/decisions.md#dec-003), [data record](../tracking/experiments.md#data-ruod-split) |
| Boxes | train 43,938 · val 7,996 · test 22,969 | `runs/prepare_ruod_2026-12-17.log` |
| Leakage note | Near-duplicates: 887 of 4,200 official test images have a near-duplicate (dHash ≤ 5 bits) in the official train set (`prepare_ruod.py` run 1). Exact duplicates: 349 of 4,200 test images are byte-identical (SHA256) to a train/val image (327 train and 49 val files match; 94 hashes repeat within test; 0 exact train–val duplicates) ([MSG-032](../comms/inbox/tracking.md#msg-032) item 6, Testing). Overlap of the two sets and annotation mismatches: **not measured yet** (step-4 audit). Reported; official split not changed | [RISK-012](../tracking/risks.md#risk-012) |
| <a id="clean-test-subset"></a>Clean test subset (secondary analysis) | **Definition (fixed 2026-12-18, before any test evaluation):** official test set minus the **union** of exact (SHA256) and near (dHash, frozen audit setting) duplicates of any AVX train or val image. Primary test set stays the official 4,200. **Counts (exact / near / both / union / remaining), image list file and SHA256: pending the step-4 audit.** The figure 3,313 (= 4,200 − 887) is superseded | [DEC-016](../tracking/decisions.md#dec-016) |
| Preprocessing | COCO → YOLO labels; EXIF orientation neutralised for raw-frame images (1 image, `008431.jpg`) | [DEC-006](../tracking/decisions.md#dec-006); 39 L1 regression tests pass ([MSG-032](../comms/inbox/tracking.md#msg-032)); formal in TR-003 |
| Test-split use | once per version, at close, by the external trainer; smoke tests use train/val samples only | [CLAUDE.md §6](../../CLAUDE.md), [DEC-004](../tracking/decisions.md#dec-004) |

## Training protocol
| Item | Value | Evidence |
|---|---|---|
| Input size | 640 (L3 smoke: 320, 1 epoch, ≤ 200 images) | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Seeds | 0, 1, 2 (mean ± std) | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Epochs / batch | 300 / 32 are **placeholders only; DEFERRED until the campus GPU is known** ([DEC-017](../tracking/decisions.md#dec-017), 2026-12-18; earlier [DEC-011](../tracking/decisions.md#dec-011)). Must be one DEC for all versions before V0 training | [RISK-009](../tracking/risks.md#risk-009) |
| Optimizer / schedule | repo default (SGD; lr0 0.01; close_mosaic 10; AMP; deterministic) — as registered | [experiment_registry.csv](../tracking/experiment_registry.csv) |
| Checkpoint compared | `last.pt` | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Initialisation | COCO `yolov13n.pt` (SHA256 `66530350…d6b7`); nc = 10 → 847/898 tensors loaded, 51 nc-dependent Detect cv3 tensors at random init | [DEC-005](../tracking/decisions.md#dec-005), [TR-002](../test_reports/TR-002.md) |
| Shared recipe | `configs/train/common.yaml`; version files may set only model, seeds, pretrained layout, CABW | [CLAUDE.md §8](../../CLAUDE.md) |
| flash-attn | disabled in training, evaluation and export | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol) |
| Augmentation | Ultralytics defaults; **albumentations EXCLUDED** from every environment (user decision 2026-12-18; every L3 smoke run already ran without it) | [DEC-014](../tracking/decisions.md#dec-014) |
| Δ unit | All accuracy Δ targets and margins are in **mAP percentage points (pp)** (+0.5 pp = +0.005 on the 0–1 scale); cost limits in % are relative; wording-only clarification, values unchanged | [DEC-015](../tracking/decisions.md#dec-015), [unit note](../research/performance_targets.md#unit-clarification-2026-12-18), [FRZ-001-A1](../tracking/targets_vs_results.md#frz-001-a1) |
| Targets | frozen before code: TGT-V0…V4, SHA256 `d8cdd563…7a59`; wording-only unit edit 2026-12-18 → SHA256 `c1552efc…eb6f6` (values unchanged) | [FRZ-001](../tracking/targets_vs_results.md#freeze-2026-12-16), [FRZ-001-A1](../tracking/targets_vs_results.md#frz-001-a1) |
| Architecture status | Option C approved by the guide "for now"; keep/drop per module decided by Loop B against the frozen targets | [DEC-012](../tracking/decisions.md#dec-012) |

## Hardware
| Use | Hardware | Evidence |
|---|---|---|
| Development, L1–L3 CPU smoke, ONNX export, CPU latency | AMD Ryzen 5 7520U (4C/8T), ~16 GB RAM, no NVIDIA GPU; WSL2 Ubuntu 26.04.1 | [tech_inventory.md](../tracking/tech_inventory.md) |
| Full training, test evaluation | **Campus GPU** ([DEC-013](../tracking/decisions.md#dec-013), 2026-12-18). **Model, VRAM, driver/CUDA, PyTorch build: TBD** (to be recorded per run from `scripts/check_gpu_env.py` and the results template). Kaggle T4 package = fallback draft, untested; Kaggle paused ([DEC-011](../tracking/decisions.md#dec-011)) | [DEC-004](../tracking/decisions.md#dec-004), [DEC-013](../tracking/decisions.md#dec-013) |

## Software (this PC)
| Item | Version | Evidence |
|---|---|---|
| Python | 3.11.18 (uv 0.13.17), venv `.venv-linux` | [tech_inventory.md](../tracking/tech_inventory.md) |
| PyTorch | torch 2.2.2+cpu, torchvision 0.17.2+cpu | same |
| YOLOv13 | `iMoonLab/yolov13` @ `7328994` (Ultralytics 8.3.63 fork, editable), AGPL-3.0, no upstream edits | same, [DEC-010](../tracking/decisions.md#dec-010) |
| Others | numpy 1.26.4, opencv-python 4.9.0.80, onnx 1.14.0, onnxruntime 1.15.1 (needs `GLIBC_TUNABLES=glibc.rtld.execstack=2`), onnxslim 0.1.31, pycocotools 2.0.7, scipy 1.13.0, pytest 8.2.2, huggingface-hub 0.23.2, protobuf 7.37.0 | same |
| ONNX | opset 17, static 640 | [TR-001](../test_reports/TR-001.md) |
| <a id="onnx-parity"></a>ONNX parity rule | Reference = the **BN-fused** PyTorch model (what the exporter exports). **Untrained YAML graphs** (V0-AC4, AC-8): max abs diff ≤ 1e-3 (8/8 met, 3.05e-5 – 4.58e-5, gate run `56b5952`). **Trained checkpoints and REC-006 V4-AC2:** element-wise `allclose(rtol=1e-3, atol=1e-5)` on the raw Detect output (PyTorch ONNX-tutorial convention) — **agent decision, needs user review; chosen after the 1e-3 absolute check failed on trained checkpoints** ([N-12](negative_results.md)). V4-AC3 (ORT val mAP within 0.1 pp of PyTorch) unchanged as backstop. Result under the new rule: not measured yet | [DEC-018](../tracking/decisions.md#dec-018), [MSG-043](../comms/inbox/tracking.md#msg-043-copy), [BUG-008](../comms/inbox/development.md#bug-008) |
| Protocol deviations | DEC-006 (EXIF), DEC-014 (albumentations excluded), DEC-015 (unit wording), DEC-016 (secondary clean subset), DEC-018 (parity rule, agent decision) | [decisions.md](../tracking/decisions.md) |
| Run tooling (this PC) | All Linux commands via `scripts/wsl.sh` (real exit codes; BUG-006/FIX-006); `git.dirty` in run manifests reliable on Windows/WSL after BUG-007/FIX-007 (`scripts/setup_repo.sh`) | [tech_inventory.md](../tracking/tech_inventory.md) |

## Links
- Depends on: [DEC-011](../tracking/decisions.md#dec-011), [DEC-012](../tracking/decisions.md#dec-012)…[DEC-018](../tracking/decisions.md#dec-018), [MSG-032](../comms/inbox/tracking.md#msg-032), [MSG-041](../comms/inbox/tracking.md#msg-041-copy), [MSG-043](../comms/inbox/tracking.md#msg-043-copy), [tech_inventory.md](../tracking/tech_inventory.md), [experiments.md](../tracking/experiments.md), [targets_vs_results.md](../tracking/targets_vs_results.md), [decisions.md](../tracking/decisions.md), [risks.md](../tracking/risks.md), [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md)
- Used by: [paper_ledger.md](paper_ledger.md#experimental-setup), [figures_tables.md](figures_tables.md) (TAB-1, TAB-2), the future `draft.md`
