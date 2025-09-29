import os
from dotenv import load_dotenv
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Any
from contextlib import asynccontextmanager

load_dotenv()

MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = int(os.getenv("MONGO_PORT", 27017))
MONGO_USERNAME = os.getenv("MONGO_USERNAME", "myuser")
MONGO_PASSWORD = os.getenv("MONGO_PASSWORD", "mypassword")
MONGO_DBNAME = os.getenv("MONGO_DBNAME", "testdb")

mongo_uri = (
    f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}"
    f"@{MONGO_HOST}:{MONGO_PORT}/{MONGO_DBNAME}?authSource=admin"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create client at startup
    client: AsyncIOMotorClient[Any] = AsyncIOMotorClient(mongo_uri)
    app.state.mongo_client = client
    app.state.db = client[MONGO_DBNAME]
    print("✅ MongoDB connected")
    yield
    # Cleanup at shutdown
    client.close()
    print("🛑 MongoDB connection closed")


