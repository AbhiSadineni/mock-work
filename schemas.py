from pydantic import BaseModel, Field


class BusinessRulePayload(BaseModel):
    instance: str
    user: str
    password: str
    webhook_url: str
    payload: dict[str, str]

class ServiceNowRegistrationDocument(BusinessRulePayload):
    uuid: str = Field(..., description="Unique identifier for the registration")

class WebhookUpdate(BaseModel):
    instance_id: str
    table: str
    sys_id: str
    number: str
    state: str
    short_description: str
    updated_by: str
    updated_on: str
    operation: str