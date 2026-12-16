# Verification of Prior AI-Generated Research

**Last updated:** 2026-12-16 · **Version:** 0.1 · **Change summary:** Initialised.

No AI-generated reports were supplied in Cycle 1. The only material provided was the four papers in `sources/papers/` and the official code. One project-level claim was checked:

| ID | Claim | Origin | Research Agent finding | Primary source checked | Verdict | Notes |
|---|---|---|---|---|---|---|
| <a id="ver-001"></a>VER-001 | "FEAPN: TOOD with ResNet-50 in MMDetection; YOLO-CAB: 7:2:1 split with a modified head" | [RISK-002](../tracking/risks.md#risk-002) text (Tracking) | FEAPN: ResNet-50 + TOOD head in MMDetection 3.3.0 (p.5–6, p.12). YOLO-CAB: 7:2:1 split; neck/head modified (FullPAD tunnels removed, DSC3k2 → C3k2, SBAM before the head) | FEAPN PDF; YOLO-CAB HTML §3.1, §4 | VERIFIED | — |
| <a id="ver-002"></a>VER-002 | "LBAM vs FEAPN DFAM (bidirectional SAM/SEM)" | [RISK-001](../tracking/risks.md#risk-001) text | DFAM = SAM (low→high, deformable) + SEM (high→low), bidirectional (p.9–11) | FEAPN PDF | VERIFIED | — |

## Unresolved Disagreements
None.

## Links
- **Depends on:** [risks.md](../tracking/risks.md), [literature_review.md](literature_review.md)
- **Used by:** Tracking (integrity audits)
