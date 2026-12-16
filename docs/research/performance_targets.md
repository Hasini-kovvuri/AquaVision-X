# Performance Targets (TGT-V#)

**Last updated:** 2026-12-16 · **Version:** 0.1 (Cycle 1) · **Change summary:** Initial [TGT-V0](#tgt-v0) sanity range and [TGT-V1](#tgt-v1) draft target.

> # DRAFT — NOT FROZEN
> Neither target below is frozen. A target becomes FROZEN only after a **user DEC** logged by Tracking, and it must be frozen **before any V0/V1 result is seen** (CLAUDE.md §6 rule 4; agent spec §18.2). Once frozen, it may only change through a new proposal and a new DEC made before further results.
>
> **All published numbers below are "reported by <paper>". None is an AquaVision-X result.** Targets are relative to **our own measured V0** on **our** validation split, never to paper numbers ([RISK-002](../tracking/risks.md#risk-002)). Dataset scope: RUOD only ([DEC-001](../tracking/decisions.md#dec-001)). No generalisation beyond RUOD is claimed.

---

<a id="tgt-v0"></a>
### TGT-V0 : YOLOv13n baseline — sanity range (no improvement target)

- **Purpose:** only to catch a broken baseline (wrong labels or class map, broken LR, leakage). It is **not** a performance goal.
- **Applies to:** V0 on the **AquaVision-X validation split** (see protocol note), 640×640, the same recipe that V1 will use, mean over seeds.

| Metric | Sanity band | Action if outside |
|---|---|---|
| mAP@0.50:0.95 (val) | **0.45 – 0.63** | Below: check labels/class mapping, LR, schedule length, pretrained loading, image/label pairing. Above: check train/val leakage and near-duplicates, and that the evaluation is on the val split |
| mAP@0.50 (val) | **0.70 – 0.89** | Same as above |
| Per-class AP@0.50 | every class **> 0** | A class at 0 means a class-mapping or label fault |
| Precision, Recall | both **> 0.5** | Below suggests a training or evaluation fault |

- **Justification** (all numbers *reported by* the cited paper, different protocols):
  - **YOLOv13n on RUOD, reported by YOLO-CAB** ([li2026yolocab](literature_review.md#li2026yolocab), HTML §4 text): mAP50 **76.3**, mAP50:95 **52.1**, 300 epochs, 640, batch 64, 7:2:1 custom split, RTX 4090. **This is the only published YOLOv13n-on-RUOD figure found.** The band is centred around it.
  - **Lightweight YOLOv8-family on RUOD, reported by the review** ([tiwari2026review](literature_review.md#tiwari2026review), Table 12 p.38; Table 5 p.28): mAP50 **84.9–87.7**. Ding et al. [12] mAP50:95 **60.8** (with Pro-MSRCR input enhancement). These set the **upper** margin. A vanilla nano baseline clearly above them would be suspicious.
  - **TOOD (ResNet-50, MMDetection, 1333×800, 12 epochs, official 9,800/4,200 split), reported by FEAPN** ([tian2026feapn](literature_review.md#tian2026feapn), Table 2 p.13): mAP 0.572, mAP50 0.837. A heavier, different-framework reference point inside the band.
  - **Lower margin** (≈ 7 points below 52.1): local compute may force a shorter schedule than 300 epochs ([DEC-002](../tracking/decisions.md#dec-002), [RISK-003](../tracking/risks.md#risk-003)), and our validation split differs from YOLO-CAB's.
- **Contradictory evidence** `[CONTRADICTED]`: YOLO-CAB's YOLOv13n mAP50 (76.3) is 8–11 points **below** the YOLOv8-family RUOD mAP50 values in the review (84.9–87.7). Plausible causes, **not resolvable** from the sources: different splits, model sizes (not all nano), input enhancement, epochs. The review's tables also contain internal inconsistencies (p.37–38). The band is therefore deliberately wide.
- **Uncertainty:** high. If G0 shows that only a short schedule (e.g. ≤ 50 epochs) is feasible, the lower bound may be unrealistic. In that case Research will propose a revised band **before** V0 is run, for a new DEC.
- **Status:** **DRAFT — NOT FROZEN** (awaiting user DEC).

---

<a id="tgt-v1"></a>
### TGT-V1 : LACFM-v1 ([REC-001](architecture_research.md#rec-001))

- **Compared against:** V0, measured under the identical protocol ([EXP-001](research_methodology.md#exp-001) vs [EXP-002](research_methodology.md#exp-002)): same split, recipe, epochs, seeds, input size and hardware.
- **Primary metric:** mAP@0.50:0.95 (validation), **target Δ ≥ +0.5** (mean over 3 seeds).
- **Secondary metrics:**
  - mAP@0.50 (val): Δ ≥ **+0.8**
  - Recall (val, at the default confidence/NMS of the evaluation script): Δ ≥ **0.0** (no recall loss)
  - AP_small (val, COCO area definition): Δ ≥ **0.0**, *only if Testing can compute it* (e.g. pycocotools). Otherwise "not measured".
- **Cost budget** (same device, batch 1, same precision, same warm-up and timing method):
  - Δparams ≤ **+12%** of measured V0 (estimate ≈ +9.7%)
  - ΔGFLOPs ≤ **+10%** at 640 (estimate ≈ +7.8%)
  - Δlatency (model-only) ≤ **+15%**
- **Tally rule:** TGT-V1 is **met** if, and only if:
  1. the mean Δ mAP@0.50:0.95 ≥ +0.5, **and**
  2. the mean Δ > 1 × the larger of the V0 and V1 seed standard deviations, **and**
  3. all three cost limits hold, **and**
  4. the secondary metrics are reported. A secondary miss does not fail the target by itself, but it must be stated in the TR.
- **Justification** (reported numbers, not AVX results):
  - CALSK (closest mechanism, same baseline and dataset) **+1.9 mAP50** over YOLOv13n (76.3 → 78.2, reported by YOLO-CAB, single run, custom split). Its mAP50:95 delta could not be extracted.
  - AFRM **+0.8 mAP** (COCO-style mAP50:95) on TOOD-R50, DUO (reported by FEAPN, Table 3 p.14). Quoted for effect size only; no DUO work is planned.
  - YOLOv13's own tunnel ablation shows component-level effects of **+0.2 to +0.9 AP** on COCO (reported by YOLOv13, HTML Table III).
  - LACFM partly duplicates what the baseline already has (7×7 DW kernels, HyperACE). The expected gain is therefore **smaller** than CALSK's. +0.5 mAP50:95 / +0.8 mAP50 is a modest but non-trivial threshold. The cost limits are set slightly above the analytical estimates so that the budget binds if the implementation is inefficient.
- **Uncertainty:** high. (a) Seed variance on RUOD for YOLOv13n is **unknown**. If the V0 seed std is ≥ 0.5 mAP50:95, condition 2 dominates, and a 3-seed design may be under-powered. (b) The most likely outcome per [architecture_comparison.md](architecture_comparison.md#lacfm) is a **null effect**. A miss is a legitimate, reportable result. (c) If the user picks the revised (degradation-conditioned) LACFM, this target must be re-derived **before** it is frozen.
- **Status:** **DRAFT — NOT FROZEN** (awaiting user DEC on [REC-001](architecture_research.md#rec-001) + TGT-V1).

---

## Protocol prerequisites (must be settled before freezing either target)

1. **Validation split:** RUOD's official protocol is **train 9,800 / test 4,200** (reported by FEAPN, §4.1 p.11). It has **no validation split**. CLAUDE.md requires loops on validation and a single test evaluation per version. **Recommendation (user decision; split changes need approval):** carve a validation subset from the official train set (e.g. 15% ≈ 1,470 images, fixed seed, with a near-duplicate check so that duplicates do not cross partitions), and keep the **official 4,200 test images** untouched until version close. YOLO-CAB's 7:2:1 split is **not** recommended because it is not the official test set.
2. **Schedule and initialisation:** epochs and pretrained (COCO `yolov13n.pt`) vs scratch must be fixed **once** for all versions, after G0 hardware is known. Downloading the weights requires user approval.
3. **Seeds:** 3 per configuration (recommended). If compute forces fewer, condition 2 of the tally rule must be revisited **before** freezing.

## Could not verify (this document)
- Which split (val or test) YOLO-CAB's 76.3 / 52.1 come from. Tables were images, and only the text was read.
- Whether YOLO-CAB used pretrained weights (not stated).
- The review's RUOD rows are secondary citations with protocol heterogeneity and internal inconsistencies.
- RUOD seed variance for YOLOv13n (no source reports it).

## Links
- **Depends on:** [literature_review.md](literature_review.md), [architecture_comparison.md](architecture_comparison.md), [architecture_research.md](architecture_research.md#rec-001), [research_methodology.md](research_methodology.md), [RISK-002](../tracking/risks.md#risk-002), [RISK-003](../tracking/risks.md#risk-003), [DEC-001](../tracking/decisions.md#dec-001), [DEC-002](../tracking/decisions.md#dec-002)
- **Used by:** Tracking ([targets_vs_results.md](../tracking/targets_vs_results.md), [decisions.md](../tracking/decisions.md)), Testing (L4 comparison), Development ([MSG-002](../comms/inbox/development.md#msg-002))
