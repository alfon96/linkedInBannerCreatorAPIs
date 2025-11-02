import hashlib
from fastapi import UploadFile


async def file_hash(file: UploadFile) -> str:
    try:
        hasher = hashlib.sha256()
        while chunk := await file.read(8192):
            hasher.update(chunk)
        await file.seek(0)
        return hasher.hexdigest()
    except Exception as e:
        raise e
