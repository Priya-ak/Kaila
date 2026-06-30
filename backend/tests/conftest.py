from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.main import app
from app.memory.models import Base
from app.memory.storage import get_db as production_get_db

_test_engine = create_async_engine(
    "sqlite+aiosqlite://",
    echo=False,
)

_test_session_factory = async_sessionmaker(
    bind=_test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def _override_get_db() -> AsyncGenerator[AsyncSession, Any]:
    async with _test_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@pytest.fixture(autouse=True)
async def _setup_database() -> AsyncGenerator[None, Any]:
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def client() -> AsyncClient:
    app.dependency_overrides[production_get_db] = _override_get_db
    app.state.startup_time = 0.0
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")
