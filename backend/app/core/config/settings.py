from __future__ import annotations

from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.config.constants import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_DATABASE_URL,
    DEFAULT_HOST,
    DEFAULT_LLM_PROVIDER,
    DEFAULT_LLM_RETRIES,
    DEFAULT_LLM_TIMEOUT,
    DEFAULT_LOG_LEVEL,
    DEFAULT_OLLAMA_HOST,
    DEFAULT_OLLAMA_MODEL,
    DEFAULT_PORT,
    DEFAULT_SECRET_KEY,
    DEFAULT_VECTOR_DB_PATH,
    ENV_PREFIX,
    PROJECT_ROOT,
)
from app.core.config.environment import Environment, load_env_file

load_env_file()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix=ENV_PREFIX,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = APP_NAME
    app_version: str = APP_VERSION
    app_env: str = Environment.DEVELOPMENT.value
    debug: bool = True

    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    log_level: str = DEFAULT_LOG_LEVEL

    database_url: str = DEFAULT_DATABASE_URL
    ollama_host: str = DEFAULT_OLLAMA_HOST
    ollama_model: str = DEFAULT_OLLAMA_MODEL
    llm_provider: str = DEFAULT_LLM_PROVIDER
    llm_timeout: int = DEFAULT_LLM_TIMEOUT
    llm_retries: int = DEFAULT_LLM_RETRIES
    vector_db_path: str = DEFAULT_VECTOR_DB_PATH
    secret_key: str = DEFAULT_SECRET_KEY

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://localhost:1420",
    ]

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if not v or len(v) < 8:
            msg = "SECRET_KEY must be at least 8 characters"
            raise ValueError(msg)
        return v

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        if not 0 < v < 65536:
            msg = "PORT must be between 1 and 65535"
            raise ValueError(msg)
        return v

    @field_validator("app_env")
    @classmethod
    def validate_app_env(cls, v: str) -> str:
        normalized = v.strip().lower()
        valid_values = {e.value for e in Environment}
        if normalized not in valid_values:
            msg = f"APP_ENV must be one of {valid_values}, got '{v}'"
            raise ValueError(msg)
        return normalized

    @property
    def environment(self) -> Environment:
        return Environment(self.app_env)

    @property
    def is_development(self) -> bool:
        return self.environment.is_development

    @property
    def is_testing(self) -> bool:
        return self.environment.is_testing

    @property
    def is_production(self) -> bool:
        return self.environment.is_production

    @property
    def database_url_absolute(self) -> str:
        url = self.database_url
        if url.startswith("sqlite"):
            relative = url.replace("sqlite+aiosqlite:///", "").replace("sqlite:///", "")
            if relative.startswith("."):
                abs_path = PROJECT_ROOT / relative
                abs_path.parent.mkdir(parents=True, exist_ok=True)
                return url.replace(relative, str(abs_path.resolve()))
        return url

    @property
    def vector_db_path_absolute(self) -> str:
        p = Path(self.vector_db_path)
        if not p.is_absolute():
            p = PROJECT_ROOT / p
        p.mkdir(parents=True, exist_ok=True)
        return str(p.resolve())

    def model_post_init(self, _context: object) -> None:
        if self.is_production and not self.debug:
            validate_env = self.app_env
            if validate_env != "production":
                msg = "Production environment must have APP_ENV=production"
                raise RuntimeError(msg)
