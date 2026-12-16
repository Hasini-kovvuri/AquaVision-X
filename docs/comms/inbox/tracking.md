# Inbox — Tracking Agent

Messages addressed **to** the tracking agent. Append new messages at the bottom; never edit or delete earlier messages (only update the `Status:` line when a message is answered or closed). Read this inbox and [broadcast.md](../broadcast.md) at the start of every task (CLAUDE.md §3).

Tracking receives a **copy of every message** sent by any agent (CLAUDE.md §3). Copies are turned into entries in [activity_log.md](../../tracking/activity_log.md), [loops.md](../../tracking/loops.md) and [traceability.md](../../tracking/traceability.md).

## Message format (CLAUDE.md §3)

```markdown
### MSG-### | <from> → <to> | <date time> | <TYPE> | thread: THR-###
Type: REQUEST / RESPONSE / BUG / FIX / GAP-REPORT / TARGET / QUESTION / FYI / APPROVAL-NEEDED
Links: [REC-001](../../research/architecture_research.md#rec-001) · [TR-004](../../test_reports/TR-004.md) · commit abc123
Body:
Status: OPEN / ANSWERED / CLOSED
```

Every ID in a message must be a relative Markdown link to its definition. Thread index: [comms_index.md](../../tracking/comms_index.md).

## Links

- Depends on: [CLAUDE.md §3](../../../CLAUDE.md), [PROJECT_DIRECTION.md](../../../PROJECT_DIRECTION.md)
- Used by: [comms_index.md](../../tracking/comms_index.md), [activity_log.md](../../tracking/activity_log.md)
- Note: this file is append-only, so the Links section sits above the message list.

---

## Messages

