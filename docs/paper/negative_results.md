# Negative Results and Rejected Options — AquaVision-X

**Maintained by:** Tracking ([DEC-009](../tracking/decisions.md#dec-009)) · **Started:** 2026-12-17

Everything that failed or was rejected, and why. No experimental negative result exists yet (no training has run); entries so far are design-stage rejections, a superseded engineering rule and rejected data options.

| # | Date | What | Outcome | Why | Evidence |
|---|---|---|---|---|---|
| N-1 | 2026-12-16 | Original LACFM (PROJECT_DIRECTION §5.2: parallel DW 3/5/7 + input-conditioned branch weights) | Not implemented as written; replaced by LACFM-DC | **SUBSTANTIAL OVERLAP**: an SKNet-style selective-kernel unit; YOLO-CAB CALSK already adds DW 3/5/7 context to YOLOv13n on RUOD | [architecture_comparison.md](../research/architecture_comparison.md#lacfm), `li2019sknet`, `li2026yolocab` |
| N-2 | 2026-12-16 | LBAM (lightweight bidirectional alignment module) | **Dropped** | **REDUNDANT WITH BASELINE**: YOLOv13n's neck is already bidirectional with gated cross-level distribution (FullPAD) | [architecture_comparison.md](../research/architecture_comparison.md#lbam), [APR-007](../tracking/approvals.md#apr-007) |
| N-3 | 2026-12-16 | Boundary-Preserving Attention | Not implemented as written; replaced by DC-EP | **SUBSTANTIAL OVERLAP** with YOLO-CAB SBAM | [architecture_comparison.md](../research/architecture_comparison.md#bpa) |
| N-4 | 2026-12-16 | Category-aware localization loss | Kept only as **labelled replication** (CABW, V3) | **SUBSTANTIAL OVERLAP** with YOLO-CAB MCAWIoU | [architecture_comparison.md](../research/architecture_comparison.md#loss), [REC-005](../research/architecture_research.md#rec-005) |
| N-5 | 2026-12-16 | LACFM "Frequency" (FFT) branch | Excluded | ONNX constraint: no FFT | [DEC-004](../tracking/decisions.md#dec-004) |
| N-6 | 2026-12-16 | Option A (controlled replication) for V1–V2 | Not taken; option C adopted | DEC-003 rule: no verified MATCH for option C (closest UADet PARTIAL). Conditional: reverts to A if an unread lead matches | [APR-007](../tracking/approvals.md#apr-007), [novelty_option_c.md](../research/novelty_option_c.md#verdict), [RISK-007](../tracking/risks.md#risk-007) |
| N-7 | 2026-12-16 | REC-001 (LACFM-v1), TGT-V1 v0.1, RQ-002, H-001 | Superseded | Re-specified for option C; never approved or frozen | [traceability.md](../tracking/traceability.md) |
| N-8 | 2026-12-17 | COCO→nc = 10 remap rule "all except the 6 `cv3.*.2` keys" | **Superseded** (BUG-001) | Detect's cls-branch width c3 = max(ch[0], min(nc,100)) depends on nc, so 51 tensors mismatch; replaced by DEC-005 | [BUG-001](../comms/inbox/development.md#bug-001), [TR-001](../test_reports/TR-001.md), [DEC-005](../tracking/decisions.md#dec-005), [TR-002](../test_reports/TR-002.md) |
| N-9 | 2026-12-17 | `008431.jpg` option B: exclude the image | Rejected | Would change the frozen split | [DEC-006](../tracking/decisions.md#dec-006) |
| N-10 | 2026-12-17 | `008431.jpg` option C: `--allow-size-mismatch` | Rejected | Would accept a mislabelled image | [DEC-006](../tracking/decisions.md#dec-006) |
| N-11 | 2026-12-17 | Raspberry Pi deployment and demo app | Out of scope for now | User scope decision; ONNX rule kept | [DEC-007](../tracking/decisions.md#dec-007) |

Experimental negative results (targets missed, Loop B outcomes) will be added from TRs when the external runs return.

## Links
- Depends on: [architecture_comparison.md](../research/architecture_comparison.md), [novelty_option_c.md](../research/novelty_option_c.md), [decisions.md](../tracking/decisions.md), [approvals.md](../tracking/approvals.md), [loops.md](../tracking/loops.md), [TR-001](../test_reports/TR-001.md), [TR-002](../test_reports/TR-002.md)
- Used by: [paper_ledger.md](paper_ledger.md#limitations), the future `draft.md`
