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
| I-1 | Task: underwater object detection on RUOD (10 classes) with a lightweight YOLOv13n baseline | [PROJECT_DIRECTION §1](../../PROJECT_DIRECTION.md), [DEC-001](../tracking/decisions.md#dec-001), `references.bib`: `lei2025yolov13`, `fu2023ruod` (RUOD dataset paper; Crossref-verified 2026-12-18, full text not read, so RUOD statistics must not be attributed to it until read; [MSG-052](../comms/inbox/tracking.md#msg-052) item 3) | usable |
| I-2 | Motivation: underwater degradation (colour cast, low contrast, blur) varies spatially; option C conditions context selection and edge gating on an explicit, spatially resolved degradation map | [REC-003](../research/architecture_research.md#rec-003), [REC-004](../research/architecture_research.md#rec-004), [novelty_option_c.md](../research/novelty_option_c.md#verdict) | usable as motivation only; no evidence of benefit yet |
| I-3 | Contribution statement must be incremental: recombination of published elements (UADet, DeCoDet, LSKNet, MIP-YOLO11) with a spatial degradation map | [architecture_comparison.md §5](../research/architecture_comparison.md#option-c); `wang2026uadet`, `li2023lsknet`, `qu2026mipyolo11` | usable; RISK-007 (two unread leads) must be stated |
| I-4 | Contributions about accuracy/efficiency gains | none yet | **pending external runs** (EXP-001…EXP-008) |
| <a id="i-5"></a>I-5 | **Candidate contribution: a leakage audit of RUOD.** Of the 4,200 official test images, 887 (21.1 %) have an exact (SHA256) or near (dHash ≤ 5/64 bits) duplicate in train ∪ val (exact 349 ⊆ near 887; near-only 538; 763 train only / 111 val only / 13 both); 224 of 405 byte-identical pairs (55.3 %) carry different labels in RUOD's own annotations; a frozen clean test subset of 3,313 images (SHA256 `7ad940f5bb4bb37155d5b678acc8eaa830d4064a9da0386a726c7a1dec87de68`) is released for a secondary evaluation. Data-only finding; **no model result** and no effect size on mAP (not measured) | [TR-005](../test_reports/TR-005.md), [DEC-016](../tracking/decisions.md#dec-016), `evaluation/leakage_audit.py`, `evaluation/clean_test_subset/ruod_test_clean.txt` (+ `README.md`), run log `runs/leakage_audit/` (`audit.json`, `audit.log`, `coco_check.log`; git-ignored, not committed) | **CANDIDATE only, pending a prior-work check** (updated 2026-12-18 per Research, [MSG-052](../comms/inbox/tracking.md#msg-052) item 6). A brief search (S25–S31, [literature_review Appendix D](../research/literature_review.md#cycle3-report)) found **no** published RUOD train/test duplicate or leakage analysis; recorded as [GAP-005](../research/research_gap_analysis.md#gap-005), status **UNCERTAIN**. Not yet done: Google Scholar, forward-citation scan of `fu2023ruod` (~349 citing works per Semantic Scholar), RUOD-R full text (`awad2026ruodr`, see [R-6](#r-6)). **Must not be called a contribution in `draft.md` until that search is done.** RUOD label noise is already known (RUOD-R); the specific finding (byte-identical cross-split pairs with different labels, [L-11](#l-11)) may be new but is unverified |

<a id="related-work"></a>
## 2. Related work (with Research)
| # | Note | Evidence | State |
|---|---|---|---|
| R-1 | YOLO-CAB (CALSK, SBAM, MCAWIoU) on YOLOv13n/RUOD; numbers "reported by YOLO-CAB", 7:2:1 split, not comparable | `li2026yolocab`; [RISK-002](../tracking/risks.md#risk-002); [architecture_comparison.md](../research/architecture_comparison.md) | usable |
| R-2 | FEAPN (AFRM, DFAM), TOOD/ResNet-50 in MMDetection; not comparable | `tian2026feapn`; [RISK-002](../tracking/risks.md#risk-002) | usable |
| R-3 | Degradation-aware detection: UADet (global degradation vector, FiLM), DeCoDet, IA-YOLO, HDP, UniDet-D, HazyDet | `wang2026uadet`, `liu2022iayolo`, `fu2023hdp`, `zhang2025unidetd`, `feng2024hazydet` | usable (Research to finalise wording) |
| R-4 | Selective-kernel / large-kernel context: SKNet, LSKNet, DyAqua-YOLO | `li2019sknet`, `li2023lsknet`, `li2025dyaquayolo` | usable |
| R-5 | Unread leads (Springer MMSys degradation-adaptive transformer; TriMARF-Net) | [RISK-007](../tracking/risks.md#risk-007), [novelty_option_c.md §3](../research/novelty_option_c.md#candidates) | must be disclosed as unread |
| <a id="r-6"></a>R-6 | RUOD dataset and its re-annotation: RUOD (Fu et al. 2023); RUOD-R re-annotates RUOD for label quality (missed instances, box alignment). RUOD-R's abstract/landing page do not mention duplicates or leakage; full text not read. Positions [I-5](#i-5)/[L-11](#l-11) | `fu2023ruod`, `awad2026ruodr` (both Crossref-verified, abstract level only); [GAP-005](../research/research_gap_analysis.md#gap-005); [MSG-052](../comms/inbox/tracking.md#msg-052) items 3, 6 | usable with "abstract level" caveat; no claim about RUOD-R's content beyond its abstract |

<a id="method"></a>
## 3. Method
| # | Note | Evidence | State |
|---|---|---|---|
| M-1 | V0: unmodified YOLOv13n (nc = 10), COCO init per DEC-005 | [REC-002](../research/architecture_research.md#rec-002), [DEC-005](../tracking/decisions.md#dec-005), [TR-002](../test_reports/TR-002.md) | implemented; L1–L3 + ONNX pass ([TR-003](../test_reports/TR-003.md)) |
| M-2 | V1: Degradation Estimator (5-ch map, stride 8) + LACFM-DC (per-pixel softmax over DW 3/5/7, conditioned on D); control V1-u | [REC-003](../research/architecture_research.md#rec-003) | implemented; L1–L3 + ONNX pass ([TR-002](../test_reports/TR-002.md), [TR-003](../test_reports/TR-003.md)); not validated |
| M-3 | V2: DC-EP (fixed Sobel edge prior gated by the degradation embedding, λ = 0 residual init); control V2-u; variant V2c | [REC-004](../research/architecture_research.md#rec-004) | implemented; L1–L3 + ONNX pass ([TR-003](../test_reports/TR-003.md)); not validated |
| M-4 | V3: CABW, training-only per-class difficulty reweighting of box/DFL loss — **labelled replication** of MCAWIoU | [REC-005](../research/architecture_research.md#rec-005), `li2026yolocab` | implemented; L1–L3 pass ([TR-003](../test_reports/TR-003.md)) but **the class weights never left 1.0 (3-epoch warm-up; every smoke run is 1 epoch), so a reweighting with w ≠ 1 has not been exercised end to end ( [RISK-013](../tracking/risks.md#risk-013))**; not validated |
| M-5 | V4: consolidation + ONNX package | [REC-006](../research/architecture_research.md#rec-006) | implemented; ONNX export 8/8 YAML graphs PASS ([TR-001](../test_reports/TR-001.md), [TR-003](../test_reports/TR-003.md)) and 11/11 trained smoke checkpoints PASS under the [DEC-018](../tracking/decisions.md#dec-018) rule (user-accepted 2026-12-18; chosen post hoc, disclosed in [N-12](negative_results.md#n-12)) |
| M-6 | Identity at init: every AVX graph equals V0 at init (≤ 1e-5), so gains cannot come from init differences | [TR-002](../test_reports/TR-002.md) (AC-2 at nc = 10) | verified (structural) |
| M-7 | ONNX constraint: no flash-attn / FFT / deformable conv / grid_sample | [DEC-004](../tracking/decisions.md#dec-004), [ONNX policy](../research/architecture_research.md#onnx-policy), [TR-001](../test_reports/TR-001.md), [TR-003](../test_reports/TR-003.md) | verified for 8 graphs and 11 trained smoke checkpoints (no forbidden, custom or review ops) |
| M-8 | Export fidelity check: ORT vs the BN-fused PyTorch model; a 1 % change to one box-head weight or a channel swap is detected under both parity rules (discrimination test) | [TR-003](../test_reports/TR-003.md), [methods_log.md](methods_log.md#discrimination-test), [DEC-018](../tracking/decisions.md#dec-018) | verified on smoke checkpoints; tolerance accepted by the user 2026-12-18 ([DEC-018](../tracking/decisions.md#dec-018-accepted)); chosen post hoc, disclose ([N-12](negative_results.md#n-12)) |

<a id="experimental-setup"></a>
## 4. Experimental setup
See [methods_log.md](methods_log.md) for the exact, current setup. Key notes: RUOD only (DEC-001); frozen split 8,330 / 1,470 / 4,200 ([data record](../tracking/experiments.md#data-ruod-split)); 3 seeds; targets frozen before code ([FRZ-001](../tracking/targets_vs_results.md#freeze-2026-12-16)); test split touched once per version by the external trainer. **Added 2026-12-18:** Δ targets in mAP percentage points ([DEC-015](../tracking/decisions.md#dec-015)); albumentations excluded ([DEC-014](../tracking/decisions.md#dec-014)); training on the campus GPU, details TBD ([DEC-013](../tracking/decisions.md#dec-013)); epochs/batch deferred ([DEC-017](../tracking/decisions.md#dec-017)); secondary clean test subset = test minus union of exact + near duplicates of train/val, 3,313 images, frozen by SHA256 ([DEC-016](../tracking/decisions.md#dec-016), [TR-005](../test_reports/TR-005.md)); ONNX parity rule for trained checkpoints = allclose rtol 1e-3 / atol 1e-5 vs the BN-fused model, post-hoc agent decision needing user review ([DEC-018](../tracking/decisions.md#dec-018), [N-12](negative_results.md)). **Added 2026-12-18 (after TR-003):** the code passed the full software test gate (L1+L2 304/304, L3 11/11 configs, resume, ONNX 8/8 + 11/11; [TR-003](../test_reports/TR-003.md)); this is a software-quality statement, not a result. Test workflow after TR-003 follows [DEC-019](../tracking/decisions.md#dec-019) (quick smoke; no effect on training or evaluation). Details: [methods_log.md testing protocol](methods_log.md#testing-protocol).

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
| L-1 | Train/test leakage in the official RUOD split (**measured**): 887 / 4,200 (21.1 %) official test images have an exact or near duplicate in train ∪ val (exact 349, all also near; near-only 538). Absolute test numbers may be optimistic (ours and published on the same split; effect size not measured). The official split stays primary; the frozen 3,313-image clean subset is reported as a secondary analysis | [RISK-012](../tracking/risks.md#risk-012), [DEC-016](../tracking/decisions.md#dec-016), [TR-005](../test_reports/TR-005.md), [methods_log.md](methods_log.md#clean-test-subset) |
| <a id="l-11"></a>L-11 | **RUOD annotation inconsistency:** 224 of 405 byte-identical test ↔ train/val pairs (55.3 %) have different labels (132 box-count, 6 class, 86 box-position differences at IoU ≥ 0.9; e.g. one image annotated with 2 boxes in test and 23 in train); 184 of the 349 exact-duplicate test images have no label-consistent copy. Verified against the raw COCO JSON, so it is in RUOD itself. This label noise bounds how far small mAP differences, and any gap between the official and clean test sets, can be interpreted. Near-duplicate label differences (1,520 pairs) may be legitimate and are not counted as errors | [TR-005](../test_reports/TR-005.md), [RISK-012](../tracking/risks.md#risk-012) |
| L-2 | RUOD only; no cross-dataset generalisation claim | [DEC-001](../tracking/decisions.md#dec-001), [RISK-005](../tracking/risks.md#risk-005) |
| L-3 | Published RUOD numbers use other splits/frameworks; not directly comparable | [RISK-002](../tracking/risks.md#risk-002) |
| L-4 | At nc = 10 the classification branch except `cv3.*.0.0` starts from random init (51 tensors); effect not measured | [DEC-005](../tracking/decisions.md#dec-005) |
| L-5 | No Raspberry Pi / embedded or real-time claim; no demo | [DEC-007](../tracking/decisions.md#dec-007), [TGT-V4](../research/performance_targets.md#tgt-v4) |
| L-6 | Contribution is incremental; two novelty leads unread | [RISK-001](../tracking/risks.md#risk-001), [RISK-007](../tracking/risks.md#risk-007) |
| L-7 | Training on an external (campus) GPU; environment may differ from the smoke-tested CPU one (albumentations now excluded by DEC-014) | [DEC-013](../tracking/decisions.md#dec-013), [DEC-014](../tracking/decisions.md#dec-014), [DEC-004](../tracking/decisions.md#dec-004) |
| L-8 | One training image (`008431.jpg`) had EXIF-rotated metadata vs raw-frame boxes; corrected in preprocessing | [DEC-006](../tracking/decisions.md#dec-006) (regression tests pass, [MSG-032](../comms/inbox/tracking.md#msg-032), and are part of the 304 in [TR-003](../test_reports/TR-003.md)) |
| L-9 | Trained-checkpoint ONNX parity uses a relative tolerance chosen after an absolute 1e-3 check failed (float32 rounding at pixel scale); accepted by the user on 2026-12-18 (DEC-018), but still a post-hoc choice to disclose. Under it, 11/11 smoke checkpoints pass and deliberate corruptions still fail ([TR-003](../test_reports/TR-003.md)) | [DEC-018](../tracking/decisions.md#dec-018), [N-12](negative_results.md) |
| <a id="l-10"></a>L-10 | CABW (V3) was never exercised with class weights ≠ 1 before full training: its 3-epoch warm-up exceeds every smoke run, so V2/V3/V4 smoke checkpoints are identical. Any CABW defect that needs w ≠ 1 would first appear on the campus GPU. Post-warm-up logic is unit-tested (`tests/test_cabw.py`, `warmup_epochs=0`); accepted as a documented limitation with an epoch-3 check in the first V3 run ([DEC-020](../tracking/decisions.md#dec-020), agent decision, needs user review) | [RISK-013](../tracking/risks.md#risk-013), [TR-003](../test_reports/TR-003.md), [MSG-047](../comms/inbox/tracking.md#msg-047-copy), [DEC-020](../tracking/decisions.md#dec-020) |

## Links
- Depends on (I-5, L-1, L-11): [TR-005](../test_reports/TR-005.md), [MSG-051](../comms/inbox/tracking.md#msg-051), [DEC-016](../tracking/decisions.md#dec-016), [DEC-020](../tracking/decisions.md#dec-020)
- Depends on (I-1, I-5, R-6; 2026-12-18): [MSG-052](../comms/inbox/tracking.md#msg-052), [GAP-005](../research/research_gap_analysis.md#gap-005), [literature_review.md Appendix D](../research/literature_review.md#cycle3-report), [references.bib](../research/references.bib) (`fu2023ruod`, `awad2026ruodr`)
- Depends on: [decisions.md](../tracking/decisions.md), [experiments.md](../tracking/experiments.md), [risks.md](../tracking/risks.md), [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md), [TR-003](../test_reports/TR-003.md), [DEC-019](../tracking/decisions.md#dec-019), [architecture_research.md](../research/architecture_research.md), [architecture_comparison.md](../research/architecture_comparison.md), [novelty_option_c.md](../research/novelty_option_c.md), [performance_targets.md](../research/performance_targets.md), [references.bib](../research/references.bib)
- Used by: [figures_tables.md](figures_tables.md), [methods_log.md](methods_log.md), [negative_results.md](negative_results.md), the future `draft.md`
