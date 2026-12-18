# Figures and Tables Register — AquaVision-X

**Maintained by:** Tracking ([DEC-009](../tracking/decisions.md#dec-009)) · **Started:** 2026-12-17

Every figure/table the paper needs, with its source data or run. A figure or table is built only from the listed source; "pending external runs" means no data exists yet.

| ID | Type | Content | Paper section | Source data / run | State |
|---|---|---|---|---|---|
| <a id="fig-1"></a>FIG-1 | Figure | Architecture overview: YOLOv13n + ImageTap → DE → LACFM-DC (P3–P5) and DC-EP before Detect | Method | [architecture.md](../architecture.md), model YAMLs in `configs/`, [REC-003](../research/architecture_research.md#rec-003), [REC-004](../research/architecture_research.md#rec-004) | can be drawn (design only) |
| <a id="fig-2"></a>FIG-2 | Figure | Degradation map examples (5 channels) on RUOD val images | Method | DE forward on val images (not yet run) | pending (needs a run; val only) |
| <a id="tab-1"></a>TAB-1 | Table | Dataset and split: 8,330 / 1,470 / 4,200; boxes per split; 10 classes; leakage 887; dataset cited as `fu2023ruod` (verified 2026-12-18) | Experimental setup | [data record](../tracking/experiments.md#data-ruod-split), `configs/splits/split_manifest.json`, `runs/prepare_ruod_2026-12-17.log`; **boxes per split measured in [TR-009](../test_reports/TR-009.md) Check 2: 43,939 / 7,996 / 22,969 (use these; run 1 log had train 43,938 before the DEC-006 fix)**; per-class detail in [TAB-12](#tab-12) | **data available** (2026-12-18: L0 PASS complete, TR-009; DEC-006 re-run verified in TR-003) |
| <a id="tab-2"></a>TAB-2 | Table | Training protocol (input, epochs, batch, seeds, optimizer, init) | Experimental setup | [frozen protocol](../tracking/targets_vs_results.md#frozen-protocol), [methods_log.md](methods_log.md) | partial (epochs/batch pending [RISK-009](../tracking/risks.md#risk-009)) |
| <a id="tab-3"></a>TAB-3 | Table | Model complexity per version: params, GFLOPs @640 | Results | [TR-001](../test_reports/TR-001.md) (measured, structural) | data available |
| <a id="tab-4"></a>TAB-4 | Table | Main results: P, R, mAP50, mAP50–95 (mean ± std over 3 seeds), V0–V4 on val; test once per version | Results | [EXP-001](../tracking/experiments.md#exp-001)…[EXP-007](../tracking/experiments.md#exp-007) | **pending external runs** |
| <a id="tab-5"></a>TAB-5 | Table | Per-class AP (10 classes), V0 vs final | Results | EXP-001, EXP-007 | **pending external runs** |
| <a id="tab-6"></a>TAB-6 | Table | Claim test: conditioned vs unconditioned (V1 vs V1-u; V2 vs V2-u) | Ablations | [EXP-003](../tracking/experiments.md#exp-003), [EXP-005](../tracking/experiments.md#exp-005) | **pending external runs** |
| <a id="tab-7"></a>TAB-7 | Table | Leave-one-out ablation | Ablations | [EXP-007](../tracking/experiments.md#exp-007) | **pending external runs** |
| <a id="tab-8"></a>TAB-8 | Table | Efficiency: CPU latency (ONNX Runtime, this PC), ONNX size, ops | Results | [EXP-008](../tracking/experiments.md#exp-008); ONNX checks [TR-001](../test_reports/TR-001.md) | latency pending |
| <a id="tab-9"></a>TAB-9 | Table | Targets vs results tally per version | Results | [targets_vs_results.md](../tracking/targets_vs_results.md) | **pending external runs** |
| <a id="tab-10"></a>TAB-10 | Table | Related-work comparison (mechanism-level; paper numbers labelled "reported by <paper>") | Related work | [architecture_comparison.md](../research/architecture_comparison.md) | data available |
| <a id="fig-3"></a>FIG-3 | Figure | Training curves (val mAP vs epoch), 3 seeds | Results | external trainer logs (results template) | **pending external runs** |
| <a id="fig-4"></a>FIG-4 | Figure | Qualitative detections V0 vs final on val images | Results | trained checkpoints | **pending external runs** |
| <a id="tab-11"></a>TAB-11 | Table | RUOD train/val–test leakage audit ([DEC-016](../tracking/decisions.md#dec-016)). **Rows (test images of 4,200; exact / near / exact-only / near-only / both / union):** vs train ∪ val 349 / 887 / 0 / 538 / 349 / **887**; vs train 304 / 776 / 0 / 472 / 304 / 776; vs val 45 / 124 / 0 / 79 / 45 / 124. **Annotation consistency (exact pairs n = 405 / near pairs n = 1,520):** identical 61 / 0; IoU-matched (≥ 0.9) 120 / 171; box count differs 132 / 614; class mismatch 6 / 48; box mismatch 86 / 687. **Clean subset:** 3,313 images, SHA256 `7ad940f5…de87de68`. Caption note: near-pair label differences may be legitimate; exact-pair differences are RUOD annotation inconsistencies | Experimental setup / Limitations | [TR-005](../test_reports/TR-005.md) (Results Q1–Q3); `runs/leakage_audit/audit.json`, `audit.log` (git-ignored); `evaluation/clean_test_subset/ruod_test_clean.txt` | **READY** |
| <a id="tab-12"></a>TAB-12 | Table | **RUOD per-class instance and image counts per split (long-tail table)**, 10 classes × train/val/test/total, share %, and max/min imbalance ratios (instances: 4.95 overall, 4.56 train, 7.14 val, 5.24 test; images: 2.96). Caption draft: "Class distribution of RUOD under the AVX split (train 8,330 / val 1,470 / test 4,200 images; 74,904 boxes). Instances / images containing the class." Full data [below](#tab-12-data) | Experimental setup (dataset) | [TR-009](../test_reports/TR-009.md) Check 3; `runs/l0_checks/class_counts.csv`, `class_counts.md` (git-ignored) | **READY** (added 2026-12-18) |

Out of scope: any Raspberry Pi latency figure and demo screenshots ([DEC-007](../tracking/decisions.md#dec-007)).

<a id="tab-12-data"></a>
### TAB-12 data (copied verbatim from [TR-009](../test_reports/TR-009.md) Check 3; not recomputed by Tracking)

Source: `runs/l0_checks/class_counts.csv` / `class_counts.md` (git-ignored), run at `3af5ac2`, `git.dirty = false`. "img" = number of images containing at least one instance of the class. Sorted by total instances.

| # | id | class | train inst | train img | val inst | val img | test inst | test img | total inst | total img | share % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | fish | 7654 | 1858 | 1436 | 341 | 4001 | 966 | 13091 | 3165 | 17.48 |
| 2 | 1 | echinus | 6551 | 1611 | 1316 | 299 | 3425 | 806 | 11292 | 2716 | 15.08 |
| 3 | 5 | corals | 5187 | 1584 | 945 | 281 | 2751 | 798 | 8883 | 2663 | 11.86 |
| 4 | 3 | starfish | 4834 | 1574 | 911 | 275 | 2373 | 780 | 8118 | 2629 | 10.84 |
| 5 | 0 | holothurian | 4314 | 1491 | 930 | 282 | 2382 | 756 | 7626 | 2529 | 10.18 |
| 6 | 2 | scallop | 4350 | 881 | 688 | 161 | 2373 | 437 | 7411 | 1479 | 9.89 |
| 7 | 6 | diver | 3767 | 1773 | 626 | 312 | 1997 | 932 | 6390 | 3017 | 8.53 |
| 8 | 7 | cuttlefish | 3210 | 1600 | 511 | 262 | 1607 | 810 | 5328 | 2672 | 7.11 |
| 9 | 8 | turtle | 2392 | 1754 | 432 | 313 | 1296 | 915 | 4120 | 2982 | 5.50 |
| 10 | 9 | jellyfish | 1680 | 654 | 201 | 91 | 764 | 325 | 2645 | 1070 | 3.53 |
| | | **total** | **43939** | – | **7996** | – | **22969** | – | **74904** | – | 100 |

Imbalance ratio (max/min):

| total instances | total images | train instances | val instances | test instances |
|---|---|---|---|---|
| 4.95 (fish / jellyfish) | 2.96 | 4.56 | 7.14 | 5.24 |

Caption notes (measured facts only, from TR-009): jellyfish is the tail class in every split; val has 201 jellyfish instances in 91 images; the test-split column is a **data statistic only** (labels counted, no model evaluated on test, as in TR-005). Testing's note that per-class jellyfish AP on val "will have high variance" is an expectation, not a measurement ([L-13](paper_ledger.md#l-13)).

## Links
- Depends on: [TR-009](../test_reports/TR-009.md) (TAB-12, TAB-1 box counts), [TR-005](../test_reports/TR-005.md) (TAB-11), [paper_ledger.md](paper_ledger.md), [experiments.md](../tracking/experiments.md), [TR-001](../test_reports/TR-001.md), [targets_vs_results.md](../tracking/targets_vs_results.md)
- Used by: the future `draft.md`, Testing (figure sources), Research
