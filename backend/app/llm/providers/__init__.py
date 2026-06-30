from __future__ import annotations

from typing import Any

from app.llm.exceptions import ProviderNotFoundError
from app.llm.providers.base import BaseProvider, LLMProvider
from app.llm.providers.ollama_provider import OllamaProvider


class ProviderFactory:
    _providers: dict[str, type[LLMProvider]] = {}

    @classmethod
    def register(cls, name: str, provider_cls: type[LLMProvider]) -> None:
        cls._providers[name] = provider_cls

    @classmethod
    def create(cls, name: str, **kwargs: Any) -> LLMProvider:
        provider_cls = cls._providers.get(name)
        if provider_cls is None:
            msg = f"Unknown provider: {name}"
            raise ProviderNotFoundError(msg)
        return provider_cls(**kwargs)

    @classmethod
    def get_available_providers(cls) -> list[str]:
        return list(cls._providers.keys())


ProviderFactory.register("ollama", OllamaProvider)

__all__ = [
    "BaseProvider",
    "LLMProvider",
    "OllamaProvider",
    "ProviderFactory",
]
