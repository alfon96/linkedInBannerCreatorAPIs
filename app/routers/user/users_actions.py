from fastapi import APIRouter, Depends, HTTPException, status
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
from fastapi import FastAPI, UploadFile, File
from pathlib import Path
import os
from app.db.models import UserDB
from app.routers.user.users_account import get_current_user
import uuid
from pathlib import Path
from app.db.setup import get_db
from app.schema.banner import BannerModel
from app.db.banner_queries import create_banner, read_banners
from fastapi.responses import FileResponse
from app.utils.images import file_hash

users_actions_router = APIRouter(prefix="/users", tags=["Signed Users Actions"])

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "app/uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def unique_filename(user_id: int, original_name: str) -> str:
    ext = Path(original_name).suffix
    return f"{user_id}_{uuid.uuid4().hex}{ext}"


@users_actions_router.post("/upload")
async def upload_file(
    db=Depends(get_db),
    file: UploadFile = File(...),
    current_user: UserDB = Depends(get_current_user),
):
    try:
        hashed_file = await file_hash(file)
        banners: list[BannerModel] = await read_banners(db=db, user_id=current_user.id)

        if len(banners) > 0:
            for banner in banners:
                if banner.image_hash == hashed_file:
                    raise HTTPException(
                        status_code=status.HTTP_302_FOUND,
                        detail="File is already present.",
                    )

        filename: str = unique_filename(
            user_id=current_user.id,
            original_name=file.filename,
        )
        file_path = UPLOAD_DIR / filename

        with open(file_path, "wb") as f:
            f.write(await file.read())

        await create_banner(
            db=db,
            banner=BannerModel(
                image_url=filename,
                user_id=current_user.id,
                image_hash=hashed_file,
            ),
        )

        return {"success": True}
    except Exception as e:
        raise e


@users_actions_router.get("/banners")
async def get_banners(
    db=Depends(get_db), current_user: UserDB = Depends(get_current_user)
):
    try:
        banners: list[BannerModel] = await read_banners(db=db, user_id=current_user.id)
        return banners
    except Exception as e:
        raise e


@users_actions_router.get("/banners/{filename}")
async def get_banner_file(
    filename: str, current_user: UserDB = Depends(get_current_user)
):
    try:
        if not filename.startswith(str(current_user.id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="File not found"
            )

        file_path = UPLOAD_DIR / filename
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="File not found"
            )

        return FileResponse(file_path, media_type="image/png")
    except Exception as e:
        raise e
