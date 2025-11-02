from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str


class PayloadData(BaseModel):
    user_id: int


class TokenPayload(PayloadData):
    exp: float
