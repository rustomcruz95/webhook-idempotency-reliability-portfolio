from pydantic import BaseModel, Field

class PaymentWebhook(BaseModel):
    event_id: str = Field(min_length=1, max_length=160)
    event_type: str = Field(min_length=1, max_length=120)
    amount: int = Field(gt=0)

class WebhookResult(BaseModel):
    event_id: str
    status: str
    message: str
