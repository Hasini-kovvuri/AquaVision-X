# Risk Register (RISK-###)

| ID | Title | Severity | Status |
|---|---|---|---|
| [RISK-001](#risk-001) | Novelty overlap | High | OPEN — pending Research verification |
| [RISK-002](#risk-002) | Baseline comparability | Medium | OPEN |
| [RISK-003](#risk-003) | Local compute | Unknown | OPEN — verify at G0; scope fixed by [DEC-002](decisions.md#dec-002) |
| [RISK-004](#risk-004) | YOLOv13 code stability | Unknown | OPEN — verify at G0 |
| [RISK-005](#risk-005) | No cross-dataset evaluation | Accepted | ACCEPTED — consequence of [DEC-001](decisions.md#dec-001) |

<a id="risk-001"></a>
### RISK-001 Novelty overlap (High)
The proposed modules closely resemble published work: LACFM vs YOLO-CAB CALSK and FEAPN AFRM; LBAM vs FEAPN DFAM (bidirectional SAM/SEM); Boundary-Preserving Attention vs YOLO-CAB SBAM; category-aware loss vs YOLO-CAB MCAWIoU.
*Status: pending Research verification. Mitigation: gate G2.5 before each module.*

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
- Used by: [status.md](status.md), [weekly/](weekly/README.md), [reports/](reports/README.md), [MSG-001](../comms/broadcast.md#msg-001)
