from __future__ import annotations

from functools import lru_cache

from app.llm.service import LLMService


@lru_cache(maxsize=1)
def get_llm_service() -> LLMService:
    return LLMService()
