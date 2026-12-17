"""An unsuccessful setup must not reserve an idempotency key."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.models import Base
from app.services.action_runner import ActionRunner
from app.services.connection_service import ConnectionService
from app.providers.registry import registry


@pytest.mark.parametrize("lookup_error", [None, RuntimeError("credential store unavailable")])
def test_retry_after_connection_setup_failure_does_not_get_stuck(monkeypatch, lookup_error):
    async def run():
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        action = SimpleNamespace(input_schema={}, execute=AsyncMock(return_value={"ok": True}))
        provider = SimpleNamespace(service="example", auth_types=["api_key"])
        monkeypatch.setattr(registry, "get_action", lambda _: action)
        monkeypatch.setattr(registry, "get_action_provider", lambda _: provider)
        monkeypatch.setattr(
            ConnectionService, "resolve_credentials", AsyncMock(side_effect=[lookup_error, {"key": "test"}])
        )
        monkeypatch.setattr(
            "app.services.action_runner.create_guarded_client",
            AsyncMock(return_value=SimpleNamespace(aclose=AsyncMock())),
        )
        args = dict(tenant_id="tenant", action_id="example.action", input_data={}, idempotency_key="key")
        try:
            async with session_factory() as session:
                error_type = RuntimeError if lookup_error else ValueError
                with pytest.raises(error_type):
                    await ActionRunner.run(session, **args)
                result = await ActionRunner.run(session, **args)
                assert result["success"] is True
                replay = await ActionRunner.run(session, **args)
                assert replay["success"] is True
                assert replay["meta"]["replayed"] is True
                action.execute.assert_awaited_once()
                assert ConnectionService.resolve_credentials.await_count == 2
        finally:
            await engine.dispose()

    asyncio.run(run())
