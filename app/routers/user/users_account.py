from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasic
from app.utils.credentials import hash_plain_password, check_passwords
from app.db.setup import get_db
from app.db.user_queries import get_user_by_id, update_user, delete_user
from app.schema.user import (
    UserUpdate,
    UserDataUpdate,
    UserUpdateEmail,
    UserUpdatePassword,
)
from app.db.models import UserDB
from app.utils.tokens import decode_token
from app.schema.token import TokenPayload
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/signin")

users_account_router = APIRouter(prefix="/users", tags=["Signed In Users"])
security = HTTPBasic()


async def get_token_payload(
    token: str = Depends(oauth2_scheme),
) -> TokenPayload:
    try:
        return await decode_token(token)  # May throw
    except Exception as e:
        raise e


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db=Depends(get_db),
) -> UserDB:
    try:
        payload = await decode_token(token)  # May throw
        return await get_user_by_id(db, payload.user_id)
    except Exception as e:
        raise e


@users_account_router.patch("/")
async def update_current_user(
    user_data: UserDataUpdate,
    token_payload: TokenPayload = Depends(get_token_payload),
    db=Depends(get_db),
) -> dict:
    try:
        await update_user(
            db=db, user=UserUpdate(id=token_payload.user_id, **user_data.model_dump())
        )
        return {"success": True}
    except Exception as e:
        raise e


@users_account_router.delete("/")
async def delete_current_user(
    password: str,
    user_in_db: UserDB = Depends(get_current_user),
    db=Depends(get_db),
) -> dict:
    try:
        check_passwords(password, user_in_db.password)  # May throw
        await delete_user(db=db, user_id=user_in_db.user_id)
        return {"success": True}
    except Exception as e:
        raise e


@users_account_router.patch("/password")
async def update_password(
    update_data: UserUpdatePassword,
    user_in_db: UserDB = Depends(get_current_user),
    db=Depends(get_db),
):
    try:
        if update_data.old_password == update_data.new_password:
            raise HTTPException(
                status_code=status.HTTP_412_PRECONDITION_FAILED,
                detail="Passwords must be differents.",
            )

        check_passwords(update_data.old_password, user_in_db.password)  # May throw

        await update_user(
            db=db,
            user=UserUpdate(
                id=user_in_db.id,
                password=hash_plain_password(update_data.new_password),
            ),
        )
        return {"success": True}
    except Exception as e:
        raise e


@users_account_router.patch("/email")
async def update_email(
    update_data: UserUpdateEmail,
    user_in_db: UserDB = Depends(get_current_user),
    db=Depends(get_db),
):
    try:
        if user_in_db.email == update_data.email:
            raise HTTPException(
                status_code=status.HTTP_412_PRECONDITION_FAILED,
                detail="Emails must be differents.",
            )
        check_passwords(update_email.password, user_in_db.password)  # May throw

        await update_user(
            db=db,
            user=UserUpdate(
                id=user_in_db.id,
                email=update_email.email,
            ),
        )
        return {"result": "ok"}
    except Exception as e:
        raise e
