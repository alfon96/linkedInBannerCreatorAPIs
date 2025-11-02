from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class BannerModel(BaseModel):
    user_id: int
    image_url: str
    created_at: datetime = Field(default_factory=datetime.now)
    image_hash: str

    model_config = ConfigDict(from_attributes=True)
