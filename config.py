
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    DATA_DIR: str = os.getenv("DATA_DIR", "data")
    EMBEDDINGS_DIR: str = os.getenv("EMBEDDINGS_DIR", "data/embeddings")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    API_SECRET: str | None = os.getenv("API_SECRET")

settings = Settings()

# Ensure directories exist
Path(settings.DATA_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.EMBEDDINGS_DIR).mkdir(parents=True, exist_ok=True)
