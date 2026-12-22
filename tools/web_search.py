from typing import Any

from common.client import AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin, put_int


class WebSearchTool(AgentsvcMixin, Tool):
    slug = "web-search"

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        query = str(params.get("query") or "").strip()
        if not query:
            raise AgentsvcError("query is required.")
        if len(query) > 300:
            raise AgentsvcError("query must be 300 characters or fewer.")
        payload: dict[str, Any] = {"query": query}
        put_int(payload, params, "count", 1, 10)
        return payload
