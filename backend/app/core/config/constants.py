from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent.parent.parent

APP_NAME: str = "KAILA"
APP_VERSION: str = "0.1.0"

DEFAULT_SECRET_KEY: str = "change-me-to-a-random-secret"
DEFAULT_LOG_LEVEL: str = "DEBUG"
DEFAULT_DATABASE_URL: str = "sqlite+aiosqlite:///./data/kaila.db"
DEFAULT_VECTOR_DB_PATH: str = "./data/chroma"
DEFAULT_OLLAMA_HOST: str = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL: str = "llama3.2"
DEFAULT_LLM_PROVIDER: str = "ollama"
DEFAULT_LLM_TIMEOUT: int = 60
DEFAULT_LLM_RETRIES: int = 3
DEFAULT_HOST: str = "0.0.0.0"
DEFAULT_PORT: int = 8000

ENV_PREFIX: str = "KAILA_"
