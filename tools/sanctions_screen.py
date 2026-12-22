from typing import Any

from common.client import AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin, put_int


class SanctionsScreenTool(AgentsvcMixin, Tool):
    slug = "sanctions-screen"

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        name = str(params.get("name") or "").strip()
        if not name:
            raise AgentsvcError("name is required.")
        payload: dict[str, Any] = {"name": name}
        kind = params.get("type")
        if kind:
            if kind not in ("individual", "entity"):
                raise AgentsvcError("type must be 'individual' or 'entity'.")
            payload["type"] = kind
        threshold = params.get("threshold")
        if threshold not in (None, ""):
            try:
                value = float(threshold)
            except (TypeError, ValueError):
                raise AgentsvcError("threshold must be a number between 0.5 and 1.") from None
            if not 0.5 <= value <= 1:
                raise AgentsvcError("threshold must be between 0.5 and 1.")
            payload["threshold"] = value
        put_int(payload, params, "limit", 1, 25)
        return payload
