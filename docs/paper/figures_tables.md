# Figures and Tables Register — AquaVision-X

**Maintained by:** Tracking ([DEC-009](../tracking/decisions.md#dec-009)) · **Started:** 2026-12-17

Every figure/table the paper needs, with its source data or run. A figure or table is built only from the listed source; "pending external runs" means no data exists yet.

| ID | Type | Content | Paper section | Source data / run | State |
|---|---|---|---|---|---|
| <a id="fig-1"></a>FIG-1 | Figure | Architecture overview: YOLOv13n + ImageTap → DE → LACFM-DC (P3–P5) and DC-EP before Detect | Method | [architecture.md](../architecture.md), model YAMLs in `configs/`, [REC-003](../research/architecture_research.md#rec-003), [REC-004](../research/architecture_research.md#rec-004) | can be drawn (design only) |
| <a id="fig-2"></a>FIG-2 | Figure | Degradation map examples (5 channels) on RUOD val images | Method | DE forward on val images (not yet run) | pending (needs a run; val only) |
| <a id="tab-1"></a>TAB-1 | Table | Dataset and split: 8,330 / 1,470 / 4,200; boxes per split; 10 classes; leakage 887; dataset cited as `fu2023ruod` (verified 2026-12-18) | Experimental setup | [data record](../tracking/experiments.md#data-ruod-split), `configs/splits/split_manifest.json`, `runs/prepare_ruod_2026-12-17.log` | data available (final after DEC-006 re-run verified) |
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

Out of scope: any Raspberry Pi latency figure and demo screenshots ([DEC-007](../tracking/decisions.md#dec-007)).

## Links
- Depends on: [TR-005](../test_reports/TR-005.md) (TAB-11), [paper_ledger.md](paper_ledger.md), [experiments.md](../tracking/experiments.md), [TR-001](../test_reports/TR-001.md), [targets_vs_results.md](../tracking/targets_vs_results.md)
- Used by: the future `draft.md`, Testing (figure sources), Research
