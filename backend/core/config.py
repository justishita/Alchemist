import os
import secrets
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "ai_sde_db")
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "") # Optional for higher rate limits

    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
