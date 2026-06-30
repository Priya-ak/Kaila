from __future__ import annotations

from pydantic import BaseModel


class LLMResponse(BaseModel):
    text: str
    tokens: int
    finish_reason: str
    latency: float
    model_name: str
