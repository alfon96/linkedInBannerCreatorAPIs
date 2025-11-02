from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from app.db.setup import Base
from sqlalchemy.orm import relationship


class UserDB(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(250), unique=True, nullable=False)
    password = Column(String(255), nullable=False)

    banners = relationship(
        "BannerDB", back_populates="user", cascade="all, delete-orphan"
    )


class BannerDB(Base):
    __tablename__ = "banners"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    image_url = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    image_hash = Column(String(64), unique=True, nullable=False)

    user = relationship("UserDB", back_populates="banners")
