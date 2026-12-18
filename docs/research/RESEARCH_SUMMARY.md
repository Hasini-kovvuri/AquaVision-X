# AquaVision-X: Research Summary for the Academic Guide

**Last updated:** 2026-12-18 · **Version:** 1.3 · **Change summary:** v1.3 records the user's DEC-018 (accepted) and DEC-020 (rejected; CABW tested in TR-007); v1.2 added the final Phase 1 status (§6), the verified RUOD citation and updated open questions; earlier versions: v1.1.1 Δ unit, v1.1 trim, v1.0 first summary.

> **No AquaVision-X accuracy result exists yet.** Accuracy figures below are "reported by" the named paper. AquaVision-X numbers are test outcomes or dataset counts.

## 1. What the project is

AquaVision-X is an underwater object-detection study built on **YOLOv13n**, the smallest ("nano", about 2.5 M parameters) model in the YOLOv13 family of real-time detectors. The question is whether a few small, well-motivated additions improve it without making it much slower or larger.

- **RUOD only** ([DEC-001](../tracking/decisions.md#dec-001)). RUOD (Fu et al., *Neurocomputing* 517, 2023) is distributed with 9,800 training and 4,200 test images in 10 classes. We make no claim of generalisation beyond RUOD.
- **Validation and test use.** Validation is 15% of the training images, drawn with a fixed seed. The test set is used once per version ([DEC-003](../tracking/decisions.md#dec-003)).
- **Training happens elsewhere.** No full training runs on our PC. An external trainer will run it on the campus GPU ([DEC-004](../tracking/decisions.md#dec-004), [DEC-013](../tracking/decisions.md#dec-013)).
- **Every version must export to ONNX**, a portable model format. This rules out flash-attention, FFT and deformable convolution.
- **Initial weights:** every version starts from COCO-pretrained weights.

## 2. Literature studied

The verified bibliography ([references.bib](references.bib)) has **18 entries**:

- **Four supplied papers plus the official YOLOv13 code:** YOLOv13, YOLO-CAB, FEAPN and a review of YOLOv8–v12 for underwater detection. **YOLO-CAB** (Li et al., *Mathematics*, 2026) is the closest prior work, with the same baseline and dataset as ours.
- **Three generic mechanisms:** Selective Kernel Networks, LSKNet and Wise-IoU.
- **Nine degradation-aware detectors** from a dedicated novelty search ([novelty_option_c.md](novelty_option_c.md)). The key ones are UADet (Wang et al., *JMSE*, 2026) and DeCoDet (Feng et al., arXiv 2409.19833).
- **Two dataset papers (added 2026-12-18):** the RUOD paper itself, and RUOD-R (Awad et al., *IEEE Access*, 2026), which re-annotates RUOD's labels.

**Reading limitations.** YOLOv13 and YOLO-CAB were read from web versions (some YOLO-CAB tables unreadable); the dataset papers at abstract level only. Google Scholar and forward-citation searches were not run.

## 3. Overlap verdicts on the original proposal

An **overlap verdict** judges how much a proposed module duplicates existing work ([architecture_comparison.md](architecture_comparison.md)).

| Original module | Closest prior work | Verdict | Why |
|---|---|---|---|
| LACFM (adaptive multi-scale context) | SKNet; YOLO-CAB's CALSK | SUBSTANTIAL OVERLAP | Known selective-kernel mechanism; YOLO-CAB already adds 3/5/7 context filters to YOLOv13n on RUOD. |
| LBAM (bidirectional fusion) | YOLOv13n's neck and FullPAD gates | REDUNDANT WITH BASELINE | The baseline already fuses features in both directions with learnable gates. |
| Boundary-Preserving Attention | YOLO-CAB's SBAM | SUBSTANTIAL OVERLAP | Every element of the specification is in SBAM, at the same position. |
| Category-aware localisation loss | YOLO-CAB's MCAWIoU | SUBSTANTIAL OVERLAP | Weighting the box loss by per-class difficulty is MCAWIoU's idea. |

## 4. Chosen direction: option C

A rule fixed in advance ([DEC-003](../tracking/decisions.md#dec-003)): if published work matched **option C** (an explicit image-degradation estimate steering context and edge processing, LBAM dropped), switch to **option A**, a labelled replication.

**Result.** No verified work matched. The closest, UADet, computes similar statistics as **one global vector per image**; option C uses a **per-location map** to choose receptive fields and gate an edge prior. Option C was adopted on 2026-12-16 ([APR-007](../tracking/approvals.md#apr-007)), and **the guide approved it for now on 2026-12-18** ([DEC-012](../tracking/decisions.md#dec-012)). Whether each module is kept or dropped will be decided per module from measured validation results against the frozen targets (Loop B).

**Our assessment.** Option C recombines published pieces (UADet, DeCoDet, LSKNet, MIP-YOLO11), so it is **INCREMENTAL**, never "novel". The claim holds only if each conditioned module beats an identical copy with the degradation input switched off.

**The versions** ([architecture_research.md](architecture_research.md)):

- **V0:** unmodified YOLOv13n.
- **V1:** a parameter-free degradation estimator plus **LACFM-DC**, which chooses between 3×3, 5×5 and 7×7 context filters pixel by pixel. **V1-u** (map zeroed) is a control, never shipped.
- **V2:** **DC-EdgePrior**, a fixed Sobel edge filter at the two finest detection levels, gated by the map; **V2-u** is its control.
- **V3:** **CABW**, a category-adaptive box-loss weight, labelled a **controlled replication** of the MCAWIoU idea.
- **V4:** consolidation: failed modules removed, leave-one-out ablation, ONNX package.

## 5. Performance targets and how success is judged

The targets were **frozen on 2026-12-16, before any training** ([performance_targets.md](performance_targets.md)); changing one needs a user decision made before results are seen. The primary metric is **mAP@0.50:0.95** (mean Average Precision over strict-to-loose box-overlap thresholds). Every target is a change (Δ) relative to **our own measured baseline**, in **mAP percentage points (pp)**: +0.5 pp = +0.005 on the 0–1 scale ([DEC-015](../tracking/decisions.md#dec-015)). Cost limits in "%" are relative.

| Version | Compared with | Primary target (validation) | Cost limit |
|---|---|---|---|
| V0 | — | Sanity band only: mAP@0.50:0.95 between 0.45 and 0.63 (0–1 scale; = 45–63 mAP points) | — |
| V1 | V0 / V1-u | Δ ≥ +0.5 pp vs V0; Δ ≥ +0.3 pp vs V1-u | params ≤ +8%, compute ≤ +10%, CPU latency ≤ +15%, ONNX size ≤ +8% |
| V2 | V1 (or V0+estimator) / V2-u | Δ ≥ +0.3 pp; Δ ≥ +0.2 pp vs V2-u | params ≤ +2%, compute ≤ +4%, latency ≤ +8%, size ≤ +2% |
| V3 | same model without CABW | Hard-class AP Δ ≥ +1.0 pp; overall Δ ≥ −0.1 pp | no inference cost |
| V4 | best closed version; V0 | Within 0.2 pp of the best version; ONNX output matches PyTorch | latency ≤ 1.25 × V0, size ≤ 1.10 × V0 |

**Decision rule.** Each configuration is trained with **3 seeds**. A target is met only if (1) the mean improvement reaches the target, (2) it exceeds the seed-to-seed standard deviation, and (3) every cost limit holds. Comparisons use the validation split only; no significance test is claimed.

## 6. Status at end of Phase 1 (2026-12-18)

**Built and tested on CPU; nothing trained.** V0–V4 and all 11 training configurations pass the gate ([TR-003](../test_reports/TR-003.md)): unit and graph tests 304/304; 1-epoch CPU smoke training 11/11 configurations; resume test 26/26; ONNX export 8/8 model graphs and 11/11 smoke-trained checkpoints. The ONNX parity rule for trained checkpoints was **accepted by the user** on 2026-12-18 ([DEC-018](../tracking/decisions.md#dec-018-accepted)). With a GPU pre-flight check added, the suite passed 368/368 ([TR-004](../test_reports/TR-004.md)).

**Weight initialisation** ([DEC-005](../tracking/decisions.md#dec-005)). 847 of 898 COCO tensors are loaded; the 51 class-count-dependent head tensors (17 per scale) start random, in every version. Effect on accuracy: not measured.

**Data preparation.** The frozen split has 8,330 training and 1,470 validation images from the official 9,800; the 4,200 test images are unchanged. One training image (008431.jpg) had an EXIF rotation tag contradicting its labels; preprocessing neutralises the tag, leaving pixels and split unchanged ([DEC-006](../tracking/decisions.md#dec-006), option A; tested in TR-003).

**Leakage audit** ([TR-005](../test_reports/TR-005.md); data only, no model evaluated):

- **887 of 4,200 test images (21.1%)** have a near-duplicate in our training or validation images; **349** of them are byte-identical copies, all within the 887.
- **RUOD's own labels are inconsistent:** 224 of 405 byte-identical cross-split pairs (55%) carry different annotations.
- A **clean test subset of 3,313 images** is frozen as a **secondary** analysis ([DEC-016](../tracking/decisions.md#dec-016)); the official test split stays primary.
- RUOD test scores may therefore be optimistic, for our versions and published RUOD results alike, and the label noise limits how far any score gap on duplicated images can be interpreted.
- A brief search found no published RUOD duplicate analysis; RUOD-R studies label quality, not duplicates ([GAP-005](research_gap_analysis.md#gap-005)). The audit is a *possible* contribution, pending a fuller search.

**Training plan.** Campus GPU ([DEC-013](../tracking/decisions.md#dec-013)); the Kaggle package is an untested fallback draft. Epochs and batch size are deferred until the GPU is known ([DEC-017](../tracking/decisions.md#dec-017)). The albumentations library is excluded everywhere ([DEC-014](../tracking/decisions.md#dec-014)).

**CABW tested end to end.** CABW (V3, V4) changes class weights only after a 3-epoch warm-up, which 1-epoch smoke runs never reach. Rather than accept this as a limitation (DEC-020, rejected by the user 2026-12-18), [TR-007](../test_reports/TR-007.md) ran V3 and V4 with warm-up 0 for one CPU smoke epoch: all 10 class weights moved from 1.0 (range 0.5–1.5); V0–V2 write no CABW log; no bug found. CABW's accuracy effect needs GPU training.

**No performance results exist.** The only measurements are test outcomes and structural properties (e.g. V1 adds 145,886 parameters, +5.9%; [TR-001](../test_reports/TR-001.md)). Published context: YOLOv13n reaches 52.1 mAP@0.50:0.95 on RUOD **as reported by YOLO-CAB** (custom split, single run).

## 7. Open questions and input wanted

**Open questions:**

1. **Two unread papers** (paywalled) might match option C. A match would need a decision before V1/V2 training ([RISK-007](../tracking/risks.md#risk-007)).
2. **Searches must be re-run before submission:** the novelty search (2026-12-16) and the brief RUOD leakage prior-work search (2026-12-18).
3. **Epochs and batch size:** one decision for all versions, before V0 trains ([DEC-017](../tracking/decisions.md#dec-017)).

Resolved since v1.1: Δ unit in pp ([DEC-015](../tracking/decisions.md#dec-015)); albumentations excluded ([DEC-014](../tracking/decisions.md#dec-014)); campus GPU ([DEC-013](../tracking/decisions.md#dec-013)); option C approved for now ([DEC-012](../tracking/decisions.md#dec-012)); ONNX checkpoint parity rule accepted ([DEC-018](../tracking/decisions.md#dec-018-accepted)); CABW tested end to end ([DEC-020](../tracking/decisions.md#dec-020) rejected; [TR-007](../test_reports/TR-007.md)).

**Guide's input wanted on:**

- Is an INCREMENTAL contribution with matched controls acceptable for a paper?
- Should the RUOD leakage audit be presented as a contribution, a limitation, or both?
- Can you provide access to the unread papers?
- Are 3 seeds adequate, and what epoch budget suits the campus GPU?

## Links

- **Depends on:** research documents in this folder, [decisions.md](../tracking/decisions.md), [risks.md](../tracking/risks.md), [TR-001](../test_reports/TR-001.md), [TR-003](../test_reports/TR-003.md), [TR-004](../test_reports/TR-004.md), [TR-005](../test_reports/TR-005.md), [TR-007](../test_reports/TR-007.md)
- **Used by:** the guide handover (`handover/for_guide/`), Tracking, the Phase 1 final report
