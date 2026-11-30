from fastapi import Depends, FastAPI
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import BusinessEffect, WebhookEvent
from app.schemas import PaymentWebhook, WebhookResult

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Webhook Idempotency Demo", version="1.0.0")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/webhooks/payment", response_model=WebhookResult)
def receive_payment_webhook(payload: PaymentWebhook, db: Session = Depends(get_db)):
    existing = db.query(WebhookEvent).filter_by(event_id=payload.event_id).first()
    if existing:
        return WebhookResult(
            event_id=payload.event_id,
            status="duplicate",
            message="Event was already accepted; no second business effect was created.",
        )

    try:
        # The unique constraint is the final guard if two requests race.
        event = WebhookEvent(
            event_id=payload.event_id,
            event_type=payload.event_type,
            status="processed",
        )
        db.add(event)
        db.flush()

        # Demonstration of a business effect in the same DB transaction.
        db.add(BusinessEffect(
            event_id=payload.event_id,
            description=f"{payload.event_type} amount={payload.amount}",
        ))
        db.commit()
        return WebhookResult(
            event_id=payload.event_id,
            status="processed",
            message="Event accepted and business effect recorded.",
        )
    except IntegrityError:
        db.rollback()
        return WebhookResult(
            event_id=payload.event_id,
            status="duplicate",
            message="A concurrent request already recorded this event.",
        )
    except Exception:
        db.rollback()
        raise
