# Research Methodology and Experiment Designs

**Last updated:** 2026-12-18 · **Version:** 0.2.1 · **Change summary:** v0.2.1 (2026-12-18): §1 Dataset row status updated (split confirmed; licence unconfirmed, see [dataset_source_record.md](dataset_source_record.md)). v0.2: Protocol rewritten for [DEC-004](../tracking/decisions.md#dec-004) (external GPU trainer; this PC runs CPU-only tests and ONNX benchmarks) and [DEC-003](../tracking/decisions.md#dec-003) (15% val split, COCO init, option C). EXP-001 updated. EXP-002 re-specified for LACFM-DC. New EXP-003 to EXP-008. The EXP-002 v0.1 text is moved to [Superseded](#superseded).

> **EXP IDs are provisional.** Research proposes; Tracking registers (CLAUDE.md §4). No training is authorised on this PC (DEC-004). Training runs are done by the **external trainer** from the handover package. Scope: RUOD only ([DEC-001](../tracking/decisions.md#dec-001)). Every write-up states that generalisation beyond RUOD is not claimed ([RISK-005](../tracking/risks.md#risk-005)).

<a id="protocol"></a>
## 1. Common protocol (identical for every training run)

| Item | Protocol | Status |
|---|---|---|
| Dataset | RUOD (github.com/dlut-dimt/RUOD). 10 classes. Official 9,800 train / 4,200 test (reported by FEAPN p.11; confirmed from the annotation JSONs 2026-12-17, see tech_inventory.md) | Split: confirmed. Licence: **unconfirmed** (2026-12-18, [dataset_source_record.md](dataset_source_record.md#licence)) |
| Validation split | 15% of official train, fixed split seed, near-duplicate-aware, **split files committed** and shipped in the handover | DEC-003 |
| Test split | Official 4,200 test images, evaluated **once** per version at close (the trainer runs it only when Tracking requests the close) | CLAUDE.md §5 |
| Initialisation | COCO `yolov13n.pt` for all versions, loaded with the **remapper** ([REC-002](architecture_research.md#rec-002)). New layers identity-at-init | DEC-003 |
| Input size | 640×640 | Draft |
| Attention path | **flash-attn disabled in training** for every run (`USE_FLASH_ATTN = False` via the AVX shim, per Development [MSG-006](../comms/inbox/research.md#msg-006)), so training, evaluation and ONNX share the same A2C2f numerics. Research supports Development's recommendation (HO-001 §8 Q2) | Needs user confirmation |
| Recipe | Repo-default YOLOv13 hyperparameters (record the exact `default.yaml` hash). **Recommended:** epochs 300, batch 32, SGD, lr0 0.01, close_mosaic 10, AMP on, `deterministic=True`. Identical for all runs. If memory forces a smaller batch, it is reduced for **all** runs | **Epochs and batch need a DEC** |
| Seeds | 0, 1, 2 for every configuration (paired) | Relayed user decision |
| Checkpoint compared | `last.pt` (`best.pt` secondary) ([comparison rule](performance_targets.md#comparison-rule)) | Draft |
| Metrics (trainer) | mAP@0.50:0.95, mAP@0.50, mAP@0.75, P, R, F1, per-class AP@0.50 and AP@0.50:0.95, confusion matrix. AP_S/M/L via pycocotools on the val predictions JSON. Training wall-time, GPU model, driver/CUDA/torch versions | Draft |
| Diagnostics (trainer) | Final λ of every gated module; per-tap mean/std of A_k (V1) and M (V2) over val; CABW per-class w_c and m_c per epoch (V3) | Draft |
| Efficiency (this PC) | `model.info()` params/GFLOPs @640; ONNX Runtime CPU FP32 batch 1, fixed threads, 50 warm-up + 200 timed, median; ONNX size. Run by Testing **before handover** (no training needed) | Allowed under DEC-004 |
| Reporting | Mean ± std (n − 1) over seeds. Differences within 1 std are not called improvements. Paper numbers never mixed into AVX tables | Fixed |
| Trainer return package | `results.csv`, `args.yaml`, `last.pt`/`best.pt`, val predictions JSON, environment dump, git commit of the handover, for every run | Draft |

<a id="exp-001"></a>
### EXP-001 : V0 — YOLOv13n baseline on RUOD
- **Tests:** [RQ-001](research_questions.md#rq-001), sanity vs [TGT-V0](performance_targets.md#tgt-v0) · **Configs:** V0 ([REC-002](architecture_research.md#rec-002)), nc = 10 · **Held constant:** §1 · **Splits:** train-minus-val / val; test once at V0 close · **Seeds:** 0, 1, 2 · **Metrics:** §1 plus seed std (input to every tally rule) · **Runs:** 3 · **Compute:** not estimable here (trainer to report GPU-hours after run 1) · **Authorization:** YES (user DEC on recipe) · **Owner:** external trainer runs it; Testing checks it; Tracking registers it · **Status:** PLANNED · **Results:** none.

<a id="exp-002"></a>
### EXP-002 : V1 — V0 + DE + LACFM-DC vs V0
- **Tests:** [H-002](research_questions.md#h-002) vs [TGT-V1](performance_targets.md#tgt-v1) Part A · **Configs:** EXP-001 runs vs `aquavision_v1_lacfm_dc.yaml` ([REC-003](architecture_research.md#rec-003)) · **Held constant:** §1. V0 runs are reused only if the commit (except the added modules), environment and recipe are unchanged; otherwise V0 is re-run · **Seeds:** 0, 1, 2 · **Extra metrics:** λ per tap, A_k statistics · **Runs:** 3 (+3 if V0 is re-run) · **Authorization:** YES · **Status:** PLANNED.

<a id="exp-003"></a>
### EXP-003 : V1-u — unconditioned control (claim test for option C, context)
- **Tests:** [H-003](research_questions.md#h-003) vs [TGT-V1](performance_targets.md#tgt-v1) Part B · **Configs:** `aquavision_v1u_lacfm_dc_uncond.yaml` (`cond: false`; identical parameters) vs EXP-002 · **Held constant:** §1 · **Seeds:** 0, 1, 2 · **Extra:** the same A_k diagnostics (to show whether selection still varies spatially without D) · **Runs:** 3 · **Mandatory** (the option-C claim cannot be made without it) · **Status:** PLANNED.

<a id="exp-004"></a>
### EXP-004 : V2 — base + DC-EP vs base
- **Tests:** [H-004](research_questions.md#h-004) vs [TGT-V2](performance_targets.md#tgt-v2) Part A · **Configs:** base (closed V1, or V0 + DE per the V1-close DEC) vs base + DC_EdgePrior at P3/P4 ([REC-004](architecture_research.md#rec-004)) · **Held constant:** §1 · **Seeds:** 0, 1, 2 · **Extra:** λ_e, gate M mean/std · **Runs:** 3 (+3 if the base must be trained, i.e. the V0 + DE case) · **Status:** PLANNED (after V1 close).

<a id="exp-005"></a>
### EXP-005 : V2-u — unconditioned edge-gate control
- **Tests:** [H-005](research_questions.md#h-005) vs [TGT-V2](performance_targets.md#tgt-v2) Part B · **Configs:** `aquavision_v2u_dcep_uncond.yaml` vs EXP-004 · **Seeds:** 0, 1, 2 · **Runs:** 3 · **Mandatory** · **Status:** PLANNED.

<a id="exp-006"></a>
### EXP-006 : V3 — CABW (β = 0.5) vs baseline loss (β = 0), same architecture
- **Tests:** [H-006](research_questions.md#h-006) vs [TGT-V3](performance_targets.md#tgt-v3) · **Configs:** closed V2 architecture (or the best closed version) with `cabw_beta` 0.5 vs 0.0 ([REC-005](architecture_research.md#rec-005)) · **Held constant:** §1 and the architecture · **Pre-step:** Tracking records the hard-class set H₃ from the β = 0 runs **before** the β = 0.5 runs · **Seeds:** 0, 1, 2 · **Extra:** per-class w_c and m_c per epoch · **Runs:** 3 (β = 0 reused from the base version if unchanged) · **Status:** PLANNED.

<a id="exp-007"></a>
### EXP-007 : V4 — leave-one-out ablation of the final configuration
- **Tests:** [H-007](research_questions.md#h-007) vs [TGT-V4](performance_targets.md#tgt-v4) · **Configs:** final configuration F; F − LACFM-DC (DE kept if DC-EP is retained); F − DC-EP; F − CABW (= the V2-architecture β = 0 runs, reused). Only components retained in F are removed · **Seeds:** 0, 1, 2 · **Runs:** ≤ 6 new (two removals × 3), fewer if runs can be reused · **Status:** PLANNED.

<a id="exp-008"></a>
### EXP-008 : Local efficiency and ONNX benchmark (every version; no training)
- **Tests:** cost limits of TGT-V1 to TGT-V4 and the deployment part of [TGT-V4](performance_targets.md#tgt-v4) · **Where:** this PC, CPU only, by Testing · **What:** params/GFLOPs, ONNX export with allowlist report, ORT parity (random weights with non-trivial gates before handover; trained weights at V4), CPU median latency, ONNX size, for V0, V1, V1-u, V2, V2-u, V4 · **Authorization:** inference-only benchmarking. Research believes DEC-004 covers it, **but Tracking should confirm** · **Status:** PLANNED (can run as soon as each version's code passes L1–L3).

<a id="run-budget"></a>
## 2. External-trainer run budget (planning, not authorised)

| EXP | Config | Runs |
|---|---|---|
| EXP-001 | V0 | 3 |
| EXP-002 | V1 | 3 |
| EXP-003 | V1-u | 3 |
| EXP-004 | V2 (+ base if V0 + DE) | 3 (+3) |
| EXP-005 | V2-u | 3 |
| EXP-006 | V3 (β = 0.5) | 3 |
| EXP-007 | leave-one-out | ≤ 6 |
| **Total** | | **24 – 27 full training runs** + 1 test-set evaluation per closed version |

Each run is a full 640 training run of a ~2.5 M-parameter model on ~8,330 images. GPU-hours are **not estimated** here because the trainer hardware is unknown. The trainer reports the time of the first V0 run, and Tracking re-plans from that.

**Sequencing:** the pipeline is still version by version. The trainer receives V0 + V1 + V1-u first. V2 code is handed over only after V1 closes, because V2's base depends on the V1 outcome.

---

<a id="superseded"></a>
## Superseded

<a id="exp-002-v0-1"></a>
### EXP-002 v0.1 : V1 — V0 + LACFM-v1 vs V0 — SUPERSEDED 2026-12-16
Original: tests H-001 vs TGT-V1 v0.1. Configs: V0 (EXP-001, same seeds) vs V0 + LACFM-v1 at P3/P4/P5 ([REC-001](architecture_research.md#rec-001)). Held constant: everything in §1 (v0.1). V0 runs reused only if commit, environment and recipe are unchanged. Seeds 0, 1, 2. Metrics: §1 list plus the learned λ per LACFM block and branch-weight statistics. Estimated compute ≈ 3 runs at about 1.1 × V0 time. Authorization: YES. Status: PLANNED (draft). Reason superseded: REC-001 → REC-003 (option C); local training replaced by an external trainer (DEC-004).

## Links
- **Depends on:** [research_questions.md](research_questions.md), [performance_targets.md](performance_targets.md), [architecture_research.md](architecture_research.md), [novelty_option_c.md](novelty_option_c.md), [PROJECT_DIRECTION §7–9](../../PROJECT_DIRECTION.md), [DEC-003](../tracking/decisions.md#dec-003), [DEC-004](../tracking/decisions.md#dec-004)
- **Used by:** Tracking ([experiments.md](../tracking/experiments.md), [experiment_registry.csv](../tracking/experiment_registry.csv), [MSG-009](../comms/inbox/tracking.md#msg-009)), Testing ([MSG-011](../comms/inbox/testing.md#msg-011)), Development ([MSG-010](../comms/inbox/development.md#msg-010))
