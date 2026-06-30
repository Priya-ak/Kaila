from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class MemoryCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    memory_type: str = Field(..., min_length=1, max_length=50)
    importance: int = Field(default=1, ge=1, le=10)
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class MemoryUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = Field(default=None, min_length=1)
    memory_type: str | None = Field(default=None, min_length=1, max_length=50)
    importance: int | None = Field(default=None, ge=1, le=10)
    tags: list[str] | None = None
    metadata: dict[str, Any] | None = None


class MemoryResponse(BaseModel):
    id: int
    title: str
    content: str
    memory_type: str
    importance: int
    tags: list[str]
    metadata: dict[str, Any] = Field(validation_alias="metadata_")
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MemoryList(BaseModel):
    items: list[MemoryResponse]
    total: int
    skip: int
    limit: int
