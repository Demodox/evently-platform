
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str

    secret_key: str

    access_token_expire_minutes: int = Field(default=60, gt=0)

    frontend_origin: str = "http://localhost:5173"

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("SECRET_KEY must contain at least 32 characters")

        weak_values = {
            "secret",
            "changeme",
            "your-secret-key",
            "change-me",
        }

        if value.strip().lower() in weak_values:
            raise ValueError("SECRET_KEY must not use a placeholder value")

        return value

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
