from functools import lru_cache

from app.core.config.environment import Environment
from app.core.config.settings import Settings


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

__all__ = [
    "Environment",
    "Settings",
    "get_settings",
    "settings",
]
