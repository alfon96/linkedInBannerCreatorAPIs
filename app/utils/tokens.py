from dotenv import load_dotenv
import os
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from datetime import datetime, timedelta, timezone
from typing import Any, Dict
from fastapi import HTTPException, status
from app.schema.token import Token, TokenPayload, PayloadData

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))


def encode_jwt(data: PayloadData, expires_delta: timedelta | None = None) -> str:
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    payload = data.model_dump() | {"exp": expire.timestamp()}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(payload: PayloadData) -> Token:
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = encode_jwt(data=payload, expires_delta=access_token_expires)
    return Token(access_token=access_token, token_type="bearer")


async def decode_token(token: str) -> TokenPayload:
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return TokenPayload(**decoded)
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
