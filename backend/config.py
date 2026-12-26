from .variables import EnvVars
from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    DATABASE_URL = os.getenv(EnvVars.DatabaseUrl)
    JWT_SECRET = os.getenv(EnvVars.JwtSecret)
    ACCESS_TOKEN_EXPIRY_MINUTES = int(os.getenv(EnvVars.AccessTokenExpiryMinutes) or "30")
    REFRESH_TOKEN_EXPIRY_DAYS = int(os.getenv(EnvVars.RefreshTokenExpiryDays) or 7)
    REDIS_URL = os.getenv(EnvVars.RedisUrl)