# AquaVision-X: Research Summary for the Academic Guide

**Last updated:** 2026-12-18 · **Version:** 1.1.1 · **Change summary:** v1.1.1 states the Δ unit (mAP percentage points, pp) in §5 Table 2 and closes open question 5 (2026-12-18 user decision; wording only, no value changed). v1.1 trimmed to 2–3 printed pages and added the dataset-leakage note. v1.0 was the first plain-language summary of the research documents. It adds no new findings.

> **No AquaVision-X accuracy result exists yet.** Every accuracy figure below is "reported by" the named paper, measured under that paper's own protocol.

## 1. What the project is

AquaVision-X is an underwater object-detection study. It is built on **YOLOv13n**, the smallest ("nano", about 2.5 M parameters) model in the YOLOv13 family of real-time detectors. The question is whether a few small, well-motivated additions improve it without making it much slower or larger.

Scope decisions:

- **RUOD only** ([DEC-001](../tracking/decisions.md#dec-001)). RUOD has 14,000 images in 10 classes, with an official split of 9,800 training and 4,200 test images. We make no claim of generalisation beyond RUOD.
- **Validation and test use.** Our validation set is 15% of the training images, drawn with a fixed seed. The test set is used once per version ([DEC-003](../tracking/decisions.md#dec-003)).
- **Training happens elsewhere.** No full training runs on our PC. We hand over a tested codebase, and an external GPU trainer will run the training later ([DEC-004](../tracking/decisions.md#dec-004)).
- **Every version must export to ONNX**, a portable model format, for a future Raspberry Pi. This rules out flash-attention, FFT and deformable convolution.
- **Initial weights.** Every version starts from COCO-pretrained weights.

## 2. Literature studied

The verified bibliography ([references.bib](references.bib)) has **16 entries**:

- **Four supplied papers plus the official YOLOv13 code:** YOLOv13, YOLO-CAB, FEAPN and a YOLOv8–v12 underwater review. **YOLO-CAB** (Li et al., *Mathematics*, 2026) is the closest prior work. It uses the same baseline and the same dataset as we do.
- **Three generic mechanisms:** Selective Kernel Networks, LSKNet and Wise-IoU.
- **Nine degradation-aware detectors** from a dedicated novelty search ([novelty_option_c.md](novelty_option_c.md)). These detectors estimate haze, colour cast or blur and adapt to it. The key ones are UADet (Wang et al., *JMSE*, 2026) and DeCoDet (Feng et al., arXiv 2409.19833).

**Reading limitations.** YOLOv13 and YOLO-CAB were read from their web versions, and some YOLO-CAB tables could not be read. The search did not use Google Scholar, Semantic Scholar or forward citations.

## 3. Overlap verdicts on the original proposal

An **overlap verdict** judges how much a proposed module duplicates existing work. The scale runs from DISTINCT, through INCREMENTAL and SUBSTANTIAL OVERLAP, to REDUNDANT WITH BASELINE. Details are in [architecture_comparison.md](architecture_comparison.md).

| Original module | Closest prior work | Verdict | Why |
|---|---|---|---|
| LACFM (adaptive multi-scale context) | SKNet; YOLO-CAB's CALSK | SUBSTANTIAL OVERLAP | It is the known selective-kernel mechanism. YOLO-CAB already adds 3/5/7 context filters to YOLOv13n on RUOD. |
| LBAM (bidirectional fusion) | YOLOv13n's neck and FullPAD gates | REDUNDANT WITH BASELINE | The baseline already fuses features in both directions with learnable gates. |
| Boundary-Preserving Attention | YOLO-CAB's SBAM | SUBSTANTIAL OVERLAP | Every element of the specification is in SBAM, at the same position. |
| Category-aware localisation loss | YOLO-CAB's MCAWIoU | SUBSTANTIAL OVERLAP | Weighting the box loss by per-class difficulty is exactly MCAWIoU's idea. |

## 4. Chosen direction: option C

The user fixed a rule in advance ([DEC-003](../tracking/decisions.md#dec-003)):

- Research would search for published work matching **option C**: an explicit image-degradation estimate steering context and edge processing, with LBAM dropped.
- If a match was found, the project would switch to **option A**, a labelled controlled replication of existing modules.

**Result.** No verified work matched. The closest was UADet, which computes nearly the same statistics but as **one global vector per image** that rescales feature channels. Option C uses a **per-location map** to choose receptive fields and to gate an edge prior. **Option C was therefore adopted on 2026-12-16**, by applying the rule ([APR-007](../tracking/approvals.md#apr-007)).

**Our assessment.** Option C recombines published pieces (UADet, DeCoDet, LSKNet, MIP-YOLO11), so it is **INCREMENTAL**, never "novel". The claim holds only if each conditioned module beats an identical copy with the degradation input switched off.

**The versions** ([architecture_research.md](architecture_research.md)):

- **V0:** unmodified YOLOv13n.
- **V1:** a parameter-free degradation estimator plus **LACFM-DC**, which chooses between 3×3, 5×5 and 7×7 context filters pixel by pixel. **V1-u** is the same module with the map zeroed. It is a control and is never shipped.
- **V2:** **DC-EdgePrior**, a fixed Sobel edge filter at the two finest detection levels, gated by the map. **V2-u** is its control.
- **V3:** **CABW**, a category-adaptive box-loss weight. It is labelled a **controlled replication** of the MCAWIoU idea.
- **V4:** consolidation. Modules that failed are removed, then a leave-one-out ablation is run and the ONNX package is built.

## 5. Performance targets and how success is judged

The targets were **frozen on 2026-12-16, before any training** ([performance_targets.md](performance_targets.md)). Changing one needs a new user decision made before results are seen.

- **mAP** (mean Average Precision) is the standard detection accuracy score.
- **mAP@0.50:0.95** is the primary metric. It averages mAP over strict-to-loose box-overlap thresholds.
- Every target is a change (Δ) relative to **our own measured baseline**, never relative to a paper's number.
- **Unit (clarified 2026-12-18, user decision; wording only, values unchanged):** every accuracy Δ is in **mAP percentage points (pp)** on the 0–100 scale, so +0.5 pp = +0.005 on the 0–1 scale that the software prints. Cost limits in "%" are relative to the base model, not pp.

| Version | Compared with | Primary target (validation) | Cost limit |
|---|---|---|---|
| V0 | — | Sanity band only: mAP@0.50:0.95 between 0.45 and 0.63 (0–1 scale; = 45–63 mAP points) | — |
| V1 | V0 / V1-u | Δ ≥ +0.5 pp vs V0; Δ ≥ +0.3 pp vs V1-u | params ≤ +8%, compute ≤ +10%, CPU latency ≤ +15%, ONNX size ≤ +8% |
| V2 | V1 (or V0+estimator) / V2-u | Δ ≥ +0.3 pp; Δ ≥ +0.2 pp vs V2-u | params ≤ +2%, compute ≤ +4%, latency ≤ +8%, size ≤ +2% |
| V3 | same model without CABW | Hard-class AP Δ ≥ +1.0 pp; overall Δ ≥ −0.1 pp | no inference cost |
| V4 | best closed version; V0 | Within 0.2 pp of the best version; ONNX output matches PyTorch | latency ≤ 1.25 × V0, size ≤ 1.10 × V0 |

**Decision rule.** Each configuration is trained with **3 seeds**. A target is met only if all three conditions hold:

1. the mean improvement reaches the target;
2. the mean improvement exceeds the seed-to-seed standard deviation;
3. every cost limit holds.

Comparisons use the validation split only. No significance test is claimed.

**Results so far.** No accuracy result exists. The only measurements are structural properties of untrained models ([TR-001](../test_reports/TR-001.md)): V1 adds 145,886 parameters (+5.9%), and all versions export to ONNX. Published context: YOLOv13n reaches 52.1 mAP@0.50:0.95 on RUOD **as reported by YOLO-CAB**, on a custom split from a single run.

## 6. Status, open questions and input wanted

**Status.** Code for V0–V4 is written, and unit and graph tests have run. A weight-loading defect has been fixed and is awaiting re-test. CPU smoke tests are next.

**Weight initialisation (engineering decision, 2026-12-17).** COCO has 80 classes and RUOD has 10. COCO weights are loaded into every layer whose shape matches (847 of 898 tensors). The 51 class-count-dependent head tensors start from random values. The rule is the same for all versions. Its effect on accuracy is not measured.

**Dataset split and leakage limitation (2026-12-17).** The frozen split has 8,330 training and 1,470 validation images, drawn from the official 9,800 training images. The 4,200 test images are unchanged. Its audit found that **887 of the 4,200 official test images have a near-duplicate in the training set**. We only report this and do not change the official split. RUOD test scores may therefore be optimistic, for all our versions and for published RUOD results alike, and we will state this as a dataset limitation. One mis-rotated training image is corrected in preprocessing (user decision, not yet logged).

**Open questions:**

1. **Two unread papers** (paywalled) might match option C. A match would switch V1–V2 to option A before training ([RISK-007](../tracking/risks.md#risk-007)).
2. **The novelty search is from 2026-12-16** and must be re-run before submission.
3. **The augmentation recipe is undecided:** we have not yet ruled whether the albumentations library is excluded or pinned ([RISK-011](../tracking/risks.md#risk-011)).
4. **The training budget is not confirmed** (default 300 epochs, batch 32; [RISK-009](../tracking/risks.md#risk-009)). The YOLOv13 code licence is AGPL-3.0 ([RISK-008](../tracking/risks.md#risk-008)).
5. ~~**The target deltas have no stated unit.**~~ **Resolved 2026-12-18:** the user confirmed that Δ targets are in mAP percentage points (+0.5 pp = +0.005 on the 0–1 scale); wording fix only, no value changed ([performance_targets.md unit note](performance_targets.md#unit-clarification-2026-12-18); Tracking logs the decision in [decisions.md](../tracking/decisions.md)). This closes the question raised in [MSG-027](../comms/inbox/tracking.md#msg-027).

**Guide's input wanted on:**

- Is UADet close enough to require option A?
- Is an INCREMENTAL contribution with matched controls acceptable for a paper?
- Can you provide access to the unread papers?
- Are 3 seeds, 300 epochs and batch 32 adequate?

## Links

- **Depends on:** [novelty_option_c.md](novelty_option_c.md), [architecture_comparison.md](architecture_comparison.md), [architecture_research.md](architecture_research.md), [performance_targets.md](performance_targets.md), [research_questions.md](research_questions.md), [literature_review.md](literature_review.md), [references.bib](references.bib), [decisions.md](../tracking/decisions.md) (DEC-001, DEC-003, DEC-004), [risks.md](../tracking/risks.md), [TR-001](../test_reports/TR-001.md), `runs/prepare_ruod_2026-12-17.log` (split and leakage audit)
- **Used by:** the guide handover (`handover/for_guide/`), Tracking ([inbox/tracking.md](../comms/inbox/tracking.md))
