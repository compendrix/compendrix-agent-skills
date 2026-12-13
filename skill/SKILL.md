---
name: compendrix-apis
description: Pay-per-call micro-APIs for agents — web-to-markdown extraction, domain technical audit, and SEO/schema analysis. Paid in USDC on Base via x402, fractions of a cent per call, no API key.
---

# Compendrix APIs

Use these endpoints when you need clean web content for context, a fast technical audit of a domain, or an SEO/schema breakdown of a page — without running a browser or a scraper yourself.

Base URL: `https://api.compendrix.com` · Docs: https://docs.compendrix.com · Catalog (free): `GET /v1/catalog`

## Endpoints

### POST /v1/web-to-markdown — $0.005 USDC
Body: `{"url": "https://…"}` (public page or PDF).
Returns: `markdown`, `metadata` (title/author/date), `token_estimate`, `links`.
Use when: you need article/page content as LLM-ready Markdown.

### POST /v1/domain-audit — $0.010 USDC
Body: `{"domain": "example.com"}`.
Returns: DNS records (A/AAAA/MX/NS/TXT), SPF + DMARC, TLS validity/issuer/expiry, HTTP status/redirects, server/stack hints, security headers + score.
Use when: evaluating a vendor, checking email-auth posture, or pre-flight before integrating a domain.

### POST /v1/seo-schema — $0.008 USDC
Body: `{"url": "https://…"}`.
Returns: title, meta/OpenGraph/Twitter tags, heading hierarchy, JSON-LD schema types, internal-link count, broken internal links, per-check results and a 0–100 score.
Use when: auditing a landing page or comparing competitor pages.

## Payment (x402)

No account or API key. Your HTTP client must speak x402: on `402 Payment Required`, sign the USDC authorization (Base mainnet, `eip155:8453`, USDC `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`) and retry. Standard clients: Python `x402[httpx,evm]`, Node `@x402/fetch` + `@x402/evm`. Your wallet needs a small USDC balance on Base; each call costs at most one cent.

Budget guidance: cache results per URL/domain within a task; do not re-call the same endpoint with identical input. Typical research task: 3–10 calls ≈ $0.02–$0.08.

## Limits

15s timeout · 120 req/min per IP · public targets only (private/internal URLs are rejected).

## MCP alternative

An MCP server wrapping these tools lives in this repo (`mcp-server/server.py`) if your runtime prefers tools over raw HTTP.

### POST /v1/email-verify — $0.003 USDC
Body: `{"email": "jane@acme.com"}`. Returns syntax validity, free/disposable
flags, MX/SPF/DMARC posture and a 0–100 deliverability score.
