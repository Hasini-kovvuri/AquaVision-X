# Inbox — Development Agent

Messages addressed **to** the development agent. Append new messages at the bottom; never edit or delete earlier messages (only update the `Status:` line when a message is answered or closed). Read this inbox and [broadcast.md](../broadcast.md) at the start of every task (CLAUDE.md §3).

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

None yet.
