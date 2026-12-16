# Research Questions and Hypotheses

**Last updated:** 2026-12-16 · **Version:** 0.1 (Cycle 1) · **Change summary:** RQ-001 to RQ-002, H-001 (V1). All DRAFT.

> Questions are phrased so that a negative answer is possible. No hypothesis is validated: there are no `[AVX-RESULT]`s yet. Scope: RUOD only ([DEC-001](../tracking/decisions.md#dec-001)).

<a id="rq-001"></a>
### RQ-001
What detection quality (mAP@0.50:0.95, mAP@0.50, P, R, per-class AP) and cost (params, GFLOPs, model-only latency on the local device) does unmodified YOLOv13n reach on RUOD under the AquaVision-X protocol, and how large is its seed-to-seed variance?
*(V0; descriptive, no hypothesis. Answers the variance question that the tally rule of every later target depends on.)*

<a id="rq-002"></a>
### RQ-002
Does adding local, input-adaptive multi-scale depthwise context at the backbone outputs of YOLOv13n improve RUOD validation accuracy beyond what HyperACE and the existing 7×7 depthwise kernels already provide, within a lightweight cost budget?
*(V1; motivated by [GAP-001](research_gap_analysis.md#gap-001).)*

<a id="h-001"></a>
### H-001 : Selective multi-scale DW context (LACFM-v1) improves YOLOv13n on RUOD within budget

- **Research question:** [RQ-002](#rq-002)
- **Independent variable:** presence or absence of three LACFM-v1 blocks ([REC-001](architecture_research.md#rec-001)) at backbone taps P3, P4 and P5.
- **Dependent variables:** val mAP@0.50:0.95 (primary); val mAP@0.50, recall, AP_small (if measurable); params; GFLOPs @640; model-only latency on the local GPU.
- **Baseline:** unmodified YOLOv13n (V0), identical recipe, split and seed set ([EXP-001](research_methodology.md#exp-001)).
- **Controlled experiment:** [EXP-002](research_methodology.md#exp-002). Held constant: data split, input size, epochs, optimiser and LR schedule, augmentations, initialisation policy, seeds, hardware, software versions, evaluation script and NMS/confidence settings.
- **Evaluation metric and success criterion:** [TGT-V1](performance_targets.md#tgt-v1) (DRAFT): mean Δ mAP@0.50:0.95 ≥ +0.5 and > 1 seed std; Δparams ≤ +12%, ΔGFLOPs ≤ +10%, Δlatency ≤ +15%.
- **Expected outcome and rationale `[HYPOTHESIS]`:** a small positive effect is possible because CALSK, a related mechanism in the same baseline and dataset, was reported to add +1.9 mAP50 (YOLO-CAB). A **null result is at least as likely**, because the baseline already contains large DW kernels and global HyperACE context ([architecture_comparison.md](architecture_comparison.md#lacfm)).
- **What would falsify it:** mean Δ mAP@0.50:0.95 < +0.5, or a Δ within 1 seed std, or any cost limit exceeded. Also, if the final learned λ ≈ 0 at all taps, the block was effectively unused. That is an implementation-fault check first ([Loop B](../../CLAUDE.md), RCA).

## Links
- **Depends on:** [research_gap_analysis.md](research_gap_analysis.md), [architecture_research.md](architecture_research.md), [performance_targets.md](performance_targets.md)
- **Used by:** [research_methodology.md](research_methodology.md), Tracking ([traceability.md](../tracking/traceability.md)), Testing
