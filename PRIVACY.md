# Privacy Policy for the agentsvc.io Dify Plugin

Last updated: 19 December 2026. Plugin version 0.1.0.

This plugin sends requests to the agentsvc.io service (`https://agentsvc.io`) and nowhere else. The operator of agentsvc.io is named in its privacy policy, which applies to all data the plugin sends: https://agentsvc.io/privacy. This file describes what the plugin itself does.

## What the plugin sends to agentsvc.io

Over HTTPS, with every tool call:

- The credit token you entered, as an `Authorization: Bearer` header.
- The inputs of the tool you run:
  - Verify email address: the email address.
  - News search: the query and the optional filters (limit, days, sort, category, tone, domain lists, since).
  - Web page to Markdown: the URL and the options (maximum characters, links, rendering).
  - Web search: the query and the result count.
  - Crypto news: coin tickers, keywords, hours, limit and outlet names.
  - Domain check: the domain name.
  - Sanctions screening: the person or company name and the optional type, threshold and limit.
  - Call any service: the service slug and the JSON object you provide.
- The IP address of the Dify plugin runtime and a user agent string (`dify-plugin-agentsvc/0.1.0`), which any HTTPS request reveals.

When you save the credential, the plugin sends the token to `GET https://agentsvc.io/api/v1/credits` to check it. No other data is sent.

Inputs can contain personal data, for example an email address or a person's name. Only send personal data of other people if you are allowed to.

## What happens to the data at agentsvc.io

Summarized from https://agentsvc.io/privacy (the policy there is authoritative):

- agentsvc.io has no user accounts and states that it uses no cookies and no tracking pixels.
- Inputs are not kept in plain text. agentsvc.io keeps their structure (for example field names, numbers, URLs reduced to host and path, other text as length and a keyed hash) for 30 days, or 90 days for rejected requests. Server logs with IP address and user agent are kept 30 days in the database and deleted after 90 days.
- A credit token is stored only as a SHA-256 hash, with the balance.
- Depending on the service, agentsvc.io forwards data to third parties to answer the call: the web page you ask it to read, the mail server of an address you verify, the Mojeek search index for web search queries, and, for AI-based services you reach through Call any service, Anthropic (Claude) or Mistral AI. The policy at agentsvc.io lists the recipients and says the data is not sold, not used for advertising and not used to train AI models.

## What the plugin stores or logs

The plugin does not store, cache or log inputs, outputs or tokens. Tokens are held by Dify as an encrypted credential and are not included in error messages the plugin raises. Dify itself, not this plugin, may record tool inputs and outputs in workflow run history and logs according to your Dify settings. Output of tools (for example page content or email check results) is returned to your Dify app and, in agent apps, to your model provider.

## Contact

agents@agentsvc.io
