"""Direct MCP names must resolve to the actions advertised in tools/list."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.providers.registry import registry
from app.services.action_runner import ActionRunner
from app.services.mcp_service import McpService


def principal():
    return SimpleNamespace(
        id="client", tenant_id="tenant",
        can_access_action=lambda _: True,
        can_access_connection=lambda _: True,
    )


@pytest.mark.parametrize("action_id", ["cloudflare_worker.cancel_build", "googledrive.about.get"])
def test_advertised_tool_with_underscores_or_multiple_dots_can_be_called(monkeypatch, action_id):
    client = principal()
    name = action_id.replace(".", "_")
    assert registry.get_action(action_id) is not None
    assert any(tool["name"] == name for tool in McpService.get_tool_definitions(principal=client))
    runner = AsyncMock(return_value={"success": True})
    monkeypatch.setattr(ActionRunner, "run", runner)
    result = asyncio.run(McpService.handle_call_tool(None, name, {}, client))
    assert result == {"success": True}
    assert runner.await_args.kwargs["action_id"] == action_id


def test_ambiguous_direct_tool_name_is_rejected(monkeypatch):
    actions = [SimpleNamespace(id="a_b.c"), SimpleNamespace(id="a.b_c")]
    monkeypatch.setattr(registry, "get_action", lambda _: None)
    monkeypatch.setattr(registry, "list_actions", lambda: actions)
    runner = AsyncMock()
    monkeypatch.setattr(ActionRunner, "run", runner)
    result = asyncio.run(McpService.handle_call_tool(None, "a_b_c", {}, principal()))
    assert "ambiguous" in result["error"].lower()
    runner.assert_not_awaited()


def test_direct_tool_still_requires_action_permission(monkeypatch):
    client = principal()
    client.can_access_action = lambda _: False
    runner = AsyncMock()
    monkeypatch.setattr(ActionRunner, "run", runner)
    result = asyncio.run(
        McpService.handle_call_tool(None, "cloudflare_worker_cancel_build", {}, client)
    )
    assert "permission denied" in result["error"].lower()
    runner.assert_not_awaited()
