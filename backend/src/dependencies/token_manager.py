from redis.asyncio import Redis
from typing import Annotated
from fastapi import Depends
from src.services import TokenManager, get_redis

def get_token_manager(redis: Annotated[Redis, Depends(get_redis)]) -> TokenManager:
    return TokenManager(redis)

TokenManagerDep = Annotated[TokenManager, Depends(get_token_manager)]