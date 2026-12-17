# Research Questions and Hypotheses

**Last updated:** 2026-12-16 · **Version:** 0.2 (Stage 1, Cycle 2) · **Change summary:** Option C adopted ([novelty_option_c.md](novelty_option_c.md#verdict)). New RQ-003 to RQ-006 and H-002 to H-007. [RQ-002](#rq-002) and [H-001](#h-001) are SUPERSEDED (kept below). All DRAFT.

> Questions are phrased so that a negative answer is possible. No hypothesis is validated: there is no `[AVX-RESULT]` yet. RUOD only ([DEC-001](../tracking/decisions.md#dec-001)). Training is done externally ([DEC-004](../tracking/decisions.md#dec-004)). Common comparison rule: [performance_targets.md](performance_targets.md#comparison-rule).

<a id="rq-001"></a>
### RQ-001
What detection quality (mAP@0.50:0.95, mAP@0.50, P, R, per-class AP) and cost (params, GFLOPs, ONNX CPU latency on the local PC, ONNX size) does unmodified YOLOv13n reach on RUOD under the AquaVision-X protocol, and how large is its seed-to-seed variance?
*(V0; descriptive. The tally rule of every later target depends on this variance.)*

<a id="rq-003"></a>
### RQ-003
Does adding local multi-scale depthwise context with per-pixel kernel selection at YOLOv13n's backbone outputs improve RUOD validation accuracy within a nano-scale cost budget, and does conditioning that selection on an explicit, spatially resolved degradation map add anything over the same selection without the map?
*(V1; [GAP-001](research_gap_analysis.md#gap-001); option C.)*

<a id="rq-004"></a>
### RQ-004
Does a fixed-operator (Sobel) edge prior injected at the P3/P4 detection inputs improve localisation quality (mAP@0.50:0.95, mAP@0.75), and does gating it with the degradation map add anything over gating it with edge statistics alone?
*(V2; option C.)*

<a id="rq-005"></a>
### RQ-005
Does weighting the box-regression loss by an online per-category difficulty estimate improve AP on the hardest RUOD classes without lowering overall mAP@0.50:0.95?
*(V3; controlled replication of the category-aware weighting concept.)*

<a id="rq-006"></a>
### RQ-006
Does the final AquaVision-X configuration remain exportable to ONNX with standard operators and within a bounded CPU latency and size overhead relative to YOLOv13n, and which retained components still contribute when removed one at a time?
*(V4.)*

---

<a id="h-002"></a>
### H-002 : LACFM-DC improves YOLOv13n on RUOD within budget (V1 vs V0)
- **Research question:** [RQ-003](#rq-003)
- **Independent variable:** presence or absence of DE + three LACFM_DC blocks ([REC-003](architecture_research.md#rec-003)).
- **Dependent variables:** val mAP@0.50:0.95 (primary); mAP@0.50, recall, AP_small (if measured); params; GFLOPs @640; ONNX CPU median latency; ONNX size.
- **Baseline:** V0 ([REC-002](architecture_research.md#rec-002)), identical recipe, split and seeds.
- **Controlled experiment:** [EXP-002](research_methodology.md#exp-002). Held constant: split, input size, epochs, batch, optimiser/LR schedule, augmentation, COCO initialisation, seeds, trainer hardware and software, evaluation script and NMS settings, `last.pt`.
- **Success criterion:** [TGT-V1](performance_targets.md#tgt-v1) Part A.
- **Expected outcome `[HYPOTHESIS]`:** a small positive effect is possible (CALSK +1.9 mAP50 in the same baseline and dataset, reported by YOLO-CAB). A null result is at least as likely (baseline 7×7 DW + HyperACE).
- **Falsified by:** mean Δ < +0.5, or Δ within 1 std, or any cost limit exceeded. Final λ ≈ 0 at all taps points first to an implementation check (RCA).

<a id="h-003"></a>
### H-003 : The degradation map adds value to kernel selection (V1 vs V1-u)
- **Research question:** [RQ-003](#rq-003)
- **Independent variable:** `cond: true` vs `cond: false` (degradation embedding replaced by zeros; **identical parameter count**).
- **Dependent variable:** val mAP@0.50:0.95. Diagnostics: per-tap mean and std of the selection weights A_k, and their correlation with the DE channels σ and h over val images (descriptive, Testing).
- **Baseline:** V1-u.
- **Controlled experiment:** [EXP-003](research_methodology.md#exp-003) (all of H-002's controls).
- **Success criterion:** [TGT-V1](performance_targets.md#tgt-v1) Part B (mean Δ ≥ +0.3 and > 1 std).
- **Expected outcome `[HYPOTHESIS]`:** where local contrast σ and Laplacian energy h are low (hazy or blurred regions), selection shifts toward the 5×5/7×7 branches, and this helps. Risk: the statistics may encode content rather than degradation, giving V1 ≈ V1-u.
- **Falsified by:** mean Δ < +0.3 or within 1 std. If this fails, the option-C context claim is **not** made.

<a id="h-004"></a>
### H-004 : DC-EP improves localisation (V2 vs base)
- **Research question:** [RQ-004](#rq-004)
- **Independent variable:** presence or absence of DC_EdgePrior at P3/P4 ([REC-004](architecture_research.md#rec-004)).
- **Dependent variables:** val mAP@0.50:0.95 (primary), mAP@0.75, precision, AP_small, plus costs.
- **Baseline:** the closed V1 configuration (or V0 + DE), same recipe and seeds.
- **Controlled experiment:** [EXP-004](research_methodology.md#exp-004).
- **Success criterion:** [TGT-V2](performance_targets.md#tgt-v2) Part A.
- **Expected outcome `[HYPOTHESIS]`:** fixed gradient features restore weak contours that the learned kernels under-represent after downsampling, which raises mAP@0.75 most. A null effect is plausible.
- **Falsified by:** mean Δ < +0.3, within 1 std, or a cost limit exceeded.

<a id="h-005"></a>
### H-005 : Degradation-conditioned gating beats edge-statistics-only gating (V2 vs V2-u)
- **Research question:** [RQ-004](#rq-004) · **Independent variable:** `cond` on/off in DC_EdgePrior · **Dependent variable:** val mAP@0.50:0.95; diagnostic: gate M mean per DE-σ quantile · **Baseline:** V2-u · **Experiment:** [EXP-005](research_methodology.md#exp-005) · **Success:** [TGT-V2](performance_targets.md#tgt-v2) Part B (Δ ≥ +0.2, > 1 std).
- **Expected outcome `[HYPOTHESIS]`:** the gate learns to suppress edge injection where σ is near 0 (noise-dominated) and to amplify it at intermediate contrast. **Falsified by:** Δ < +0.2 or within 1 std.

<a id="h-006"></a>
### H-006 : Category-adaptive box weighting helps hard classes without hurting mAP@0.50:0.95 (V3)
- **Research question:** [RQ-005](#rq-005) · **Independent variable:** `cabw_beta` 0.5 vs 0.0 ([REC-005](architecture_research.md#rec-005)) · **Dependent variables:** mean AP@0.50:0.95 over the hard-class set H₃ (primary), overall mAP@0.50:0.95 (non-inferiority), mAP@0.50, per-class AP · **Baseline:** same architecture, β = 0 · **Experiment:** [EXP-006](research_methodology.md#exp-006) · **Success:** [TGT-V3](performance_targets.md#tgt-v3).
- **Expected outcome `[HYPOTHESIS]`:** a gain on H₃ is possible. A strict-localisation drop, as reported for MCAWIoU by YOLO-CAB, is a known risk. **Falsified by:** H₃ Δ < +1.0 or within 1 std, or overall Δ < −0.1.

<a id="h-007"></a>
### H-007 : The final model is deployable within budget and each retained component contributes (V4)
- **Research question:** [RQ-006](#rq-006) · **Independent variable:** component removed (leave-one-out) and runtime (PyTorch vs ONNX Runtime) · **Dependent variables:** val mAP@0.50:0.95, ORT parity, CPU latency, ONNX size · **Baseline:** best closed version; V0 for the efficiency ratios · **Experiment:** [EXP-007](research_methodology.md#exp-007), [EXP-008](research_methodology.md#exp-008) · **Success:** [TGT-V4](performance_targets.md#tgt-v4).
- **Expected outcome `[HYPOTHESIS]`:** ONNX parity holds (standard ops only). The latency ratio is the binding constraint. **Falsified by:** any deployment criterion failing.

---

## Superseded

<a id="rq-002"></a>
### RQ-002 — SUPERSEDED 2026-12-16 by [RQ-003](#rq-003)
Original: *Does adding local, input-adaptive multi-scale depthwise context at the backbone outputs of YOLOv13n improve RUOD validation accuracy beyond what HyperACE and the existing 7×7 depthwise kernels already provide, within a lightweight cost budget?* (V1; motivated by GAP-001.) Reason: option C adopted. The unconditioned question is now part of RQ-003 (V1-u).

<a id="h-001"></a>
### H-001 — SUPERSEDED 2026-12-16 by [H-002](#h-002) and [H-003](#h-003)
Original (v0.1): Selective multi-scale DW context (LACFM-v1, [REC-001](architecture_research.md#rec-001)) improves YOLOv13n on RUOD within budget. IV: presence or absence of three LACFM-v1 blocks at P3/P4/P5. DV: val mAP@0.50:0.95 (primary), mAP@0.50, recall, AP_small, params, GFLOPs, latency. Baseline: V0. Experiment: EXP-002. Criterion: TGT-V1 v0.1 (Δ ≥ +0.5, > 1 std; Δparams ≤ +12%, ΔGFLOPs ≤ +10%, Δlatency ≤ +15%). Expected: a small positive effect possible (CALSK +1.9 mAP50, reported by YOLO-CAB); null at least as likely. Falsified by: Δ < +0.5, within 1 std, a cost limit exceeded, or final λ ≈ 0. Reason superseded: REC-001 → REC-003.

## Links
- **Depends on:** [research_gap_analysis.md](research_gap_analysis.md), [novelty_option_c.md](novelty_option_c.md), [architecture_research.md](architecture_research.md), [performance_targets.md](performance_targets.md)
- **Used by:** [research_methodology.md](research_methodology.md), Tracking ([traceability.md](../tracking/traceability.md)), Testing
