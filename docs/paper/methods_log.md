# Methods Log — AquaVision-X

**Maintained by:** Tracking ([DEC-009](../tracking/decisions.md#dec-009)) · **State as of:** 2026-12-18, after [TR-003](../test_reports/TR-003.md) and [DEC-019](../tracking/decisions.md#dec-019)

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
| <a id="onnx-parity"></a>ONNX parity rule | Reference = the **BN-fused** PyTorch model (what the exporter exports). **Untrained YAML graphs** (V0-AC4, AC-8): max abs diff ≤ 1e-3 (8/8 met, 3.05e-5 – 4.58e-5, gate run `56b5952`). **Trained checkpoints and REC-006 V4-AC2:** element-wise `allclose(rtol=1e-3, atol=1e-5)` on the raw Detect output (PyTorch ONNX-tutorial convention) — **agent decision, needs user review; chosen after the 1e-3 absolute check failed on trained checkpoints** ([N-12](negative_results.md)). V4-AC3 (ORT val mAP within 0.1 pp of PyTorch) unchanged as backstop. Result under the new rule: not measured yet. **Measured 2026-12-18 ([TR-003](../test_reports/TR-003.md), gate `95fdb01`):** YAML 8/8 PASS (ORT vs fused ≤ 6.1e-5); trained smoke checkpoints 11/11 PASS, 0 violating elements (box max_abs 2.99e-3 – 4.70e-3 px, max_rel ≤ 8.2e-5; cls ≤ 1.35e-7). See [testing protocol](#testing-protocol) for the discrimination test | [DEC-018](../tracking/decisions.md#dec-018), [MSG-043](../comms/inbox/tracking.md#msg-043-copy), [BUG-008](../comms/inbox/development.md#bug-008) |
| Protocol deviations | DEC-006 (EXIF), DEC-014 (albumentations excluded), DEC-015 (unit wording), DEC-016 (secondary clean subset), DEC-018 (parity rule, agent decision), DEC-019 (L3 quick-smoke policy; test workflow only, no effect on training or evaluation) | [decisions.md](../tracking/decisions.md) |
| Run tooling (this PC) | All Linux commands via `scripts/wsl.sh` (real exit codes; BUG-006/FIX-006); `git.dirty` in run manifests reliable on Windows/WSL after BUG-007/FIX-007 (`scripts/setup_repo.sh`) | [tech_inventory.md](../tracking/tech_inventory.md) |

<a id="testing-protocol"></a>
## Software testing protocol (this PC; no training results)
These are engineering checks of the code, not experiments. Smoke metrics are never reported as results.

| Item | Value | Evidence |
|---|---|---|
| Levels | L1 unit and L2 graph tests (pytest, CPU, synthetic data and the COCO `yolov13n.pt`); L3 CPU smoke training on ≤ 200 RUOD **train/val** images (never test); resume smoke; ONNX export check per version | [CLAUDE.md §2, §8](../../CLAUDE.md), [DEC-004](../tracking/decisions.md#dec-004) |
| Full gate result | At gate commit `95fdb01` (clean tree): L1 128 + L2 176 = 304/304; L3 11/11 training configs, 1 epoch at imgsz 320, batch 4, seed 0, 160/40 train/val sample, every manifest `git.dirty=false`; resume 26/26; ONNX YAML 8/8, trained checkpoints 11/11 | [TR-003](../test_reports/TR-003.md) |
| ONNX parity reference | BN-fused PyTorch model (`deepcopy → eval → float → fuse`, as the exporter exports), seed-0 uniform input, raw Detect output 1×14×8400 at opset 17, static 640; box (4 px channels) and class channels reported separately | [TR-003 §ONNX](../test_reports/TR-003.md), [DEC-018](../tracking/decisions.md#dec-018) |
| ONNX parity rules | Untrained YAML graphs: \|Δ\| ≤ 1e-3 absolute (REC-002 V0-AC4 / REC-003 AC-8). Trained checkpoints and REC-006 V4-AC2: element-wise \|Δ\| ≤ 1e-5 + 1e-3·\|ref\| (**[DEC-018](../tracking/decisions.md#dec-018), agent decision chosen after the absolute check failed; user review pending**, [N-12](negative_results.md#n-12)). No CLI flag can loosen either rule | `scripts/export_onnx.py` (`YAML_PARITY_RULE`, `PT_PARITY_RULE`) |
| <a id="discrimination-test"></a>Discrimination test (does the parity rule still catch real export errors?) | Corrupt one Detect box-branch Conv initializer (`model.<D>.cv2.0.2.weight`, stride-8 DFL logits) in the exported ONNX: (a) **scale ×1.01**, (b) **swap output channels 0↔16** (weight and bias). Pass condition: the unmodified ONNX passes and each corrupted ONNX **fails both rules**. Result on all 11 checkpoints: controls pass (0 violating under DEC-018); ×1.01 → 25,017–25,130 (abs) / 10,439–10,882 (DEC-018) violating box elements of 33,600, box shift 0.61–0.71 px (≥ 148× the largest rounding difference, 4.7e-3 px); swap → up to ≈ 91 px. Also an L2 test on a COCO-remapped V0 export at imgsz 320 | [TR-003](../test_reports/TR-003.md), `tests/test_onnx_discrimination.py`, `runs/onnx_tr003/discrimination_ckpt_*.json` |
| <a id="l3-policy"></a>L3 policy after TR-003 | **User decision [DEC-019](../tracking/decisions.md#dec-019) (2026-12-18):** future L3 runs use **quick smoke** (32 images, imgsz 320, a few iterations); Loop A bug-fix reruns run quick smoke on the affected configs only (plus full L1 + L2); the full 11-config L3 runs once as the final gate (step 6) **unless** no file under `models/`, `training/` or `configs/` changed after TR-003 (Case A: TR-003's full L3 counts as final). The final report states which case applied. Quick-smoke sample: 32 train/val images from `scripts/make_sample.py`, run via `train.py --smoke --data` (orchestrator's implementation choice) | [DEC-019](../tracking/decisions.md#dec-019), [RISK-014](../tracking/risks.md#risk-014) |
| Known coverage gap | CABW's class reweighting has a 3-epoch warm-up (w = 1.0 before), so no smoke run exercised w ≠ 1: v2_dcep, v3_cabw and v4_final smoke checkpoints are identical. Not tested: CABW after warm-up, GPU/AMP, multi-seed, full resolution | [RISK-013](../tracking/risks.md#risk-013), [TR-003 verdict](../test_reports/TR-003.md) |
| Run tooling | All Linux commands via `scripts/wsl.sh` (real exit codes); git provenance via `training/env_info.py` (`dirty_method`) | [tech_inventory.md](../tracking/tech_inventory.md) |

## Links
- Depends on (testing protocol): [TR-003](../test_reports/TR-003.md), [DEC-018](../tracking/decisions.md#dec-018), [DEC-019](../tracking/decisions.md#dec-019), [RISK-013](../tracking/risks.md#risk-013), [RISK-014](../tracking/risks.md#risk-014), [MSG-047](../comms/inbox/tracking.md#msg-047-copy)
- Depends on: [DEC-011](../tracking/decisions.md#dec-011), [DEC-012](../tracking/decisions.md#dec-012)…[DEC-018](../tracking/decisions.md#dec-018), [MSG-032](../comms/inbox/tracking.md#msg-032), [MSG-041](../comms/inbox/tracking.md#msg-041-copy), [MSG-043](../comms/inbox/tracking.md#msg-043-copy), [tech_inventory.md](../tracking/tech_inventory.md), [experiments.md](../tracking/experiments.md), [targets_vs_results.md](../tracking/targets_vs_results.md), [decisions.md](../tracking/decisions.md), [risks.md](../tracking/risks.md), [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md)
- Used by: [paper_ledger.md](paper_ledger.md#experimental-setup), [figures_tables.md](figures_tables.md) (TAB-1, TAB-2), the future `draft.md`
