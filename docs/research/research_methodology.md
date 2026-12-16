# Research Methodology and Experiment Designs

**Last updated:** 2026-12-16 · **Version:** 0.1 (Cycle 1) · **Change summary:** Protocol draft; EXP-001 (V0) and EXP-002 (V1) designs.

> **EXP IDs are provisional.** Research proposes the designs; Tracking registers and confirms the IDs (CLAUDE.md §4). No experiment is authorised. Long training needs explicit user approval (CLAUDE.md §6). Scope: **RUOD only, no cross-dataset evaluation** ([DEC-001](../tracking/decisions.md#dec-001)). Every write-up must state that generalisation beyond RUOD is not claimed ([RISK-005](../tracking/risks.md#risk-005)). All runs are local ([DEC-002](../tracking/decisions.md#dec-002)).

## 1. Common protocol (applies to every version)

| Item | Draft protocol | Status |
|---|---|---|
| Dataset | RUOD from github.com/dlut-dimt/RUOD. 10 classes, 14,000 images. Official 9,800 train / 4,200 test (reported by FEAPN p.11; to be confirmed against the official repo by Testing/Development) | Licence and split to verify at G0 |
| Validation split | Carve from official train with a fixed seed (recommend 15%), near-duplicate-aware, split files committed | **Needs user DEC** (split decision) |
| Test split | Official 4,200 test images; evaluated **once** per version at close | Fixed by CLAUDE.md §5 |
| Input size | 640×640 | Draft |
| Recipe | Repo-default YOLOv13 training hyperparameters, **identical across versions**. Epochs and batch set after G0 hardware | Pending G0 |
| Initialisation | COCO-pretrained `yolov13n.pt` for all versions (new layers randomly initialised) **or** scratch for all versions | **User choice** (weights download needs approval) |
| Seeds | 3 per configuration (0, 1, 2) | Draft |
| Metrics | mAP@0.50:0.95, mAP@0.50, P, R, F1, per-class AP, confusion matrix. AP_S/M/L via pycocotools if feasible. Params, GFLOPs @640 (stated tool), checkpoint size | Draft |
| Latency | Model-only, batch 1, stated precision (FP32 and FP16 if supported), warm-up ≥ 50 iterations, mean of ≥ 200 timed iterations, same device for all versions | Draft |
| Reporting | Mean ± std over seeds. Differences within 1 std are not called improvements. Paper numbers are never mixed into AVX tables | Fixed (agent spec §10.3) |

<a id="exp-001"></a>
### EXP-001 : V0 — YOLOv13n baseline on RUOD (provisional ID)
- **Tests hypothesis:** none (descriptive, [RQ-001](research_questions.md#rq-001)). Sanity check against [TGT-V0](performance_targets.md#tgt-v0).
- **Configurations compared:** unmodified YOLOv13n (repo @ recorded commit), nc = 10.
- **Held constant:** the full common protocol (§1).
- **Datasets / splits:** RUOD train-minus-val / val. Test once at V0 close.
- **Seeds:** 0, 1, 2.
- **Metrics:** §1 list, plus the seed std (input to every later tally rule).
- **Estimated compute cost:** unknown until G0 (3 × full training runs). Rough estimate: 3 × (epochs × ~8.3 k images) forward/backward passes on the local GPU.
- **Authorization required:** YES.
- **Owner:** Testing (runs it); Tracking (registers it).
- **Status:** PLANNED (draft).
- **Results:** none.

<a id="exp-002"></a>
### EXP-002 : V1 — V0 + LACFM-v1 vs V0 (provisional ID)
- **Tests hypothesis:** [H-001](research_questions.md#h-001) against [TGT-V1](performance_targets.md#tgt-v1).
- **Configurations compared:** V0 (from EXP-001, same seeds) vs V0 + LACFM-v1 at P3/P4/P5 ([REC-001](architecture_research.md#rec-001)).
- **Held constant:** everything in §1. The V0 runs from EXP-001 are reused only if the code commit, environment and recipe are unchanged. Otherwise V0 is re-run.
- **Datasets / splits:** same as EXP-001 (validation only inside loops).
- **Seeds:** 0, 1, 2.
- **Metrics:** §1 list, plus the learned λ per LACFM block and the branch-weight statistics (mean a_k per tap). These are diagnostics for RCA.
- **Estimated compute cost:** ≈ 3 training runs, about 1.1 × the V0 time (estimate from the +7.8% GFLOPs).
- **Authorization required:** YES (after REC-001 + TGT-V1 approval).
- **Owner:** Testing (runs it); Tracking (registers it).
- **Status:** PLANNED (draft).
- **Results:** none.

## Links
- **Depends on:** [research_questions.md](research_questions.md), [performance_targets.md](performance_targets.md), [architecture_research.md](architecture_research.md), [PROJECT_DIRECTION §7–9](../../PROJECT_DIRECTION.md)
- **Used by:** Tracking ([experiments.md](../tracking/experiments.md), [experiment_registry.csv](../tracking/experiment_registry.csv)), Testing
