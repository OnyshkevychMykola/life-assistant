from pathlib import Path
from pydantic_settings import BaseSettings

# Resolve .env relative to the backend/ root, regardless of cwd
_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    openai_api_key: str
    database_url: str

    model_config = {"env_file": str(_ENV_FILE)}


settings = Settings()
