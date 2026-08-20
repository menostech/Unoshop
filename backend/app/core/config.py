from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    admin_api_token: str = "dev-admin-token"
    database_url: str = "sqlite:///./unoshop.db"
    storage_dir: Path = Path("storage")
    max_model_size_mb: int = 100
    max_material_size_mb: int = 10