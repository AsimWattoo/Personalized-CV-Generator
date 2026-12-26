from redis.asyncio import Redis
from typing import Annotated
from fastapi import Request, Depends
from src.services import TokenManager

def get_redis(request: Request) -> Redis:
    return request.app.state.redis

def get_token_manager(redis: Annotated[Redis, Depends(get_redis)]) -> TokenManager:
    return TokenManager(redis)

TokenManagerDep = Annotated[TokenManager, Depends(get_token_manager)]