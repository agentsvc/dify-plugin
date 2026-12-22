from typing import Any

from common.client import AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin, parse_list, put_int, put_str

SORTS = {"relevance", "date"}
CATEGORIES = {"general", "tech", "business", "science", "health", "politics"}
TONES = {"any", "positive", "negative", "neutral"}


class NewsSearchTool(AgentsvcMixin, Tool):
    slug = "news-search"

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        query = str(params.get("query") or "").strip()
        if not query:
            raise AgentsvcError("query is required.")
        payload: dict[str, Any] = {"query": query}
        put_int(payload, params, "limit", 1, 100)
        put_int(payload, params, "days", 1, 14)
        put_str(payload, params, "since")
        for key, allowed in (("sort", SORTS), ("category", CATEGORIES), ("tone", TONES)):
            value = params.get(key)
            if value:
                if value not in allowed:
                    raise AgentsvcError(f"{key} must be one of: {', '.join(sorted(allowed))}.")
                payload[key] = value
        for key in ("domains", "exclude_domains"):
            items = parse_list(params.get(key))
            if len(items) > 20:
                raise AgentsvcError(f"{key} accepts at most 20 domains.")
            if items:
                payload[key] = items
        return payload
