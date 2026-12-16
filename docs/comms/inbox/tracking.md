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
