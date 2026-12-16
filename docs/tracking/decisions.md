# Decision Log (DEC-###)

User decisions only. Issued and recorded by Tracking. A decision changes only through a later DEC that references it.

<a id="dec-001"></a>
### DEC-001 — Dataset scope: RUOD only

| Field | Value |
|---|---|
| Date | 2026-12-17 |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| Decision | Use **only the RUOD dataset**. No DUO. No cross-dataset evaluation. |
| Options considered | Not recorded (PROJECT_DIRECTION previously listed DUO as a secondary dataset for cross-dataset evaluation; the user removed it) |
| Evidence | Not applicable (scope decision) |
| Consequences | DUO removed from PROJECT_DIRECTION (§7, Week 10 of §14, §15 checklist) and agent files; G7 no longer requires DUO cross-dataset results. Generalization beyond RUOD cannot be claimed — accepted risk [RISK-005](risks.md#risk-005). |
| Status | ACTIVE |

<a id="dec-002"></a>
### DEC-002 — Execution: local PC only

| Field | Value |
|---|---|
| Date | 2026-12-17 |
| Decided by | User |
| Source | User instruction in chat (relayed by the orchestrator) |
| Decision | **All training and testing run locally on this PC.** |
| Options considered | Not recorded |
| Evidence | Not applicable (scope decision); hardware capability to be verified at G0 |
| Consequences | No cloud GPU or AUV hardware is assumed. Training time and batch size depend on local hardware — see [RISK-003](risks.md#risk-003). Hardware details to be recorded in [tech_inventory.md](tech_inventory.md). |
| Status | ACTIVE |

## Links

- Depends on: user instructions in chat (2026-12-17), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Used by: [CLAUDE.md](../../CLAUDE.md), [risks.md](risks.md), [approvals.md](approvals.md), [status.md](status.md), [activity_log.md](activity_log.md), [traceability.md](traceability.md), [tech_inventory.md](tech_inventory.md), [MSG-001](../comms/broadcast.md#msg-001), [THR-001](../comms/threads/THR-001.md)
