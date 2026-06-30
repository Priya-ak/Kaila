from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

from app.llm.models.request import LLMRequest
from app.llm.models.response import LLMResponse

__all__ = [
    "ChatRequest",
    "ChatResponse",
    "HealthResponse",
    "LLMHealthResponse",
    "LLMRequest",
    "LLMResponse",
    "ProviderInfo",
    "ProviderList",
]


class ChatRequest(LLMRequest):
    provider: str = Field(default="ollama", min_length=1)
    message: str | None = None

    @model_validator(mode="before")
    @classmethod
    def _resolve_message(cls, values: dict[str, object]) -> dict[str, object]:
        msg = values.get("message")
        if msg and not values.get("prompt"):
            values["prompt"] = msg
        return values


class ChatResponse(LLMResponse):
    message: str = ""
    provider: str = ""
    model: str = ""

    def model_post_init(self, _context: object) -> None:
        if not self.model and self.model_name:
            object.__setattr__(self, "model", self.model_name)


class HealthResponse(BaseModel):
    status: str
    provider: str
    models: list[str] = Field(default_factory=list)


class LLMHealthResponse(BaseModel):
    provider: str
    model: str
    status: str
    latency: float


class ProviderInfo(BaseModel):
    name: str
    available: bool


class ProviderList(BaseModel):
    providers: list[ProviderInfo]
