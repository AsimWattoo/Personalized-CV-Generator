from config import Config
from src.models import User
from .token_generator import TokenGenerator
from datetime import timedelta
from redis.asyncio import Redis

def get_refresh_token_key(user_id: int) -> str:
    return f"REFRESH_TOKEN:{user_id}"

class TokenResult:

    def __init__(self, access_token: str = "", refresh_token: str = ""):
        self.access_token = access_token
        self.refresh_token = refresh_token

    access_token: str
    refresh_token: str

class TokenManager():

    def __init__(self, redis: Redis):
        self.redis = redis

    async def generate_new_tokens(self, user: User) -> TokenResult:

        refresh_token_key = get_refresh_token_key(user.id)

        # Checking if the user already has a refresh_token
        existing_refresh_token = await self.redis.getex(refresh_token_key)

        payload = { "id": user.id, "email": user.email }
        refresh_token_expiry = timedelta(days=Config.REFRESH_TOKEN_EXPIRY_DAYS)
        access_token = TokenGenerator.create_token(payload, type="access", expires_delta=timedelta(minutes=Config.ACCESS_TOKEN_EXPIRY_MINUTES))
        refresh_token = existing_refresh_token or TokenGenerator.create_token(payload, type="refresh", expires_delta=refresh_token_expiry)

        if not existing_refresh_token:
            await self.redis.setex(refresh_token_key, refresh_token_expiry, refresh_token)

        return TokenResult(access_token, refresh_token)

    async def compare_refresh_token(self, user_id: int, refresh_token: str) -> bool:
        stored_token = await self.get_refresh_token(user_id)
        return stored_token == refresh_token and refresh_token is not None

    async def get_refresh_token(self, user_id: int):
        return await self.redis.get(get_refresh_token_key(user_id))

    async def revoke_refresh_token(self, user_id: int):
        await self.redis.delete(get_refresh_token_key(user_id))

