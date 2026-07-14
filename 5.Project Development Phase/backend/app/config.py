from pydantic_settings import BaseSettings
from pydantic import field_validator
from functools import lru_cache
import secrets


class Settings(BaseSettings):
    PROJECT_NAME: str = "FinRelief AI"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "AI Powered Debt Relief & Financial Recovery Platform"

    DATABASE_URL: str = "sqlite:///./finrelief.db"

    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"

    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    FIRST_SUPERUSER_EMAIL: str = ""
    FIRST_SUPERUSER_PASSWORD: str = ""

    ENVIRONMENT: str = "development"

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if not v:
            return secrets.token_hex(32)
        return v

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
