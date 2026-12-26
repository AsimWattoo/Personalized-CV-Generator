from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.services import get_redis
from src.dependencies import TokenManagerDep

async def lifespan(app: FastAPI):
    redis_client = await get_redis()
    redis_client.ping()
    app.state.redis = redis_client
    yield
    await redis_client.aclose()