from typing import Any
from urllib.parse import urlsplit

from dify_plugin.entities.tool import ToolInvokeMessage

from common.client import AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin, put_int


class WebScrapeTool(AgentsvcMixin, Tool):
    slug = "web-scrape"

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        url = str(params.get("url") or "").strip()
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.netloc:
            raise AgentsvcError("url must be an absolute http or https URL.")
        payload: dict[str, Any] = {"url": url}
        put_int(payload, params, "max_chars", 1, 60000)
        for key in ("include_links", "render"):
            if params.get(key) is not None and params.get(key) != "":
                payload[key] = bool(params[key])
        return payload

    def _messages(self, data: Any):
        # Page content as text for the LLM, metadata (without the Markdown) as JSON.
        if isinstance(data, dict) and isinstance(data.get("markdown"), str):
            yield self.create_text_message(data["markdown"])
            yield self.create_json_message({k: v for k, v in data.items() if k != "markdown"})
        else:
            yield from super()._messages(data)
