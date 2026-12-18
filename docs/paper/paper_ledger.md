# Paper Ledger — AquaVision-X

**Maintained by:** Tracking ([DEC-009](../tracking/decisions.md#dec-009)) · **Started:** 2026-12-17 · **Status:** running notes, not a draft.

Rules:
- Every claim links to its evidence: REC / DEC / EXP / TR / `references.bib` key. A claim without a link is not used.
- **No AquaVision-X accuracy result exists yet.** Results sections stay "pending external runs" until the external trainer returns results and Testing files a TR ([DEC-004](../tracking/decisions.md#dec-004)).
- Paper numbers are labelled "reported by <paper>". Proposed modules are never described as validated. Framing is **incremental**, never "novel" ([APR-007](../tracking/approvals.md#apr-007), [RISK-001](../tracking/risks.md#risk-001)).

<a id="introduction"></a>
## 1. Introduction
| # | Note / claim | Evidence | State |
|---|---|---|---|
| I-1 | Task: underwater object detection on RUOD (10 classes) with a lightweight YOLOv13n baseline | [PROJECT_DIRECTION §1](../../PROJECT_DIRECTION.md), [DEC-001](../tracking/decisions.md#dec-001), `references.bib`: `lei2025yolov13` | usable |
| I-2 | Motivation: underwater degradation (colour cast, low contrast, blur) varies spatially; option C conditions context selection and edge gating on an explicit, spatially resolved degradation map | [REC-003](../research/architecture_research.md#rec-003), [REC-004](../research/architecture_research.md#rec-004), [novelty_option_c.md](../research/novelty_option_c.md#verdict) | usable as motivation only; no evidence of benefit yet |
| I-3 | Contribution statement must be incremental: recombination of published elements (UADet, DeCoDet, LSKNet, MIP-YOLO11) with a spatial degradation map | [architecture_comparison.md §5](../research/architecture_comparison.md#option-c); `wang2026uadet`, `li2023lsknet`, `qu2026mipyolo11` | usable; RISK-007 (two unread leads) must be stated |
| I-4 | Contributions about accuracy/efficiency gains | none yet | **pending external runs** (EXP-001…EXP-008) |

<a id="related-work"></a>
## 2. Related work (with Research)
| # | Note | Evidence | State |
|---|---|---|---|
| R-1 | YOLO-CAB (CALSK, SBAM, MCAWIoU) on YOLOv13n/RUOD; numbers "reported by YOLO-CAB", 7:2:1 split, not comparable | `li2026yolocab`; [RISK-002](../tracking/risks.md#risk-002); [architecture_comparison.md](../research/architecture_comparison.md) | usable |
| R-2 | FEAPN (AFRM, DFAM), TOOD/ResNet-50 in MMDetection; not comparable | `tian2026feapn`; [RISK-002](../tracking/risks.md#risk-002) | usable |
| R-3 | Degradation-aware detection: UADet (global degradation vector, FiLM), DeCoDet, IA-YOLO, HDP, UniDet-D, HazyDet | `wang2026uadet`, `liu2022iayolo`, `fu2023hdp`, `zhang2025unidetd`, `feng2024hazydet` | usable (Research to finalise wording) |
| R-4 | Selective-kernel / large-kernel context: SKNet, LSKNet, DyAqua-YOLO | `li2019sknet`, `li2023lsknet`, `li2025dyaquayolo` | usable |
| R-5 | Unread leads (Springer MMSys degradation-adaptive transformer; TriMARF-Net) | [RISK-007](../tracking/risks.md#risk-007), [novelty_option_c.md §3](../research/novelty_option_c.md#candidates) | must be disclosed as unread |

<a id="method"></a>
## 3. Method
| # | Note | Evidence | State |
|---|---|---|---|
| M-1 | V0: unmodified YOLOv13n (nc = 10), COCO init per DEC-005 | [REC-002](../research/architecture_research.md#rec-002), [DEC-005](../tracking/decisions.md#dec-005), [TR-002](../test_reports/TR-002.md) | implemented; L1–L3 + ONNX pass ([TR-003](../test_reports/TR-003.md)) |
| M-2 | V1: Degradation Estimator (5-ch map, stride 8) + LACFM-DC (per-pixel softmax over DW 3/5/7, conditioned on D); control V1-u | [REC-003](../research/architecture_research.md#rec-003) | implemented; L1–L3 + ONNX pass ([TR-002](../test_reports/TR-002.md), [TR-003](../test_reports/TR-003.md)); not validated |
| M-3 | V2: DC-EP (fixed Sobel edge prior gated by the degradation embedding, λ = 0 residual init); control V2-u; variant V2c | [REC-004](../research/architecture_research.md#rec-004) | implemented; L1–L3 + ONNX pass ([TR-003](../test_reports/TR-003.md)); not validated |
| M-4 | V3: CABW, training-only per-class difficulty reweighting of box/DFL loss — **labelled replication** of MCAWIoU | [REC-005](../research/architecture_research.md#rec-005), `li2026yolocab` | implemented; L1–L3 pass ([TR-003](../test_reports/TR-003.md)) but **the class weights never left 1.0 (3-epoch warm-up; every smoke run is 1 epoch), so a reweighting with w ≠ 1 has not been exercised end to end ( [RISK-013](../tracking/risks.md#risk-013))**; not validated |
| M-5 | V4: consolidation + ONNX package | [REC-006](../research/architecture_research.md#rec-006) | implemented; ONNX export 8/8 YAML graphs PASS ([TR-001](../test_reports/TR-001.md), [TR-003](../test_reports/TR-003.md)) and 11/11 trained smoke checkpoints PASS under the [DEC-018](../tracking/decisions.md#dec-018) rule (agent decision, user review pending) |
| M-6 | Identity at init: every AVX graph equals V0 at init (≤ 1e-5), so gains cannot come from init differences | [TR-002](../test_reports/TR-002.md) (AC-2 at nc = 10) | verified (structural) |
| M-7 | ONNX constraint: no flash-attn / FFT / deformable conv / grid_sample | [DEC-004](../tracking/decisions.md#dec-004), [ONNX policy](../research/architecture_research.md#onnx-policy), [TR-001](../test_reports/TR-001.md), [TR-003](../test_reports/TR-003.md) | verified for 8 graphs and 11 trained smoke checkpoints (no forbidden, custom or review ops) |
| M-8 | Export fidelity check: ORT vs the BN-fused PyTorch model; a 1 % change to one box-head weight or a channel swap is detected under both parity rules (discrimination test) | [TR-003](../test_reports/TR-003.md), [methods_log.md](methods_log.md#discrimination-test), [DEC-018](../tracking/decisions.md#dec-018) | verified on smoke checkpoints; tolerance is an agent decision pending user review (disclose, [N-12](negative_results.md#n-12)) |

<a id="experimental-setup"></a>
## 4. Experimental setup
See [methods_log.md](methods_log.md) for the exact, current setup. Key notes: RUOD only (DEC-001); frozen split 8,330 / 1,470 / 4,200 ([data record](../tracking/experiments.md#data-ruod-split)); 3 seeds; targets frozen before code ([FRZ-001](../tracking/targets_vs_results.md#freeze-2026-12-16)); test split touched once per version by the external trainer. **Added 2026-12-18:** Δ targets in mAP percentage points ([DEC-015](../tracking/decisions.md#dec-015)); albumentations excluded ([DEC-014](../tracking/decisions.md#dec-014)); training on the campus GPU, details TBD ([DEC-013](../tracking/decisions.md#dec-013)); epochs/batch deferred ([DEC-017](../tracking/decisions.md#dec-017)); secondary clean test subset = test minus union of exact + near duplicates of train/val, counts pending ([DEC-016](../tracking/decisions.md#dec-016)); ONNX parity rule for trained checkpoints = allclose rtol 1e-3 / atol 1e-5 vs the BN-fused model, post-hoc agent decision needing user review ([DEC-018](../tracking/decisions.md#dec-018), [N-12](negative_results.md)). **Added 2026-12-18 (after TR-003):** the code passed the full software test gate (L1+L2 304/304, L3 11/11 configs, resume, ONNX 8/8 + 11/11; [TR-003](../test_reports/TR-003.md)); this is a software-quality statement, not a result. Test workflow after TR-003 follows [DEC-019](../tracking/decisions.md#dec-019) (quick smoke; no effect on training or evaluation). Details: [methods_log.md testing protocol](methods_log.md#testing-protocol).

<a id="results"></a>
## 5. Results
| # | Claim | Evidence | State |
|---|---|---|---|
| RS-1 | V0 baseline accuracy on RUOD val/test | [EXP-001](../tracking/experiments.md#exp-001) | **pending external runs** |
| RS-2 | V1 vs V0, V1 vs V1-u (option-C claim test) | [EXP-002](../tracking/experiments.md#exp-002), [EXP-003](../tracking/experiments.md#exp-003), [TGT-V1](../research/performance_targets.md#tgt-v1) | **pending external runs** |
| RS-3 | V2, V3, V4 | [EXP-004](../tracking/experiments.md#exp-004)…[EXP-007](../tracking/experiments.md#exp-007) | **pending external runs** |
| RS-4 | Params and GFLOPs @640 per version (structural, measured at random init, nc = 10): V0 2,461,861 / 6.3824; V1 2,607,747 / 6.9257; V2 and V4 2,628,907 / 7.0381; V2c 2,483,021 / 6.4948 (thop; excludes avg-pool and elementwise ops) | [TR-001](../test_reports/TR-001.md) | measured (complexity only, not accuracy) |
| RS-5 | CPU latency, ONNX size | [EXP-008](../tracking/experiments.md#exp-008) (ONNX sizes in [TR-001](../test_reports/TR-001.md) are random-init exports) | latency pending |

<a id="ablations"></a>
## 6. Ablations
| # | Planned ablation | Evidence | State |
|---|---|---|---|
| A-1 | Conditioned vs unconditioned controls (V1 vs V1-u; V2 vs V2-u) | [EXP-003](../tracking/experiments.md#exp-003), [EXP-005](../tracking/experiments.md#exp-005) | pending external runs |
| A-2 | Leave-one-out on the final configuration | [EXP-007](../tracking/experiments.md#exp-007) | pending external runs |
| A-3 | CABW β = 0 vs β = 0.5 | [EXP-006](../tracking/experiments.md#exp-006) | pending external runs |

<a id="limitations"></a>
## 7. Limitations
| # | Note | Evidence |
|---|---|---|
| L-1 | Train/test leakage in the official RUOD split: 887 / 4,200 test images have a train near-duplicate (dHash) and 349 / 4,200 are byte-identical to a train/val image; union not measured yet. Absolute test numbers may be optimistic (ours and published); a clean test subset is reported as a secondary analysis | [RISK-012](../tracking/risks.md#risk-012), [DEC-016](../tracking/decisions.md#dec-016), `runs/prepare_ruod_2026-12-17.log`, [MSG-032](../comms/inbox/tracking.md#msg-032) |
| L-2 | RUOD only; no cross-dataset generalisation claim | [DEC-001](../tracking/decisions.md#dec-001), [RISK-005](../tracking/risks.md#risk-005) |
| L-3 | Published RUOD numbers use other splits/frameworks; not directly comparable | [RISK-002](../tracking/risks.md#risk-002) |
| L-4 | At nc = 10 the classification branch except `cv3.*.0.0` starts from random init (51 tensors); effect not measured | [DEC-005](../tracking/decisions.md#dec-005) |
| L-5 | No Raspberry Pi / embedded or real-time claim; no demo | [DEC-007](../tracking/decisions.md#dec-007), [TGT-V4](../research/performance_targets.md#tgt-v4) |
| L-6 | Contribution is incremental; two novelty leads unread | [RISK-001](../tracking/risks.md#risk-001), [RISK-007](../tracking/risks.md#risk-007) |
| L-7 | Training on an external (campus) GPU; environment may differ from the smoke-tested CPU one (albumentations now excluded by DEC-014) | [DEC-013](../tracking/decisions.md#dec-013), [DEC-014](../tracking/decisions.md#dec-014), [DEC-004](../tracking/decisions.md#dec-004) |
| L-8 | One training image (`008431.jpg`) had EXIF-rotated metadata vs raw-frame boxes; corrected in preprocessing | [DEC-006](../tracking/decisions.md#dec-006) (regression tests pass, [MSG-032](../comms/inbox/tracking.md#msg-032), and are part of the 304 in [TR-003](../test_reports/TR-003.md)) |
| L-9 | Trained-checkpoint ONNX parity uses a relative tolerance chosen after an absolute 1e-3 check failed (float32 rounding at pixel scale); user review pending. Under it, 11/11 smoke checkpoints pass and deliberate corruptions still fail ([TR-003](../test_reports/TR-003.md)) | [DEC-018](../tracking/decisions.md#dec-018), [N-12](negative_results.md) |
| <a id="l-10"></a>L-10 | CABW (V3) was never exercised with class weights ≠ 1 before full training: its 3-epoch warm-up exceeds every smoke run, so V2/V3/V4 smoke checkpoints are identical. Any CABW defect that needs w ≠ 1 would first appear on the campus GPU | [RISK-013](../tracking/risks.md#risk-013), [TR-003](../test_reports/TR-003.md), [MSG-047](../comms/inbox/tracking.md#msg-047-copy) |

## Links
- Depends on: [decisions.md](../tracking/decisions.md), [experiments.md](../tracking/experiments.md), [risks.md](../tracking/risks.md), [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md), [TR-003](../test_reports/TR-003.md), [DEC-019](../tracking/decisions.md#dec-019), [architecture_research.md](../research/architecture_research.md), [architecture_comparison.md](../research/architecture_comparison.md), [novelty_option_c.md](../research/novelty_option_c.md), [performance_targets.md](../research/performance_targets.md), [references.bib](../research/references.bib)
- Used by: [figures_tables.md](figures_tables.md), [methods_log.md](methods_log.md), [negative_results.md](negative_results.md), the future `draft.md`
