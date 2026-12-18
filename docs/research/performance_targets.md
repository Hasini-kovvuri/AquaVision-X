# Performance Targets (TGT-V#)

**Last updated:** 2026-12-18 · **Version:** 0.2.2 (link only) · **Change summary (0.2.2, 2026-12-18):** the unit note's plain-text reference to the pending decision is replaced by a link to [DEC-015](../tracking/decisions.md#dec-015) ([MSG-044](../comms/inbox/tracking.md#msg-044)). Link/wording only; no value, comparison, seed rule or decision rule changed. **Change summary (0.2.1, 2026-12-18):** unit clarification per the [2026-12-18 user decision on the Δ unit](#unit-clarification-2026-12-18): "pp" (mAP percentage points) added to accuracy Δ values, and both scales stated for the V0 band. No numeric value, comparison, seed rule or decision rule changed. **Change summary (0.2, 2026-12-16):** Targets re-derived for option C ([novelty_option_c.md](novelty_option_c.md#verdict)) and [DEC-004](../tracking/decisions.md#dec-004) (external GPU training; ONNX/CPU deployment). New: [TGT-V1](#tgt-v1) (LACFM-DC, plus claim test V1-C), [TGT-V2](#tgt-v2) (DC-EP, plus V2-C), [TGT-V3](#tgt-v3) (CABW), [TGT-V4](#tgt-v4) (consolidation/deployment). [TGT-V0](#tgt-v0) is updated with ONNX sanity checks. The v0.1 TGT-V1 (LACFM-v1) text is moved to [Superseded](#superseded).

