from typing import Any

from common.client import AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin, parse_list, put_int

SOURCES = ["CoinDesk", "Cointelegraph", "Decrypt", "The Block", "Bitcoin Magazine"]


class CryptoNewsTool(AgentsvcMixin, Tool):
    slug = "crypto-news"

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        coins = [c.upper() for c in parse_list(params.get("coins"))]
        if coins:
            payload["coins"] = coins
        query = parse_list(params.get("query"))
        if query:
            payload["query"] = query
        put_int(payload, params, "hours", 1, 168)
        put_int(payload, params, "limit", 1, 50)
        by_lower = {s.lower(): s for s in SOURCES}
        sources = []
        for name in parse_list(params.get("sources")):
            if name.lower() not in by_lower:
                raise AgentsvcError(f"Unknown source '{name}'. Allowed: {', '.join(SOURCES)}.")
            sources.append(by_lower[name.lower()])
        if sources:
            payload["sources"] = sources
        return payload
