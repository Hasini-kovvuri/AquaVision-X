# Research Gap Analysis (GAP-###)

**Last updated:** 2026-12-18 · **Version:** 0.2 · **Change summary (0.2):** added [GAP-005](#gap-005) (RUOD train/test duplicate leakage; status UNCERTAIN after a brief search). **(0.1, Cycle 1):** GAP-001 to GAP-004, derived from author-stated limitations. All follow-up searches so far are shallow, so **no gap is declared OPEN**.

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

<a id="gap-005"></a>
### GAP-005 : Train/test duplicate leakage in RUOD (dataset-integrity gap)
- **Original source:** not an author-stated limitation. It comes from our own data audit: [TR-005](../test_reports/TR-005.md) (data facts, not model results). Against the AVX train ∪ val split, **887 of 4,200 official test images (21.1 %)** have a near-duplicate (dHash ≤ 5/64), of which **349 are byte-identical** (all within the 887). **224 of 405 byte-identical cross-split pairs (55.3 %) have different labels.** Clean test subset: 3,313 images, frozen by [DEC-016](../tracking/decisions.md#dec-016).
- **Why it matters `[INTERPRETATION]`:** published RUOD test scores (ours later, and other papers' on the official split) may be optimistic for duplicated images. The label disagreement on byte-identical images limits how far a score gap between duplicated and clean test images can be read as memorisation.
- **Follow-up literature check (2026-12-18, brief):** searches S25–S31 in [literature_review.md Appendix A](literature_review.md#s27). **No published RUOD train/test duplicate or leakage analysis was found.** Related but different: RUOD-R (`awad2026ruodr`, IEEE Access 2026) re-annotates RUOD for **annotation quality** (missed instances, box alignment) `[STATED]` (landing page); its full text was not read, so whether it also reports duplicates is unknown. URPC near-duplicates are reported by the DUO paper (snippet level, `[UNVERIFIED]`).
- **Status:** **UNCERTAIN.** The search was brief: no Google Scholar, no forward-citation scan of the RUOD paper, no RUOD-R full text. Do not call the audit a contribution until that fuller search is done.
- **Proposed use:** not a hypothesis. A dataset limitation, plus a **secondary** clean-subset analysis at test time (the official test split stays primary).
- **Cost:** none (data only). **Risks:** prior work may exist that this brief search missed.

## Links
- **Depends on:** [literature_review.md](literature_review.md) (search log, Appendix A), [TR-005](../test_reports/TR-005.md), [DEC-016](../tracking/decisions.md#dec-016)
- **Used by:** [research_questions.md](research_questions.md), [future_research_directions.md](future_research_directions.md), Tracking ([traceability.md](../tracking/traceability.md))
