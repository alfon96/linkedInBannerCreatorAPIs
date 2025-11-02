import bcrypt
from fastapi import HTTPException, status


def hash_plain_password(plain_password: str) -> str:
    if not plain_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Password cannot be empty"
        )
    try:
        hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
        return hashed.decode("utf-8")  # store as string
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Password hashing failed: {e}",
        )


def check_passwords(plain_password: str, db_password: str) -> bool:
    if not plain_password or not db_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both plain and stored passwords must be provided",
        )
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), db_password.encode("utf-8")
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stored password hash is invalid or corrupted",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Password verification failed: {e}",
        )
