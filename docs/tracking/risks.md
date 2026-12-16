# Risk Register (RISK-###)

| ID | Title | Severity | Status |
|---|---|---|---|
| [RISK-001](#risk-001) | Novelty overlap | High | OPEN — overlap verified by Research (2026-12-16); user decision pending (keep as replication / revise / mix) |
| [RISK-002](#risk-002) | Baseline comparability | Medium | OPEN |
| [RISK-003](#risk-003) | Local compute | Unknown | OPEN — verify at G0; scope fixed by [DEC-002](decisions.md#dec-002) |
| [RISK-004](#risk-004) | YOLOv13 code stability | Unknown | OPEN — verify at G0 |
| [RISK-005](#risk-005) | No cross-dataset evaluation | Accepted | ACCEPTED — consequence of [DEC-001](decisions.md#dec-001) |

<a id="risk-001"></a>
### RISK-001 Novelty overlap (High)
The proposed modules closely resemble published work: LACFM vs YOLO-CAB CALSK and FEAPN AFRM; LBAM vs FEAPN DFAM (bidirectional SAM/SEM); Boundary-Preserving Attention vs YOLO-CAB SBAM; category-aware loss vs YOLO-CAB MCAWIoU.
*Status (as seeded, 2026-12-17 stamp): pending Research verification. Mitigation: gate G2.5 before each module.*

**Update 2026-12-16 (Research Stage 1, Cycle 1; [MSG-003](../comms/inbox/tracking.md#msg-003), [THR-002](../comms/threads/THR-002.md)).** Research has verified the overlap against primary sources. Evidence (verdicts from [architecture_comparison.md](../research/architecture_comparison.md)):

| Module | Verdict | One-line reason (Research) |
|---|---|---|
| LACFM | [SUBSTANTIAL OVERLAP](../research/architecture_comparison.md#lacfm) | As specified it is an SKNet-style selective-kernel unit; YOLO-CAB's CALSK already adds multi-scale DW 3/5/7 context to YOLOv13n on RUOD, and the baseline already has 7×7 DW kernels and HyperACE global context. |
| LBAM | [REDUNDANT WITH BASELINE](../research/architecture_comparison.md#lbam) | The YOLOv13n neck is already bidirectional with learnable-gated cross-level distribution (FullPAD tunnels); the LBAM spec adds no mechanism the baseline lacks. |
| Boundary-Preserving Attention | [SUBSTANTIAL OVERLAP](../research/architecture_comparison.md#bpa) | The spec (learned conv branch → spatial attention map → combine with semantics before the head, no edge supervision) matches YOLO-CAB's SBAM. |
| Category-aware localization loss | [SUBSTANTIAL OVERLAP](../research/architecture_comparison.md#loss) | Same purpose as YOLO-CAB's MCAWIoU: per-class difficulty → bounded weight on the IoU loss, training-only. |

Related verification: [VER-002](../research/ai_research_verification.md#ver-002) (FEAPN DFAM is bidirectional SAM/SEM) VERIFIED. Some YOLO-CAB details (equation forms, table values, insertion layers) remain unverified ([could-not-verify](../research/architecture_comparison.md#could-not-verify)).

*Current status: OPEN, severity High. Overlap verified by Research; **user decision pending** on the response — (a) keep the modules as a controlled replication study, (b) revise the modules, or (c) a mix ([options](../research/architecture_comparison.md#overall-assessment)). No DEC logged. Not resolved. Mitigation unchanged: gate G2.5 before each module; [REC-001](../research/architecture_research.md#rec-001) must not be described as novel.*

<a id="risk-002"></a>
### RISK-002 Baseline comparability (Medium)
Published RUOD numbers use different splits and frameworks (FEAPN: TOOD with ResNet-50 in MMDetection; YOLO-CAB: 7:2:1 split with a modified head), so they are not directly comparable to our results.

<a id="risk-003"></a>
### RISK-003 Local compute (Unknown)
Training time and feasible batch size depend on hardware found at G0.
*Related decision: [DEC-002](decisions.md#dec-002) — all training and testing run locally on this PC, so no cloud fallback is in scope. Hardware: to be verified at G0 ([tech_inventory.md](tech_inventory.md)).*

<a id="risk-004"></a>
### RISK-004 YOLOv13 code stability (Unknown)
Repository maturity, license and dependency versions are to be verified at G0.

<a id="risk-005"></a>
### RISK-005 No cross-dataset evaluation (Accepted)
No cross-dataset evaluation — generalization beyond RUOD cannot be claimed.
*Cause: [DEC-001](decisions.md#dec-001) (2026-12-17). Mitigation: state this limitation in every report and the final write-up; avoid generalization claims. Tracking checks for generalization claims in every integrity audit.*

## Links

- Depends on: [tracking agent §6](../../.claude/agents/tracking.md), [decisions.md](decisions.md), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Depends on (RISK-001 evidence): [architecture_comparison.md](../research/architecture_comparison.md), [MSG-003](../comms/inbox/tracking.md#msg-003)
- Used by: [status.md](status.md), [weekly/](weekly/README.md), [reports/](reports/README.md), [MSG-001](../comms/broadcast.md#msg-001), [traceability.md](traceability.md)