> # FROZEN 2026-12-16 by Tracking (DEC-004), before any training
> [TGT-V0](#tgt-v0) to [TGT-V4](#tgt-v4) and the [common comparison rule](#comparison-rule) were frozen by Tracking on 2026-12-16. This applies the [DEC-004](../tracking/decisions.md#dec-004) rule ("Tracking freezes the targets before handover") and the [DEC-003](../tracking/decisions.md#dec-003) direction rule (option C adopted, [novelty_option_c.md](novelty_option_c.md#verdict)). The orchestrator applied the standing rules; no new user decision was made. No AquaVision-X training run or result existed at the time of the freeze. The freeze record, the SHA256 of this file after the freeze, and the frozen training protocol are in [targets_vs_results.md](../tracking/targets_vs_results.md#freeze-2026-12-16). From now on, a target changes only through a new proposal and a new user DEC made before further results are seen (CLAUDE.md §6 rule 4). Any other edit to the target text is an integrity flag.
> *Pre-freeze text of this banner: "DRAFT — awaiting Tracking freeze (DEC-003/DEC-004). No target below is frozen. Each becomes FROZEN only after a user DEC logged by Tracking, before any training of that version (DEC-003). After that it changes only through a new proposal and a new DEC, made before further results are seen (CLAUDE.md §6 rule 4)."*
>
>
> <a id="unit-clarification-2026-12-18"></a>
> **Unit clarification, 2026-12-18 (wording only; user decision of 2026-12-18 in the autonomous-run brief: "Δ targets are in mAP percentage points (wording fix only; values unchanged)", logged by Tracking as [DEC-015](../tracking/decisions.md#dec-015)).** Every accuracy Δ in this file (mAP, per-class AP, H₃-mean AP, precision, recall, AP_small), the V4 non-inferiority margin (− 0.2) and ORT-vs-PyTorch mAP tolerance (0.1), and the seed std used in tally condition (2) are in **mAP percentage points (pp)**, i.e. on the 0–100 scale: **+0.5 pp = +0.005 on the 0–1 scale**. Absolute levels in the [TGT-V0](#tgt-v0) table are written on the **0–1 scale** (ultralytics/pycocotools output), with the 0–100 equivalent given beside them. Cost limits written as "%" (Δparams, ΔGFLOPs, Δlatency, ΔONNX size) are **relative** percentages of the base value, and "1.25 × V0" / "1.10 × V0" are ratios; neither is pp. Testing must convert the 0–1 metric output to points (× 100) before computing Δ. The [Superseded](#superseded) section is left verbatim (it was never frozen) and is read with the same unit. This note adds units only: **no numeric value, comparison, seed rule or decision rule was changed**, and the freeze of 2026-12-16 stands; Tracking records the SHA256 before/after this wording edit.
>
> **All published numbers below are "reported by <paper>". None is an AquaVision-X result.** Targets are relative to **our own measured baseline** on **our** validation split (15% of RUOD train, fixed seed; [DEC-003](../tracking/decisions.md#dec-003)), never to paper numbers ([RISK-002](../tracking/risks.md#risk-002)). RUOD only ([DEC-001](../tracking/decisions.md#dec-001)); no generalisation claimed.

---

<a id="comparison-rule"></a>
## Common comparison rule (applies to every TGT)

- **Runs:** 3 seeds per configuration (0, 1, 2), the same seeds for every configuration, the identical recipe ([research_methodology.md §1](research_methodology.md#protocol)), and the same validation split file.
- **Checkpoint for comparison:** `last.pt` (final epoch). This avoids validation-selection bias, because validation is also the comparison set. `best.pt` metrics are reported as secondary only.
- **Δ** = mean over seeds (new) − mean over seeds (base), in mAP percentage points (pp; [unit note](#unit-clarification-2026-12-18)). **std** = sample standard deviation (n − 1) over the 3 seeds of each configuration, in the same unit (pp).
- **Tally rule:** a TGT is **MET** if and only if (1) the mean Δ of the primary metric ≥ the target, **and** (2) the mean Δ > 1 × max(std_new, std_base), **and** (3) every cost limit holds. Secondary metrics are always reported. A secondary miss does not fail the TGT by itself, but it is stated in the TR.
- **Efficiency measurements** are made **on this PC** by Testing (inference only, allowed under DEC-004). Params and GFLOPs come from `model.info()` at 640. CPU latency uses ONNX Runtime CPU EP, FP32, batch 1, 1×3×640×640, fixed thread count, 50 warm-up + 200 timed iterations, reported as the **median**. ONNX size is the file size after simplification. These do not depend on trained weights, so they can be checked **before handover**.
- Paired per-seed differences are reported descriptively. With n = 3, no significance test is claimed.

---

<a id="tgt-v0"></a>
### TGT-V0 : YOLOv13n baseline — sanity band (no improvement target)

- **Purpose:** only to catch a broken baseline (labels, class map, LR, pretrained loading, leakage). It is **not** a performance goal.
- **Applies to:** V0 ([REC-002](architecture_research.md#rec-002)) on the AVX validation split, 640, `last.pt`, mean of 3 seeds, the recipe of [research_methodology.md §1](research_methodology.md#protocol).

| Metric | Sanity band | Action if outside |
|---|---|---|
| mAP@0.50:0.95 (val) | **0.45 – 0.63** (0–1 scale; = 45–63 mAP points) | Below: check labels/class map, LR, epochs, COCO weight loading, image/label pairing. Above: check train/val leakage and near-duplicates |
| mAP@0.50 (val) | **0.70 – 0.89** (0–1 scale; = 70–89 mAP points) | Same |
| Per-class AP@0.50 | every class **> 0** | Class-map or label fault |
| Precision, Recall | both **> 0.5** (0–1 scale; = 50 points) | Training or evaluation fault |
| ONNX (no training needed) | export passes the [op allowlist](architecture_research.md#onnx-policy) without flash-attn; ORT vs PyTorch raw output ≤ 1e-3 | Deployment blocker → Development |
| Efficiency (descriptive) | params, GFLOPs, CPU median latency, ONNX size **recorded** as the reference for all later Δ | — |

- **Justification** (reported numbers, different protocols): YOLOv13n on RUOD **76.3 mAP50 / 52.1 mAP50:95** (reported by YOLO-CAB, 300 epochs, custom 7:2:1 split, single run). This is still the only YOLOv13n-on-RUOD figure found. YOLOv8-family RUOD mAP50 84.9–87.7 and Ding et al. 60.8 mAP50:95 (reported by the review, Tables 5 and 12, heterogeneous protocols) set the upper margin. TOOD-R50 0.572 / 0.837 (reported by FEAPN, Table 2) lies inside the band.
- **Contradiction `[CONTRADICTED]`:** YOLO-CAB's 76.3 mAP50 sits 8–11 points below the review's YOLOv8 RUOD values. The cause is unresolvable from the sources, so the band is wide.
- **Uncertainty:** the band assumes ≥ 200 epochs with COCO pretraining. If the external trainer must use < 100 epochs, Research will propose a revised band **before** V0 is trained (new DEC).
- **Status:** **FROZEN 2026-12-16 by Tracking (DEC-004), before any training.**

---

<a id="tgt-v1"></a>
### TGT-V1 : DE + LACFM-DC ([REC-003](architecture_research.md#rec-003))

**Part A, keep/drop decision: V1 vs V0** ([EXP-002](research_methodology.md#exp-002)).
- **Primary:** mAP@0.50:0.95 (val), **mean Δ ≥ +0.5 pp**.
- **Secondary:** mAP@0.50 Δ ≥ +0.8 pp. Recall Δ ≥ 0.0 pp. AP_small (COCO area definition, pycocotools) Δ ≥ 0.0 pp if Testing can compute it, otherwise "not measured".
- **Cost budget vs measured V0:** **Δparams ≤ +8%** (estimate +5.9%). **ΔGFLOPs ≤ +10%** (estimate +8.6%). **ΔCPU median latency ≤ +15%**. **ΔONNX size ≤ +8%**.

**Part B, option-C claim test: V1 vs V1-u** ([EXP-003](research_methodology.md#exp-003); identical parameters, `cond: false`).
- **Primary:** mAP@0.50:0.95 (val), **mean Δ ≥ +0.3 pp**, with the same tally conditions (2). There is no cost condition, because the costs are identical by construction (checked at AC-7).

**Outcome table** (fixed in advance):

| Part A | Part B | Consequence |
|---|---|---|
| MET | MET | Keep LACFM-DC. The option-C conditioning claim is **supported** for context |
| MET | not met | Keep the module, but report that the **conditioning claim is not supported**. The degradation map adds nothing over LSK-style selection. The user decides whether V1 ships as V1 or as V1-u |
| not met | any | Loop B ([CLAUDE.md §2](../../CLAUDE.md)). After 3 iterations, the user decides (negative result / revise / drop) |

- **Justification:**
  - Effect size: CALSK (DW 3/5/7 context in YOLOv13n on RUOD) **+1.9 mAP50** (76.3 → 78.2, reported by YOLO-CAB, single run). LACFM-DC partly duplicates the baseline's 7×7 DW kernels and HyperACE, so a smaller gain is expected. +0.5 pp mAP50:95 / +0.8 pp mAP50 is modest but larger than plausible seed noise.
  - Part B: no verified source reports a conditioned-vs-unconditioned ablation for degradation conditioning (UADet's ablation increments were not extracted; [novelty_option_c.md §6](novelty_option_c.md#could-not-verify)). +0.3 pp is set at the scale of single-component effects in YOLOv13's own ablation (**+0.2 to +0.4 AP** per tunnel type on COCO, reported by YOLOv13, HTML Table III).
  - Cost: published underwater modules are far heavier. YOLO-CAB **+44% GFLOPs** (6.13 → 8.85, reported by YOLO-CAB). MIP-YOLO11 **3.61 M / 10.7 GFLOPs vs YOLO11n 2.58 M / 6.3** (reported by MIP-YOLO11). AquaYOLO26 **2.46 M vs 2.42 M** (reported by AquaYOLO26). The budget is set just above our analytical estimate so it binds if the implementation is inefficient.
- **Uncertainty:** high. (a) RUOD seed variance for YOLOv13n is unknown. If std ≥ 0.5 pp, condition (2) dominates and 3 seeds may be under-powered. (b) The most likely outcomes are a null effect vs V0 and V1 ≈ V1-u ([REC-003 risks](architecture_research.md#rec-003)). (c) The CPU latency of DW 7×7 is device-dependent, so the +15% limit may bind before GFLOPs does. (d) If the unresolved novelty leads switch V1 to option A, this TGT must be re-derived before freezing.
- **Status:** **FROZEN 2026-12-16 by Tracking (DEC-004), before any training.**

---

<a id="tgt-v2"></a>
### TGT-V2 : DC-EP edge prior ([REC-004](architecture_research.md#rec-004))

**Base** = the closed V1 configuration if TGT-V1 Part A was met, otherwise V0 + DE (a DEC at V1 close states which).

**Part A: V2 vs base** ([EXP-004](research_methodology.md#exp-004)).
- **Primary:** mAP@0.50:0.95 (val), **mean Δ ≥ +0.3 pp**.
- **Secondary:** mAP@0.75 Δ ≥ +0.3 pp (localisation, which an edge prior should affect most). Precision Δ ≥ −0.5 pp (false-positive control for seabed texture). AP_small Δ ≥ 0.0 pp if measured.
- **Cost budget vs base:** **Δparams ≤ +2%** (estimate +0.9%). **ΔGFLOPs ≤ +4%** (estimate +2.2%). **ΔCPU median latency ≤ +8%**. **ΔONNX size ≤ +2%**.

**Part B: V2 vs V2-u** ([EXP-005](research_methodology.md#exp-005)). **Mean Δ mAP@0.50:0.95 ≥ +0.2 pp**, with tally condition (2). Outcome table as for TGT-V1.

- **Justification:** SBAM (spatial boundary attention at P3–P5 in YOLOv13n, RUOD): the ablation row "+SBAM" gives **78.1 mAP50 / 53.9 mAP50:95** vs the baseline's 76.3 / 52.1 (reported by YOLO-CAB). Whether that row is cumulative with CALSK is **unclear** (tables are images). DC-EP is ~0.02 M params and acts only on P3/P4, so a smaller target (+0.3 pp) than V1 is set. mAP75 is chosen as the secondary metric because the hypothesised mechanism is contour sharpening.
- **Uncertainty:** high. The effect may lie within seed noise. Edge amplification may cost precision.
- **Status:** **FROZEN 2026-12-16 by Tracking (DEC-004), before any training.**

---

<a id="tgt-v3"></a>
### TGT-V3 : CABW category-adaptive box weighting ([REC-005](architecture_research.md#rec-005)), replication

**Comparison:** the same architecture trained with `cabw_beta: 0.5` vs `cabw_beta: 0.0`. The β = 0 runs are the closed base version's runs if commit, environment and recipe are unchanged; otherwise they are re-run ([EXP-006](research_methodology.md#exp-006)).
- **Hard-class set H₃ (procedural, fixed before V3 training):** the 3 classes with the lowest mean per-class val AP@0.50:0.95 of the β = 0 runs. Tracking records them in the freeze DEC.
- **Primary:** mean over H₃ of per-class AP@0.50:0.95, **mean Δ ≥ +1.0 pp**, with tally condition (2) applied to that H₃-mean.
- **Non-inferiority (required):** overall mAP@0.50:0.95 **mean Δ ≥ −0.1 pp**.
- **Secondary:** mAP@0.50 Δ ≥ 0.0 pp. Per-class AP for all 10 classes is reported.
- **Cost:** Δparams = 0, ΔGFLOPs = 0, and the ONNX graph is identical (exact). Training wall-time ≤ +5% (trainer-reported).
- **Justification:** YOLO-CAB reports per-class difficulty concentrated in holothurian and scallop (mean EMA difficulty 0.2831 / 0.2826 vs turtle 0.0648) and that MCAWIoU **alone lowered** mAP50:95 (52.1 → 51.8) while mAP50 rose to 78.0 (reported by YOLO-CAB, text, single run). The target therefore asks for a hard-class gain **without** a strict-localisation loss.
- **Uncertainty:** with n = 3 and per-class APs, std may be large (rare classes). In that case the TGT will fail condition (2), which is a legitimate outcome.
- **Status:** **FROZEN 2026-12-16 by Tracking (DEC-004), before any training.**

---

<a id="tgt-v4"></a>
### TGT-V4 : Consolidation and deployment ([REC-006](architecture_research.md#rec-006))

- **Non-inferiority:** the final configuration's mean mAP@0.50:0.95 ≥ (mean of the best closed version) − 0.2 pp. This applies only if components were removed. If the final configuration equals a closed version, it holds by identity.
- **Leave-one-out (descriptive, [EXP-007](research_methodology.md#exp-007)):** for each retained component, report Δ when it is removed. A component whose removal **does not** lower mAP@0.50:0.95 by more than 1 std is flagged to the user as a drop candidate (DEC).
- **Deployment (all required):**
  - op allowlist passed (no DFT/STFT/DeformConv/GridSample/custom/flash-attn)
  - ORT vs PyTorch raw-output max abs diff ≤ 1e-3 on 20 fixed val images
  - ORT-evaluated val mAP@0.50:0.95 within 0.1 pp of PyTorch
  - **CPU median latency ≤ 1.25 × V0's** (≈ V1 +15% compounded with V2 +8%)
  - **ONNX size ≤ 1.10 × V0's**
- **Raspberry Pi latency:** **not measured** (no device; DEC-004). No real-time or embedded claim may be made.
- **Status:** **FROZEN 2026-12-16 by Tracking (DEC-004), before any training.**

---

<a id="protocol-prerequisites"></a>
## Protocol prerequisites (status)

1. **Validation split:** 15% of RUOD official train, fixed seed ([DEC-003](../tracking/decisions.md#dec-003)). The near-duplicate check and committed split files are still required (Testing/Development). The **official 4,200 test images** are used once per version at close.
2. **Initialisation:** COCO `yolov13n.pt` for all versions ([DEC-003](../tracking/decisions.md#dec-003)). New layers use the identity-at-init scheme of each REC.
3. **Seeds:** 3 per configuration (relayed by the orchestrator as a user decision; Tracking to log).
4. **Epochs/batch:** **open**. Research recommends 300 epochs, batch 32 (the same for every run; if memory forces a smaller batch, it is reduced for **all** runs). This must be fixed in a DEC before V0 training ([research_methodology.md §1](research_methodology.md#protocol)).

## Could not verify (this document)
- Which split (val or test) YOLO-CAB's 76.3 / 52.1 come from, and whether the "+SBAM" row is cumulative.
- RUOD seed variance for YOLOv13n (no source reports it).
- UADet ablation increments (not extracted).
- How thop counts pooling and elementwise ops in this repo (affects measured ΔGFLOPs vs the estimate).

---

<a id="superseded"></a>
## Superseded

<a id="tgt-v1-v0-1"></a>
### TGT-V1 v0.1 : LACFM-v1 ([REC-001](architecture_research.md#rec-001)), SUPERSEDED 2026-12-16
**Reason:** REC-001 was replaced by REC-003 under the DEC-003 rule (option C). This target was never frozen. Original text (v0.1), unchanged:
- **Compared against:** V0, measured under the identical protocol (EXP-001 vs EXP-002): same split, recipe, epochs, seeds, input size and hardware.
- **Primary metric:** mAP@0.50:0.95 (validation), **target Δ ≥ +0.5** (mean over 3 seeds).
- **Secondary metrics:** mAP@0.50 (val) Δ ≥ **+0.8**. Recall (val, at the default confidence/NMS of the evaluation script) Δ ≥ **0.0** (no recall loss). AP_small (val, COCO area definition) Δ ≥ **0.0**, *only if Testing can compute it* (e.g. pycocotools); otherwise "not measured".
- **Cost budget** (same device, batch 1, same precision, same warm-up and timing method): Δparams ≤ **+12%** of measured V0 (estimate ≈ +9.7%); ΔGFLOPs ≤ **+10%** at 640 (estimate ≈ +7.8%); Δlatency (model-only) ≤ **+15%**.
- **Tally rule:** met if, and only if: (1) mean Δ mAP@0.50:0.95 ≥ +0.5, **and** (2) mean Δ > 1 × the larger of the V0 and V1 seed standard deviations, **and** (3) all three cost limits hold, **and** (4) the secondary metrics are reported. A secondary miss does not fail the target by itself, but it must be stated in the TR.
- **Justification:** CALSK +1.9 mAP50 over YOLOv13n (reported by YOLO-CAB); AFRM +0.8 mAP on TOOD-R50, DUO (reported by FEAPN, Table 3 p.14); YOLOv13 tunnel ablation +0.2 to +0.9 AP on COCO (reported by YOLOv13, HTML Table III). LACFM partly duplicates the baseline, so a smaller gain than CALSK's is expected.
- **Uncertainty:** high (unknown seed variance; null effect most likely; re-derive if the degradation-conditioned variant is chosen, which has now happened).
- **Status:** SUPERSEDED (was DRAFT — NOT FROZEN).

## Links
- **Depends on:** [architecture_research.md](architecture_research.md) (REC-002 to REC-006), [novelty_option_c.md](novelty_option_c.md), [architecture_comparison.md](architecture_comparison.md), [literature_review.md](literature_review.md), [research_methodology.md](research_methodology.md), [DEC-001](../tracking/decisions.md#dec-001), [DEC-003](../tracking/decisions.md#dec-003), [DEC-004](../tracking/decisions.md#dec-004), [RISK-002](../tracking/risks.md#risk-002), [RISK-003](../tracking/risks.md#risk-003)
- **Used by:** Tracking ([targets_vs_results.md](../tracking/targets_vs_results.md), [decisions.md](../tracking/decisions.md), [MSG-009](../comms/inbox/tracking.md#msg-009)), Testing (L4 comparison, [MSG-011](../comms/inbox/testing.md#msg-011)), Development ([MSG-010](../comms/inbox/development.md#msg-010)), [research_questions.md](research_questions.md)
