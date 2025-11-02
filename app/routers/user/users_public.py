from fastapi import APIRouter, Depends
from typing import Annotated
from app.utils.credentials import hash_plain_password, check_passwords
from app.db.setup import get_db
from app.db.user_queries import (
    signup,
    signin,
)
from app.schema.user import UserModel, UserIn, UserCreateResponse
from app.utils.tokens import create_access_token
from app.schema.token import Token, PayloadData
from fastapi.security import OAuth2PasswordRequestForm


users_public_router = APIRouter(prefix="/users", tags=["Unsigned Users"])


@users_public_router.post("/signup")
async def sign_up(username: str, email: str, password: str, db=Depends(get_db)):
    try:
        new_user = UserModel(
            username=username, email=email, password=hash_plain_password(password)
        )
        result: UserCreateResponse = await signup(new_user=new_user, db=db)

        return create_access_token(payload=PayloadData(user_id=result.user_id))
    except Exception as e:
        return {"error": str(e)}


@users_public_router.post("/signin")
async def sign_in(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db=Depends(get_db)
) -> Token:
    try:
        user = await signin(
            db=db,
            user=UserIn(
                email=form_data.username,
                password=hash_plain_password(form_data.password),
            ),
        )

        check_passwords(form_data.password, user.password)  # May throw

        return create_access_token(payload=PayloadData(user_id=user.id))
    except Exception as e:
        raise e
