"""Small HTTP client for agentsvc.io (credit-token calls only)."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

BASE_URL = "https://agentsvc.io"
START_URL = "https://agentsvc.io/start"
TIMEOUT_SECONDS = 60.0

# A credit token is "asvc_cr_" followed by 40 letters and digits.
TOKEN_RE = re.compile(r"^asvc_cr_[A-Za-z0-9]{40}$")
# Service slugs are lowercase words joined by hyphens, e.g. "email-verify".
TOKEN_ERROR_CODES = {"unknown_token", "malformed_credit_token", "token_required"}
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


class AgentsvcError(Exception):
    """Error with a message that is safe to show to the user (never contains the token)."""


def check_token_format(token: Any) -> str:
    if not isinstance(token, str) or not token.strip():
        raise AgentsvcError(
            "No agentsvc.io credit token is configured. "
            f"Get a token at {START_URL} (USD 0.10 start credit by e-mail code, no wallet needed) "
            "and enter it in the plugin credentials."
        )
    token = token.strip()
    if not TOKEN_RE.match(token):
        raise AgentsvcError(
            'The credit token has the wrong format. It must be "asvc_cr_" followed by 40 letters '
            f"and digits. Copy it again from {START_URL}."
        )
    return token


def _error_text(response: httpx.Response) -> tuple[str, str]:
    """Return (error code, message) from an error body, tolerating non-JSON bodies."""
    try:
        body = response.json()
    except (ValueError, json.JSONDecodeError):
        return "", ""
    if not isinstance(body, dict):
        return "", ""
    err = body.get("error")
    code = err if isinstance(err, str) else ""
    msg = body.get("message")
    if not isinstance(msg, str):
        msg = err.get("message", "") if isinstance(err, dict) else ""
    return code, msg


class AgentsvcClient:
    def __init__(self, token: Any, base_url: str = BASE_URL) -> None:
        self._token = check_token_format(token)
        self._base_url = base_url.rstrip("/")

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "dify-plugin-agentsvc/0.1.0",
        }

    def _raise_for_status(self, response: httpx.Response, slug: str = "") -> None:
        status = response.status_code
        if status < 400:
            return
        code, message = _error_text(response)
        detail = f" ({message})" if message else ""
        if status == 402:
            if code == "insufficient_credit":
                raise AgentsvcError(
                    "HTTP 402: the credit balance is too low for this call. "
                    f"Top up or get a new token at {START_URL}."
                )
            raise AgentsvcError(
                "HTTP 402: payment required. The call needs credit that this token does not have"
                f"{detail}. Get a credit token at {START_URL}."
            )
        if status in (401, 403) or code in TOKEN_ERROR_CODES:
            raise AgentsvcError(
                f"HTTP {status}: agentsvc.io did not accept the credit token{detail}. "
                f"Check the token or get a new one at {START_URL}."
            )
        if status == 404:
            target = f' "{slug}"' if slug else ""
            raise AgentsvcError(
                f"HTTP 404: service{target} not found. The list of services is at "
                "https://agentsvc.io/api/v1/services."
            )
        if status == 429:
            raise AgentsvcError(f"HTTP 429: too many requests, try again later{detail}.")
        if 400 <= status < 500:
            raise AgentsvcError(f"HTTP {status}: agentsvc.io rejected the input{detail}.")
        raise AgentsvcError(f"HTTP {status}: agentsvc.io returned a server error{detail}.")

    def check_token(self) -> None:
        """Ask agentsvc.io for the credit balance. This endpoint is documented as the
        balance query and is not a service call, so it is not charged."""
        try:
            response = httpx.get(
                f"{self._base_url}/api/v1/credits", headers=self._headers(), timeout=15.0
            )
        except httpx.HTTPError as exc:
            raise AgentsvcError(
                f"Could not reach agentsvc.io to check the token: {type(exc).__name__}."
            ) from None
        self._raise_for_status(response)

    def call(self, slug: str, payload: dict[str, Any]) -> Any:
        if not isinstance(slug, str) or not SLUG_RE.match(slug):
            raise AgentsvcError(
                "Invalid service slug. Use lowercase letters, digits and hyphens, e.g. email-verify."
            )
        try:
            response = httpx.post(
                f"{self._base_url}/api/v1/proxy/{slug}",
                headers=self._headers(),
                json=payload,
                timeout=TIMEOUT_SECONDS,
            )
        except httpx.TimeoutException:
            raise AgentsvcError(f"The call to {slug} timed out after {int(TIMEOUT_SECONDS)} s.") from None
        except httpx.HTTPError as exc:
            raise AgentsvcError(
                f"Could not reach agentsvc.io: {type(exc).__name__}."
            ) from None
        self._raise_for_status(response, slug)
        try:
            body = response.json()
        except ValueError:
            raise AgentsvcError("agentsvc.io returned a response that is not JSON.") from None
        if isinstance(body, dict) and body.get("success") is False:
            err = body.get("error")
            msg = err if isinstance(err, str) else json.dumps(err)
            raise AgentsvcError(f"{slug} failed: {msg}")
        return body.get("data", body) if isinstance(body, dict) else body
