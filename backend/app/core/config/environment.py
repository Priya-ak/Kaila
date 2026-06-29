from __future__ import annotations

import os
from enum import StrEnum
from pathlib import Path


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"

    @classmethod
    def from_env(cls) -> Environment:
        raw = os.getenv("KAILA_ENV", "development").strip().lower()
        for member in cls:
            if member.value == raw:
                return member
        return cls.DEVELOPMENT

    @property
    def is_development(self) -> bool:
        return self == self.DEVELOPMENT

    @property
    def is_testing(self) -> bool:
        return self == self.TESTING

    @property
    def is_production(self) -> bool:
        return self == self.PRODUCTION


def find_env_file(env: Environment | None = None) -> Path | None:
    if env is None:
        env = Environment.from_env()

    project_root = Path(__file__).resolve().parent.parent.parent.parent.parent

    candidates: list[Path] = [
        project_root / f".env.{env.value}",
        project_root / ".env",
        project_root / ".env.example",
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    return None


def load_env_file(env: Environment | None = None) -> Path | None:
    from dotenv import load_dotenv

    env_file = find_env_file(env)
    if env_file is not None:
        load_dotenv(env_file, override=True)
    return env_file
