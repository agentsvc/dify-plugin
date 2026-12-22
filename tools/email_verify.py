from typing import Any

from common.client import AgentsvcError
from dify_plugin import Tool

from common.tool import AgentsvcMixin


class EmailVerifyTool(AgentsvcMixin, Tool):
    slug = "email-verify"

    def _build_payload(self, params: dict[str, Any]) -> dict[str, Any]:
        email = str(params.get("email") or "").strip()
        if not email or "@" not in email or len(email) > 320:
            raise AgentsvcError("email must be a valid e-mail address, e.g. name@example.com.")
        return {"email": email}
