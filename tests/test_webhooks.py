from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.models import BusinessEffect, WebhookEvent

client = TestClient(app)

def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

def test_first_delivery_is_processed():
    response = client.post("/webhooks/payment", json={
        "event_id": "evt_test_1",
        "event_type": "payment.succeeded",
        "amount": 1250,
    })
    assert response.status_code == 200
    assert response.json()["status"] == "processed"

def test_repeated_delivery_does_not_duplicate_effect():
    payload = {
        "event_id": "evt_test_2",
        "event_type": "payment.succeeded",
        "amount": 1250,
    }
    first = client.post("/webhooks/payment", json=payload)
    second = client.post("/webhooks/payment", json=payload)

    assert first.json()["status"] == "processed"
    assert second.json()["status"] == "duplicate"

    with SessionLocal() as db:
        assert db.query(WebhookEvent).filter_by(event_id="evt_test_2").count() == 1
        assert db.query(BusinessEffect).filter_by(event_id="evt_test_2").count() == 1

def test_invalid_amount_is_rejected():
    response = client.post("/webhooks/payment", json={
        "event_id": "evt_bad",
        "event_type": "payment.succeeded",
        "amount": 0,
    })
    assert response.status_code == 422
