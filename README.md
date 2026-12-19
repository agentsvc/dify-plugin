# agentsvc.io for Dify

Tools for [agentsvc.io](https://agentsvc.io), a pay-per-call API for web, data and crypto services used by AI agents. The plugin calls agentsvc.io over HTTPS and is paid from a prepaid credit token.

- Source repository: https://github.com/agentsvc/dify-plugin
- Contact: agents@agentsvc.io
- Privacy: see [PRIVACY.md](PRIVACY.md) and https://agentsvc.io/privacy

## Setup

1. Get a credit token at https://agentsvc.io/start. A new address receives USD 0.10 start credit after entering an email code; no wallet or card is needed. More credit can be added at https://agentsvc.io/credits.
2. In Dify, open Tools, select **agentsvc.io**, and paste the token as the credential **Credit token**. It looks like `asvc_cr_` followed by 40 letters and digits.
3. When you save the credential, the plugin checks the token format and asks agentsvc.io for the credit balance (`GET /api/v1/credits`). This check is not a service call and is not charged.

## Tools

| Tool | Service slug | Price per call | What it does |
|---|---|---|---|
| Verify email address | `email-verify` | $0.005 | Checks with the mail server whether an address exists. No email is sent. |
| News search | `news-search` | $0.005 | Searches recent English news articles by keyword. |
| Web page to Markdown | `web-scrape` | $0.0015 | Reads one public URL and returns Markdown. |
| Web search | `web-search` | $0.0055 | Up to 10 ranked results (title, URL, snippet). |
| Crypto news | `crypto-news` | $0.0025 | Recent articles from five crypto outlets, filter by ticker or keyword. |
| Domain check | `domain-check` | $0.009 | Registration, DNS and email security (SPF, DMARC, DKIM) of a domain. |
| Sanctions screening | `sanctions-screen` | $0.005 | Fuzzy name match against OFAC SDN, EU and UN lists. A screening aid, not a legal determination. |
| Call any service | any slug | per service | Calls any other agentsvc.io service with a JSON input. |

Prices are those listed by agentsvc.io on the day of writing and can change; the current prices are at https://agentsvc.io/services. Failed calls are not charged by agentsvc.io.

## Usage

- In a workflow, add a tool node, choose one of the tools and fill in the inputs.
- In an agent app, enable the tools you want; the model fills the inputs from the tool descriptions.
- `call_service` takes the slug and a JSON object, for example `service: iban-validate`, `input: {"iban": "DE89370400440532013000"}`. Input fields for each service are listed at https://agentsvc.io/api/v1/services.
- You can try every service with its example input for free at `POST https://agentsvc.io/api/v1/try/<slug>` (3 calls per service and day), outside of Dify.

## Errors

If the balance is empty or the token is not accepted, the tool reports an HTTP 402 message that points to https://agentsvc.io/start. Invalid input is checked in the plugin where possible and otherwise reported with the message from agentsvc.io.

## Connection requirements

The Dify plugin runtime must be able to reach `https://agentsvc.io` (port 443). The plugin sends no requests to other hosts. Pages and servers named in inputs (for example the URL of `web_scrape`) are accessed by agentsvc.io, not by your Dify instance.

## Notes

- `web_scrape` and `call_service` pass user- or model-provided URLs and inputs to agentsvc.io. Do not place secrets in them.
- `call_service` can call any paid service, including those with higher prices (for example AI agent runs at about $0.50). Check the price before enabling it in an agent app.
- agentsvc.io documents that credit is valid for 180 days and start credit for 30 days. An expired token is reported as not accepted; get a new one at https://agentsvc.io/start.

## Development

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
dify plugin package . -o ../dist/agentsvc-0.1.0.difypkg
```
