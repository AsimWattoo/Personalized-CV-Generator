from config import Config
from models import User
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

    def generate_new_tokens(self, user: User) -> TokenResult:
        payload = { "sub": user.id, "email": user.email }
        refresh_token_expiry = timedelta(days=Config.REFRESH_TOKEN_EXPIRY_DAYS)
        access_token = TokenGenerator.create_token(payload, type="access", expires_delta=timedelta(minutes=Config.ACCESS_TOKEN_EXPIRY_MINUTES))
        refresh_token = TokenGenerator.create_token(payload, type="refresh", expires_delta=refresh_token_expiry)

        self.redis.setex(get_refresh_token_key(user.id), refresh_token_expiry, refresh_token)

        return TokenResult(access_token, refresh_token)

    def compare_refresh_token(self, user_id: int, refresh_token: str) -> bool:
        stored_token = self.get_refresh_token(user_id)
        return stored_token == refresh_token and refresh_token is not None

    def get_refresh_token(self, user_id: int):
        return self.redis.get(get_refresh_token_key(user_id))

    def revoke_refresh_token(self, user_id: int):
        self.redis.delete(get_refresh_token_key(user_id))

