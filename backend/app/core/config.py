from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "项目物资仓储与调拨平台"
    secret_key: str
    access_token_expire_hours: int = 8
    database_url: str | None = None
    frontend_origin: str = "http://localhost:3000"

    @property
    def sqlite_path(self) -> Path:
        backend_root = Path(__file__).resolve().parents[2]
        return backend_root / "data" / "app.db"

    @property
    def resolved_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        return f"sqlite:///{self.sqlite_path.as_posix()}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
