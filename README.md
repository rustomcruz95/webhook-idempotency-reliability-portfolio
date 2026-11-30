# Webhook Idempotency & Duplicate Event Protection

A portfolio project demonstrating how to make webhook processing safer when providers retry events or deliver the same event more than once.

> This is a demonstrator project, not evidence of a production incident. Customize it, run the tests, and describe only work you personally completed.

## Problem

Webhook providers commonly retry delivery when they do not receive a timely success response. Without duplicate protection, the same event may be processed twice, potentially creating duplicate orders, payments, or database records.

## Solution

- Require a stable provider event ID.
- Store each event ID with a database-level unique constraint.
- Use a transaction to record and process the event atomically.
- Return `duplicate` for already-seen events rather than processing them again.
- Test repeated delivery and concurrent requests.

## Architecture

```mermaid
flowchart TD
  A[Webhook provider] --> B[FastAPI endpoint]
  B --> C{Event ID already processed?}
  C -->|Yes| D[Return duplicate response]
  C -->|No| E[Insert event with unique constraint]
  E --> F[Apply business effect]
  F --> G[Commit transaction]
  G --> H[Return accepted]
```

## Run locally

```bash
python -m venv .venv
# Activate the virtual environment
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Example request

```bash
curl -X POST http://127.0.0.1:8000/webhooks/payment   -H "Content-Type: application/json"   -d '{"event_id":"evt_10001","event_type":"payment.succeeded","amount":1250}'
```

Send the same request again. The first response is `processed`; the second is `duplicate`. The demo stores a single business-effect record for that event.

## Tests

```bash
pytest -q
```

## Production considerations

This sample uses SQLite for a simple local demonstration. For production, use PostgreSQL or another transactional database, verify provider signatures, define idempotency retention policies, use an outbox pattern for external side effects, add observability, and design safe recovery for partial failures. A unique event ID alone does not make non-transactional external side effects exactly-once.

## Stack

Python · FastAPI · SQLAlchemy · SQLite · Pytest
