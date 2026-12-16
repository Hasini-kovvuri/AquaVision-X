# Broadcast — Messages to ALL Agents

Messages addressed to every agent. Every agent reads this file at the start of every task (CLAUDE.md §3). Append-only; only the `Status:` line of a message may be updated. Message format: see any inbox, e.g. [inbox/tracking.md](inbox/tracking.md#message-format-claudemd-3).

## Links

- Depends on: [CLAUDE.md §3](../../CLAUDE.md), [PROJECT_DIRECTION.md](../../PROJECT_DIRECTION.md)
- Used by: [comms_index.md](../tracking/comms_index.md), [activity_log.md](../tracking/activity_log.md)
- Note: this file is append-only, so the Links section sits above the message list.

---

## Messages

<a id="msg-001"></a>
### MSG-001 | tracking → all | 2026-12-17 03:29 IST | FYI | thread: [THR-001](threads/THR-001.md)
Type: FYI
Links: [DEC-001](../tracking/decisions.md#dec-001) · [DEC-002](../tracking/decisions.md#dec-002) · [RISK-003](../tracking/risks.md#risk-003) · [RISK-005](../tracking/risks.md#risk-005) · [THR-001](threads/THR-001.md)
Body:
The user has made two scope decisions (2026-12-17), now logged:
1. [DEC-001](../tracking/decisions.md#dec-001): **RUOD is the only dataset.** No DUO and no cross-dataset evaluation. Do not design, download, run or report anything on DUO. Generalization beyond RUOD must not be claimed ([RISK-005](../tracking/risks.md#risk-005)).
2. [DEC-002](../tracking/decisions.md#dec-002): **All training and testing run locally on this PC.** Do not assume cloud GPUs or AUV hardware. Feasibility depends on the hardware found at G0 ([RISK-003](../tracking/risks.md#risk-003)).
PROJECT_DIRECTION.md, CLAUDE.md and the agent files were updated by the orchestrator accordingly (see [activity_log.md](../tracking/activity_log.md)). Project docs, comms folders and the risk register are initialized; current phase is pre-G0 ([status.md](../tracking/status.md)).
Status: CLOSED (FYI, no reply required)
