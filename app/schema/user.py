from pydantic import BaseModel, EmailStr
from typing import Optional


class UserModel(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserCreateResponse(BaseModel):
    user_id: int


class UserIn(BaseModel):
    email: EmailStr
    password: str


class UserDataUpdate(BaseModel):
    username: Optional[str] = None


class UserUpdate(UserDataUpdate):
    id: int
    email: Optional[EmailStr] = None
    password: Optional[str] = None


class UserUpdateEmail(BaseModel):
    email: EmailStr
    password: str


class UserUpdatePassword(BaseModel):
    old_password: str
    new_password: str
