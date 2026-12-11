"""Configurações centrais da aplicação via variáveis de ambiente."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "SISIND API"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False

    secret_key: str = "dev-insecure-secret-key-change-before-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    database_url: str = "postgresql+asyncpg://sisind:sisind@localhost:5432/sisind"

    supabase_url: str = "https://zkjozhwmphvpcysfopps.supabase.co"
    supabase_anon_key: str = ""

    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
