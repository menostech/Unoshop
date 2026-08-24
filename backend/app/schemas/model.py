import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field


class ModelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = ""
    tags: list[str] = []


class ModelUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    tags: list[str] | None = None


class ModelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str
    tags: list[str]
    file_path: str
    original_filename: str
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def asset_url(self) -> str:
        return f"/api/assets/models/{self.id}"