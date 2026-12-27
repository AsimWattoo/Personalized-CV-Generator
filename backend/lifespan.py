from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.services import get_redis

@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_client = await get_redis()
    await redis_client.ping()
    yield
    await redis_client.aclose()