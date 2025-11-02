from sqlalchemy.future import select
from sqlalchemy import insert, update, delete
from sqlalchemy.exc import IntegrityError
from app.db.models import BannerDB
from app.schema.banner import BannerModel
from fastapi import status, HTTPException


async def create_banner(db, banner: BannerModel):
    try:
        values = banner.model_dump(exclude_unset=True, exclude={"id"})
        stmt = insert(BannerDB).values(**values).returning(BannerDB)
        result = await db.execute(stmt)
        await db.commit()
        return result.scalar_one()
    except Exception as e:
        await db.rollback()
        raise e


async def read_banners(db, user_id: int) -> list[BannerModel]:
    try:
        result = await db.execute(select(BannerDB).where(BannerDB.user_id == user_id))
        banners: list[BannerDB] = result.scalars().all()

        if len(banners) == 0:
            return []
        return [BannerModel.model_validate(x) for x in banners]

    except Exception as e:
        raise e


async def delete_banner(db, banner_id: int):
    try:
        await db.execute(delete(BannerDB).where(BannerDB.id == banner_id))
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise e
