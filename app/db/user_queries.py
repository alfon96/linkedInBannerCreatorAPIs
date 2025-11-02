from sqlalchemy.future import select
from sqlalchemy import insert, update, delete
from sqlalchemy.exc import IntegrityError
from app.db.models import UserDB
from app.schema.user import UserUpdate, UserIn, UserUpdate, UserCreateResponse
from fastapi import status, HTTPException


async def get_user_by_email(db, email: str) -> UserDB:
    result = await db.execute(select(UserDB).where(UserDB.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db, user_id: int) -> UserDB:
    result = await db.execute(select(UserDB).where(UserDB.id == user_id))
    return result.scalar_one_or_none()


async def signup(db, new_user: UserDB) -> UserCreateResponse:
    try:
        stmt = insert(UserDB).values(**new_user.model_dump()).returning(UserDB.id)
        result = await db.execute(stmt)
        await db.flush()
        await db.commit()
        return UserCreateResponse(user_id=result.scalar())
    except IntegrityError as e:
        await db.rollback()
        if "unique constraint" in str(e.orig).lower():
            raise Exception("Email or username already exists")
        raise e


async def signin(db, user: UserIn) -> UserDB:
    try:
        result = await db.execute(
            select(UserDB).where(
                UserDB.email == user.email and UserDB.password == user.password
            )
        )
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User does not exists.",
            )

        return user
    except Exception as e:
        raise e


async def update_user(db, user: UserUpdate):
    try:
        values = user.model_dump(exclude_unset=True, exclude={"id"})
        await db.execute(update(UserDB).where(UserDB.id == user.id).values(**values))
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise e


async def delete_user(db, user_id: int):
    try:
        await db.execute(delete(UserDB).where(UserDB.id == user_id))
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise e
