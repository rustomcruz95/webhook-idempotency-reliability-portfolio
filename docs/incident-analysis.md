# Example engineering review: duplicate webhook delivery

## Scenario

A payment provider retries webhook delivery after a timeout. The application receives the same event more than once.

## Risk

If the handler blindly applies every delivery, it may create duplicate business records or trigger duplicate downstream actions.

## Root cause addressed in this demonstrator

The handler needs a stable event identifier and a durable uniqueness guarantee. An in-memory check is insufficient because it can fail across multiple workers or restarts.

## Mitigation

1. Validate the provider event identifier.
2. Enforce uniqueness at the database layer.
3. Record the event and the local business effect in one transaction.
4. Return a duplicate response when the event has already been recorded.
5. Add tests for repeated delivery and database constraints.

## Further production controls

- Verify webhook signatures before processing.
- Use provider-specific event ordering and retry semantics.
- Use an outbox or durable queue for external side effects.
- Add structured logs, metrics, alerts, and reconciliation jobs.
- Define retention and replay policies.