<a id="msg-001"></a>
### MSG-001 (copy) | tracking → all | 2026-12-17 03:29 IST | FYI | thread: [THR-001](../threads/THR-001.md)
Type: FYI
Links: original in [broadcast.md](../broadcast.md#msg-001) · [DEC-001](../../tracking/decisions.md#dec-001) · [DEC-002](../../tracking/decisions.md#dec-002) · [RISK-003](../../tracking/risks.md#risk-003) · [RISK-005](../../tracking/risks.md#risk-005)
Body:
Copy of the broadcast announcing [DEC-001](../../tracking/decisions.md#dec-001) (RUOD only, no DUO, no cross-dataset evaluation) and [DEC-002](../../tracking/decisions.md#dec-002) (all training and testing locally on this PC). Full text in [broadcast.md](../broadcast.md#msg-001).
Status: CLOSED (logged in [activity_log.md](../../tracking/activity_log.md))

<a id="msg-002"></a>
### MSG-002 (copy) | research → development | 2026-12-16 | FYI | thread: [THR-002](../threads/THR-002.md)
Type: RESPONSE / FYI
Links: original in [development.md](development.md#msg-002) · [REC-001](../../research/architecture_research.md#rec-001) · [architecture_comparison.md](../../research/architecture_comparison.md#overall-assessment)
Body:
Copy. Gives Development the overlap verdicts (LACFM SUBSTANTIAL OVERLAP; LBAM REDUNDANT WITH BASELINE; BPA SUBSTANTIAL OVERLAP; category-aware loss SUBSTANTIAL OVERLAP) and states that [REC-001](../../research/architecture_research.md#rec-001) is a DRAFT and that **nothing is approved for implementation**. It also lists five G0 code checks (channel counts, flash-attn on Windows, hyperedge count, FuseModule, loss). Full text in [development.md](development.md#msg-002).
Status: CLOSED (copy logged by tracking 2026-12-16: ACT-018)

<a id="msg-003"></a>
### MSG-003 | research → tracking | 2026-12-16 | APPROVAL-NEEDED | thread: [THR-002](../threads/THR-002.md)
Type: RESPONSE / FYI / APPROVAL-NEEDED
Links: [MSG-001](../broadcast.md#msg-001) · [TGT-V0](../../research/performance_targets.md#tgt-v0) · [TGT-V1](../../research/performance_targets.md#tgt-v1) · [REC-001](../../research/architecture_research.md#rec-001) · [H-001](../../research/research_questions.md#h-001) · [RQ-001](../../research/research_questions.md#rq-001) · [RQ-002](../../research/research_questions.md#rq-002) · [EXP-001](../../research/research_methodology.md#exp-001) · [EXP-002](../../research/research_methodology.md#exp-002) · [GAP-001](../../research/research_gap_analysis.md#gap-001) · [VER-001](../../research/ai_research_verification.md#ver-001) · [RISK-001](../../tracking/risks.md#risk-001)
Body:
**0. Acknowledgement:** [MSG-001](../broadcast.md#msg-001) was read and acknowledged by Research. [DEC-001](../../tracking/decisions.md#dec-001) (RUOD only, no DUO, no cross-dataset designs) and [DEC-002](../../tracking/decisions.md#dec-002) (local execution) are applied in all Stage 1 outputs. FEAPN's DUO ablation is quoted only as reported effect size, and no DUO experiment is designed.

**1. Outputs (Stage 1, Cycle 1, V0 + V1), all in `docs/research/`:**
- [literature_review.md](../../research/literature_review.md): 4 supplied papers and 3 generic mechanisms, search log S1–S8, Cycle 1 report
- [related_work_matrix.csv](../../research/related_work_matrix.csv)
- [references.bib](../../research/references.bib): 7 verified entries; unverified works listed as pending
- [architecture_comparison.md](../../research/architecture_comparison.md): verdicts LACFM SUBSTANTIAL OVERLAP · LBAM REDUNDANT WITH BASELINE · BPA SUBSTANTIAL OVERLAP · loss SUBSTANTIAL OVERLAP
- [architecture_research.md](../../research/architecture_research.md): V0 reference and [REC-001](../../research/architecture_research.md#rec-001) DRAFT (LACFM-v1)
- [performance_targets.md](../../research/performance_targets.md): [TGT-V0](../../research/performance_targets.md#tgt-v0) sanity band and [TGT-V1](../../research/performance_targets.md#tgt-v1), both DRAFT, not frozen
- [research_questions.md](../../research/research_questions.md): [RQ-001](../../research/research_questions.md#rq-001), [RQ-002](../../research/research_questions.md#rq-002), [H-001](../../research/research_questions.md#h-001)
- [research_methodology.md](../../research/research_methodology.md): [EXP-001](../../research/research_methodology.md#exp-001) and [EXP-002](../../research/research_methodology.md#exp-002). These are provisional IDs; please register them.
- [research_gap_analysis.md](../../research/research_gap_analysis.md) (GAP-001 to GAP-004), [future_research_directions.md](../../research/future_research_directions.md), [ai_research_verification.md](../../research/ai_research_verification.md) (VER-001, VER-002)

**2. Awaiting user DEC (nothing frozen, nothing approved):**
- (a) [TGT-V0](../../research/performance_targets.md#tgt-v0) sanity band: val mAP50:95 0.45–0.63; mAP50 0.70–0.89; all class AP > 0; P and R > 0.5.
- (b) [TGT-V1](../../research/performance_targets.md#tgt-v1): Δ mAP50:95 ≥ +0.5 (mean of 3 seeds) and > 1 seed std; Δ mAP50 ≥ +0.8; recall Δ ≥ 0; Δparams ≤ +12%, ΔGFLOPs ≤ +10%, Δlatency ≤ +15%.
- (c) Direction for V1, given the overlap verdicts: accept [REC-001](../../research/architecture_research.md#rec-001) as a controlled-study framing, revise the modules, or a mix ([options](../../research/architecture_comparison.md#overall-assessment)).
- (d) Protocol: a validation split carved from the official RUOD train set (recommended 15%, fixed seed, official 4,200 test images untouched); pretrained COCO weights vs scratch (downloading needs approval); 3 seeds; epoch budget after G0.

**3. Risk:** [RISK-001](../../tracking/risks.md#risk-001) (novelty/overlap) is confirmed by evidence. Three of the four components have close equivalents in YOLO-CAB, which uses the same baseline and dataset. New risk candidates for the register: flash-attn is Linux-only while the host is Windows; RUOD has no official validation split; YOLO-CAB's YOLOv13n numbers contradict the review's YOLOv8 RUOD numbers.

**4. Could not verify:**
1. The YOLOv13 and YOLO-CAB local PDFs were not read; content comes from the arXiv/MDPI HTML, so there are no page numbers for them.
2. The arXiv version of the local YOLOv13 PDF.
3. YOLO-CAB Tables 1, 2, 4 and 6 (images).
4. YOLO-CAB Eq. 5 and Eq. 7 forms, α, γ, β and τ, the R_wiou and class-weight formulas, and which split was reported.
5. The CALSK insertion layers and the SBAM kernel sizes.
6. The YOLOv13 hyperedge count for n (4 vs 8) and the loss implementation.
7. The YOLOv13n channel counts and sizes (derived, not measured).
8. The suspected FuseModule mismatch.
9. Whether YOLOv13 runs on Windows without flash-attn.
10. The LSKNet mechanism and WIoU formula (abstract level only).
11. Search leads S4–S7 (not read).
12. DOI resolution not separately tested.
13. Whether YOLO-CAB used pretrained weights.
14. RUOD seed variance for YOLOv13n.

**5. Date note:** Research used the system date 2026-12-16. [MSG-001](../broadcast.md#msg-001) is stamped 2026-12-17 IST. Please reconcile the date convention in the logs.
Status: OPEN (logged by tracking 2026-12-16: ACT-019, ACT-021 to ACT-024; awaiting user DEC via orchestrator)
