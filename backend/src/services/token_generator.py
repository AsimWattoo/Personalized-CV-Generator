from typing import Literal
from datetime import datetime, timedelta, timezone
import jwt
from jwt.exceptions import InvalidTokenError
from config import Config

ALGORIGHTM = "HS256"

type TokenType = Literal["access", "refresh"]

class TokenGenerator():
    
    @staticmethod
    def create_token(data: dict, type: TokenType = "access", expires_delta: timedelta | None = None) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + (
            expires_delta or timedelta(days=7)
        )
        to_encode.update({ "exp": expire, "type": type, "Subject": "professional.cv.generator" })

        return jwt.encode(to_encode, Config.JWT_SECRET, algorithm=ALGORIGHTM)

    @staticmethod
    def decode_token(token: str) -> dict:
        try:
            return jwt.decode(token, Config.JWT_SECRET, algorithms=ALGORIGHTM)
        except InvalidTokenError:
            return None