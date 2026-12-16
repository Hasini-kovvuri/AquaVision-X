# Research Gap Analysis (GAP-###)

**Last updated:** 2026-12-16 · **Version:** 0.1 (Cycle 1) · **Change summary:** GAP-001 to GAP-004, derived from author-stated limitations. All follow-up searches so far are shallow, so **no gap is declared OPEN**.

<a id="gap-001"></a>
### GAP-001 : Lightweight input-adaptive context refinement for underwater detection
- **Original source(s):** [tian2026feapn](literature_review.md#tian2026feapn), §5 p.20 (limitation 1: AFRM/DFAM add parameters and compute, which hinders real-time AUV use; future work: lightweight design) `[STATED]`.
- **Limitation described:** adaptive receptive-field refinement (AFRM) is heavy (+25.5 M params on TOOD-R50, Table 3 p.14) `[STATED]`.
- **Why it matters underwater `[INTERPRETATION]`:** scale variation and blur need adaptive context, but on-board detectors are nano-scale.
- **Follow-up literature check:** S4, S5 (2026-12-16, WebSearch). YOLO-CAB's CALSK is a lightweight multi-scale context block in YOLOv13n on RUOD. SKNet/LSKNet are generic selective kernels. Leads BGLE-YOLO and DyAqua-YOLO were not read.
- **Status:** **PARTIALLY ADDRESSED** (by CALSK). Remainder: no published evidence was found on whether *input-adaptive* (selective) context adds value **on top of YOLOv13's HyperACE** at the nano scale, with seed statistics.
- **Proposed testable improvement:** [H-001](research_questions.md#h-001).
- **Expected cost (estimate):** ≈ +0.24 M params, +0.5 GFLOPs ([REC-001](architecture_research.md#rec-001)).
- **Implementation difficulty:** Low.
- **Validation experiment:** [EXP-002](research_methodology.md#exp-002).
- **Risks:** null effect due to redundancy with the baseline.

<a id="gap-002"></a>
### GAP-002 : Manually fixed frequency bands in frequency-guided refinement
- **Source:** [tian2026feapn](literature_review.md#tian2026feapn), §5 p.20 (limitation 2) `[STATED]`.
- **Status:** **UNCERTAIN** (no follow-up search yet). Relevant only if the "Frequency" part of LACFM is pursued. The FS ablation shows no overall mAP gain on DUO (Table 3, p.14), which weakens the case.
- **Validation experiment:** none planned.

<a id="gap-003"></a>
### GAP-003 : Unablated baseline modifications and single-run evidence in YOLOv13-based underwater detection
- **Source:** [li2026yolocab](literature_review.md#li2026yolocab), §3.1 (four FullPAD tunnels removed and DSC3k2 → C3k2, not ablated) and §4 (no seed statistics found in the text) `[STATED]`/`[INTERPRETATION]`. Supported by the review §8 p.49 and §13 p.56 (reproducibility and split inconsistency) `[STATED]`.
- **Status:** **UNCERTAIN.** A methodological gap, not a method gap. It supports the "controlled study" framing (option (a) in [architecture_comparison.md](architecture_comparison.md#overall-assessment)).

<a id="gap-004"></a>
### GAP-004 : Category-aware localisation weighting — benefit for strict localisation unclear
- **Source:** [li2026yolocab](literature_review.md#li2026yolocab), §4 ablation text: MCAWIoU alone gives mAP50:95 51.8 vs 52.1 baseline `[STATED]`.
- **Status:** **UNCERTAIN** (search S6 found only sample-level reweighting; snippets only).
- **Relevance:** V4 (later Stage 1).

## Links
- **Depends on:** [literature_review.md](literature_review.md) (search log, Appendix A)
- **Used by:** [research_questions.md](research_questions.md), [future_research_directions.md](future_research_directions.md), Tracking ([traceability.md](../tracking/traceability.md))
