import json
from typing import Any

from common.client import SLUG_RE, AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin


class CallServiceTool(AgentsvcMixin, Tool):
    """Generic call of any agentsvc.io service by slug."""

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError  # not used: slug and input come from the parameters

    def _invoke(self, tool_parameters):
        slug = str(tool_parameters.get("service") or "").strip()
        if not SLUG_RE.match(slug):
            raise AgentsvcError(
                "service must be a slug such as web-scrape (lowercase letters, digits, hyphens). "
                "The list is at https://agentsvc.io/api/v1/services."
            )
        if slug.startswith("credits-"):
            raise AgentsvcError("Credit top-up services cannot be called through this plugin.")
        raw = tool_parameters.get("input")
        if raw in (None, ""):
            payload: Any = {}
        elif isinstance(raw, dict):
            payload = raw
        else:
            try:
                payload = json.loads(str(raw))
            except ValueError as exc:
                raise AgentsvcError(f"input is not valid JSON: {exc}") from None
        if not isinstance(payload, dict):
            raise AgentsvcError("input must be a JSON object, e.g. {\"url\": \"https://example.com\"}.")
        data = self._client().call(slug, payload)
        yield from self._messages(data)
