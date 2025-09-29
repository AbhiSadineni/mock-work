import logging
import uuid
from fastapi import FastAPI, HTTPException, Depends, Request
from servicenow.servicenow import ServiceNow
from typing import Any
from db import lifespan
from schemas import BusinessRulePayload, ServiceNowRegistrationDocument
from logger import get_logger

def get_app_logger() -> logging.Logger:
    return get_logger("customwebhook.api")

async def get_db(request: Request) -> Any:
    return request.app.state.db

app = FastAPI(lifespan=lifespan)

@app.get("/servicenow_registration/{uuid}", response_model=ServiceNowRegistrationDocument)
async def get_servicenow_registration(
    uuid: str,
    logger: logging.Logger = Depends(get_app_logger),
    db: Any = Depends(get_db)
) -> ServiceNowRegistrationDocument:
    try:
        doc = await db["servicenow_registrations"].find_one({"uuid": uuid})
        if not doc:
            logger.warning(f"No ServiceNow registration found for uuid: {uuid}")
            raise HTTPException(status_code=404, detail="Document not found")
        doc.pop("_id", None)  # Remove MongoDB internal id if added by mongodb 
        return ServiceNowRegistrationDocument(**doc)
    except Exception as e:
        logger.error(f"Error fetching ServiceNow registration: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/register_servicenow")
async def register_servicenow(
    data: BusinessRulePayload,
    logger: logging.Logger = Depends(get_app_logger),
    db: Any = Depends(get_db)
) -> dict[str, str]:
    try:
        sn = ServiceNow(
            data.instance,
            data.user,
            data.password,
            data.webhook_url,
            data.payload
        )
        result = await sn.create_business_rule()
        record_uuid = str(uuid.uuid4())
        document = data.model_dump()
        document["uuid"] = record_uuid
        validated_doc = ServiceNowRegistrationDocument(**document)
        await db["servicenow_registrations"].insert_one(validated_doc.model_dump())
        logger.info(f"Registered ServiceNow business rule : {str(result)}")
        return {"status": "success", "uuid": record_uuid}
    except Exception as e:
        logger.error(f"Error registering ServiceNow business rule: {e}")
        raise HTTPException(status_code=500, detail=str(e))