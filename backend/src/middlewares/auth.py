from src.models import User
from src.dependencies import TokenManagerDep
from src.database import get_db
from fastapi import Request, Depends, HTTPException
from sqlalchemy.orm import Session
from src.services import TokenGenerator
from sqlalchemy import select

async def authenticate_token(request: Request, tokenManager: TokenManagerDep, db: Session = Depends(get_db)):
    # Getting the auth header
    auth_header = request.headers.get("Authorization", None)

    if auth_header == None:
        auth_header = request.headers.get("authorization", None)

    
    if not auth_header:
        raise HTTPException(status_code=401, detail="Unauthorized access")

    # getting the token out of the header value
    token = auth_header.split(' ')[-1]

    if not token:
        raise HTTPException(status_code=401, detail="Unauthorized access")

    # Decoding the token
    payload = TokenGenerator.decode_token(token)

    if not payload:
        raise HTTPException(status_code=401, detail="Unauthorized access")

    # Checking whether the refresh token is available against this token or has been revoked
    refresh_token = await tokenManager.get_refresh_token(payload.get("id"))

    if not refresh_token:
        raise HTTPException(status_code=401, detail="Unauthorized access")
    
    user_query = (
        select(User)
        .where(User.id == payload["id"])
    )

    logged_in_user = db.scalar(user_query)

    if not logged_in_user:
        raise HTTPException(status_code=401, detail="Unauthorized access")

    return logged_in_user
    
