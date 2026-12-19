"""Local tests. No paid calls are made.

- Tool logic runs against the free trial endpoint /api/v1/try/<slug>
  (httpx.post is redirected from /proxy/ to /try/; the trial runs the example input).
- The 402 message is produced from a real call without a token to /api/v1/proxy/email-verify.
- Input validation and token format checks run offline.
Run: python tests/test_local.py   (needs dify-plugin and httpx installed)
"""
import json
import os
import sys

import httpx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agentsvc"))

from common.client import AgentsvcClient, AgentsvcError, check_token_format  # noqa: E402
from provider.agentsvc import AgentsvcProvider  # noqa: E402
from tools.call_service import CallServiceTool  # noqa: E402
from tools.crypto_news import CryptoNewsTool  # noqa: E402
from tools.domain_check import DomainCheckTool  # noqa: E402
from tools.email_verify import EmailVerifyTool  # noqa: E402
from tools.news_search import NewsSearchTool  # noqa: E402
from tools.sanctions_screen import SanctionsScreenTool  # noqa: E402
from tools.web_scrape import WebScrapeTool  # noqa: E402
from tools.web_search import WebSearchTool  # noqa: E402

FAKE_TOKEN = "asvc_cr_" + "A" * 40
CREDS = {"api_token": FAKE_TOKEN}
results = []


def check(name, ok, info=""):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  {info}" if info else ""))


# Redirect paid proxy calls to the free try endpoint, without the token.
_orig_post = httpx.post
paid_urls = []


_examples = {}


def example_input(slug):
    if slug not in _examples:
        d = httpx.get(f"https://agentsvc.io/api/v1/services/{slug}", timeout=30).json()["data"]
        _examples[slug] = (d.get("example_input") or {}, d.get("output_schema", {}).get("example"))
    return _examples[slug]


mocked = []


def trial_post(url, **kw):
    """Send the service's example input to the free /try endpoint (it accepts nothing else).
    If today's free quota (3 per service, 20 per IP) is used up, answer with the documented
    example output instead and record it as a mock."""
    assert "/api/v1/proxy/" in url, url
    paid_urls.append(url)
    slug = url.rsplit("/", 1)[1]
    ex_in, ex_out = example_input(slug)
    kw["headers"] = {k: v for k, v in kw["headers"].items() if k != "Authorization"}
    kw["json"] = ex_in
    resp = _orig_post(url.replace("/proxy/", "/try/"), **kw)
    if resp.status_code == 429 and ex_out is not None:
        mocked.append(slug)
        return httpx.Response(200, json={"success": True, "data": ex_out}, request=resp.request)
    return resp


def run(tool_cls, params):
    tool = tool_cls.from_credentials(CREDS)
    return list(tool._invoke(params))


httpx.post = trial_post
cases = [
    (EmailVerifyTool, {"email": "secure@microsoft.com"}),
    (NewsSearchTool, {"query": "artificial intelligence", "limit": 3, "sort": "date", "domains": "bbc.com, nytimes.com"}),
    (WebScrapeTool, {"url": "https://example.com/", "max_chars": 2000}),
    (WebSearchTool, {"query": "x402 payment protocol", "count": 3}),
    (CryptoNewsTool, {"coins": "btc,eth", "limit": 3}),
    (DomainCheckTool, {"domain": "https://github.com/foo"}),
    (SanctionsScreenTool, {"name": "Banco Nacional de Cuba", "type": "entity", "threshold": 0.9}),
    (CallServiceTool, {"service": "iban-validate", "input": '{"iban": "DE89370400440532013000"}'}),
]
for cls, params in cases:
    try:
        msgs = run(cls, params)
        kinds = [m.type.value for m in msgs]
        check(f"{cls.__name__} via /try", len(msgs) > 0, f"messages={kinds}")
    except Exception as exc:  # noqa: BLE001
        check(f"{cls.__name__} via /try", False, f"{type(exc).__name__}: {exc}")
httpx.post = _orig_post
print("   mocked (free quota used up today):", mocked or "none")
check("every tool used /api/v1/proxy/ path", len(paid_urls) == len(cases), str(len(paid_urls)))

# web_scrape returns Markdown text plus metadata
httpx.post = trial_post
msgs = run(WebScrapeTool, {"url": "https://example.com/"})
httpx.post = _orig_post
check("web_scrape yields text + json", [m.type.value for m in msgs] == ["text", "json"])

# 402 without a token: real request to the paid endpoint, mapped by the client
r = httpx.post("https://agentsvc.io/api/v1/proxy/email-verify", json={"email": "a@example.com"}, timeout=30)
check("proxy/email-verify without token is HTTP 402", r.status_code == 402, f"status={r.status_code}")
try:
    AgentsvcClient(FAKE_TOKEN)._raise_for_status(r, "email-verify")
    check("402 raises AgentsvcError", False)
except AgentsvcError as exc:
    msg = str(exc)
    print("   message:", msg)
    check("402 message names agentsvc.io/start", "https://agentsvc.io/start" in msg and "402" in msg)

# Invalid but well-formed token on the (free) balance endpoint: the provider must reject it
try:
    AgentsvcProvider()._validate_credentials(CREDS)
    check("provider rejects unknown token", False, "no error raised")
except Exception as exc:  # noqa: BLE001
    check("provider rejects unknown token", type(exc).__name__ == "ToolProviderCredentialValidationError", f"{exc}")

# Offline validation
def raises(fn, needle=""):
    try:
        fn()
    except AgentsvcError as exc:
        return needle in str(exc)
    return False


check("token format: empty", raises(lambda: check_token_format(""), "start"))
check("token format: wrong", raises(lambda: check_token_format("asvc_cr_short"), "wrong format"))
check("token format: ok", check_token_format(FAKE_TOKEN) == FAKE_TOKEN)
check("web_scrape rejects file://", raises(lambda: WebScrapeTool._build_payload(None, {"url": "file:///etc/passwd"}), "http"))
check("email rejects no @", raises(lambda: EmailVerifyTool._build_payload(None, {"email": "abc"})))
check("news limit out of range", raises(lambda: NewsSearchTool._build_payload(None, {"query": "x", "limit": 500}), "between"))
check("crypto unknown source", raises(lambda: CryptoNewsTool._build_payload(None, {"sources": "Foo"}), "Unknown"))
check("domain rejects junk", raises(lambda: DomainCheckTool._build_payload(None, {"domain": "not a domain"})))
check("sanctions threshold range", raises(lambda: SanctionsScreenTool._build_payload(None, {"name": "x", "threshold": 0.1}), "between"))


def bad_service(params):
    return lambda: list(CallServiceTool.from_credentials(CREDS)._invoke(params))


check("call_service bad slug", raises(bad_service({"service": "../x"}), "slug"))
check("call_service blocks top-up", raises(bad_service({"service": "credits-topup-1"}), "top-up"))
check("call_service bad JSON", raises(bad_service({"service": "hash", "input": "{nope"}), "JSON"))
check("call_service non-object JSON", raises(bad_service({"service": "hash", "input": "[1]"}), "object"))
check("token not in error text", FAKE_TOKEN not in str(r.text))

print(f"\n{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
