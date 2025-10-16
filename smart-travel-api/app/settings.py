# app/settings.py
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    env: str = Field("dev", description="Environment: dev / prod")
    allowed_origins: str = Field("*", description="CORS origins, comma separated")
    redis_url: str | None = Field(default=None, description="Redis URL, e.g. redis://localhost:6379/0")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
