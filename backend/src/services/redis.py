import redis.asyncio as redis 
from config import Config

redis_client = redis.from_url(Config.REDIS_URL, decode_responses=True)

async def get_redis() -> redis.Redis:
    return redis_client