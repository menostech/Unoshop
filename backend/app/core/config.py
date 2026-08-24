from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    admin_api_token: str = "dev-admin-token"
    jwt_secret: str = "dev-jwt-secret-change-me"
    database_url: str = "sqlite:///./unoshop.db"
    storage_dir: Path = Path("storage")
    max_model_size_mb: int = 100
    max_material_size_mb: int = 10
    cors_origins: list[str] = ["http://localhost:3000"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


settings = Settings()