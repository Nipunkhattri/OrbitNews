"""
config.py — Application settings loaded from .env
Uses pydantic-settings for type-safe env var loading.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ───────────────────────────────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./samachar.db"

    # ── AI APIs ───────────────────────────────────────────────────────────────
    openai_api_key: str = ""
    google_api_key: str = ""
    tavily_api_key: str = ""

    # ── Cloudinary (image hosting) ────────────────────────────────────────────
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    # ── Social APIs ─────────────────────────────────────────────────────────────
    twitter_bearer_token: str = ""   # Twitter/X API v2 Bearer Token (optional)

    # ── Scheduler ─────────────────────────────────────────────────────────────
    pipeline_interval_minutes: int = 600

    # ── CORS ──────────────────────────────────────────────────────────────────
    # Comma-separated list of allowed origins. Use "*" in development to allow
    # requests from Android/iOS emulators and Expo Go on physical devices.
    allowed_origins: str = "*"

    @property
    def allowed_origins_list(self) -> list[str]:
        raw = [o.strip() for o in self.allowed_origins.split(",")]
        return raw


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance — call this everywhere instead of creating new Settings()."""
    return Settings()


settings = get_settings()
