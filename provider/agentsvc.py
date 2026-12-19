from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from common.client import AgentsvcClient, AgentsvcError


class AgentsvcProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # Format check first, then the balance endpoint (GET /api/v1/credits).
        # No paid service is called here.
        try:
            AgentsvcClient(credentials.get("api_token")).check_token()
        except AgentsvcError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
