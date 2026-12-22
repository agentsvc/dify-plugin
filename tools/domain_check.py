import re
from typing import Any

from common.client import AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin

DOMAIN_RE = re.compile(r"^(?=.{1,253}$)([A-Za-z0-9_-]{1,63}\.)+[A-Za-z0-9-]{2,63}$")


class DomainCheckTool(AgentsvcMixin, Tool):
    slug = "domain-check"

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        domain = str(params.get("domain") or "").strip().lower()
        for prefix in ("https://", "http://"):
            if domain.startswith(prefix):
                domain = domain[len(prefix):]
        domain = domain.split("/", 1)[0]
        if not DOMAIN_RE.match(domain):
            raise AgentsvcError("domain must be a domain name such as example.com.")
        return {"domain": domain}
