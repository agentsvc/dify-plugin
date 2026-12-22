from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin.entities.tool import ToolInvokeMessage

from common.client import AgentsvcClient, AgentsvcError


def parse_list(value: Any) -> list[str]:
    """Turn a comma separated string into a list, dropping empty items."""
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [part.strip() for part in str(value).split(",") if part.strip()]


def put_int(payload: dict[str, Any], params: dict[str, Any], key: str, lo: int, hi: int) -> None:
    value = params.get(key)
    if value is None or value == "":
        return
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        raise AgentsvcError(f"{key} must be a number between {lo} and {hi}.") from None
    if not lo <= number <= hi:
        raise AgentsvcError(f"{key} must be between {lo} and {hi}.")
    payload[key] = number


def put_str(payload: dict[str, Any], params: dict[str, Any], key: str) -> None:
    value = params.get(key)
    if isinstance(value, str) and value.strip():
        payload[key] = value.strip()


class AgentsvcMixin:
    """Shared logic. Not a Tool subclass on purpose: Dify allows exactly one Tool subclass per tool module,
    so every tool file declares `class X(AgentsvcMixin, Tool)` itself."""

    slug: str = ""

    def _client(self) -> AgentsvcClient:
        return AgentsvcClient(self.runtime.credentials.get("api_token"))

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    def _messages(self, data: Any) -> Generator[ToolInvokeMessage, None, None]:
        if isinstance(data, (dict, list)):
            yield self.create_json_message(data)
        else:
            yield self.create_text_message(data if isinstance(data, str) else json.dumps(data))

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        # Validate the input before any request is made.
        payload = self._build_payload(tool_parameters)
        data = self._client().call(self.slug, payload)
        yield from self._messages(data)
