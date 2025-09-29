from fastapi import FastAPI, Request, HTTPException
from pydantic import ValidationError
from schemas import WebhookUpdate
from agent.agent import invoke_agent
app = FastAPI()

@app.post("/servicenow")
async def servicenow_webhook(request: Request):
    data = await request.json()
    try:
        validated = WebhookUpdate(**data)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.errors())
    print("Received update:", validated.model_dump())
    print("......")
    print(invoke_agent(validated.short_description)) # type: ignore
    return {"status": "ok"}