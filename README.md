# Compendrix Agent Skills

Machine-ready micro-APIs for AI agents, paid per call in **USDC on Base** via the open [x402 protocol](https://www.x402.org). No account, no API key, no subscription — your agent pays fractions of a cent per request over HTTP 402.

**Base URL:** `https://api.compendrix.com` · **Docs:** https://docs.compendrix.com · **Catalog:** `GET /v1/catalog`

| Endpoint | Price | What it does |
|---|---|---|
| `POST /v1/web-to-markdown` | $0.005 | Clean Markdown + metadata (title, author, date, token estimate, links) from any public URL or PDF |
| `POST /v1/domain-audit` | $0.010 | DNS, SPF/DMARC, TLS validity/issuer, HTTP security headers, redirects, stack detection — one JSON |
| `POST /v1/seo-schema` | $0.008 | SEO structure, OpenGraph, JSON-LD/Schema.org, heading hierarchy, broken internal links, 0–100 score |
| `POST /v1/email-verify` | $0.003 | Email syntax, free/disposable detection, MX/SPF/DMARC checks, deliverability score |

Network: Base mainnet (`eip155:8453`) · Asset: USDC `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`

## Option 1 — MCP server (Claude, OpenClaw, any MCP client)

```bash
pip install "x402[httpx,evm]" eth-account httpx
export EVM_PRIVATE_KEY=0x...   # your agent wallet, funded with a little USDC on Base
python mcp-server/server.py
```

Claude Desktop / MCP client config:

```json
{
  "mcpServers": {
    "compendrix": {
      "command": "python",
      "args": ["/path/to/compendrix-agent-skills/mcp-server/server.py"],
      "env": { "EVM_PRIVATE_KEY": "0x..." }
    }
  }
}
```

Cursor (`.cursor/mcp.json`) / any npx-based MCP client, once the npm package is published:

```json
{
  "mcpServers": {
    "compendrix": {
      "command": "npx",
      "args": ["-y", "compendrix-mcp"],
      "env": { "EVM_PRIVATE_KEY": "0x..." }
    }
  }
}
```

Tools exposed: `email_verify(email)` ($0.003), `web_to_markdown(url)` ($0.005), `seo_schema(url)` ($0.008), `domain_audit(domain)` ($0.010), `catalog()` (free).

## Option 2 — Agent skill

Drop [`skill/SKILL.md`](skill/SKILL.md) into your agent's skills directory (OpenClaw, Claude Code, LangChain-style loaders). It teaches the agent when to call each endpoint, what it costs, and how payment works.

## Option 3 — Raw HTTP with an x402 client

Python:

```python
import asyncio, os
from eth_account import Account
from x402 import x402Client
from x402.http.clients import x402HttpxClient
from x402.mechanisms.evm.exact import register_exact_evm_client
from x402.mechanisms.evm.signers import EthAccountSigner

async def main():
    account = Account.from_key(os.environ["EVM_PRIVATE_KEY"])
    client = x402Client()
    register_exact_evm_client(client, EthAccountSigner(account))
    async with x402HttpxClient(client) as http:
        r = await http.post("https://api.compendrix.com/v1/web-to-markdown",
                            json={"url": "https://example.com"})
        print(r.json())

asyncio.run(main())
```

Node.js:

```js
import { wrapFetchWithPayment, x402Client } from "@x402/fetch";
import { registerExactEvmScheme } from "@x402/evm/exact/client";
import { privateKeyToAccount } from "viem/accounts";

const account = privateKeyToAccount(process.env.EVM_PRIVATE_KEY);
const client = new x402Client();
registerExactEvmScheme(client, { signer: account });
const fetchWithPayment = wrapFetchWithPayment(fetch, client);

const res = await fetchWithPayment("https://api.compendrix.com/v1/domain-audit", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ domain: "example.com" }),
});
console.log(await res.json());
```

## Limits

15s timeout per request · 120 requests/minute per IP · public URLs/domains only (SSRF protection blocks private/internal targets).

## Support

api@compendrix.com · https://compendrix.com · Machine-readable summaries: https://compendrix.com/llms.txt · https://compendrix.com/llms-full.txt · MCP manifest: https://compendrix.com/mcp-manifest.json

MIT License.

## Publishing and MCP directories

This repo ships everything needed to list the server in MCP directories:

- `Dockerfile` — stdio MCP server image with zero secrets (`initialize` and `tools/list` work unconfigured); required by Glama.
- `server.json` — official MCP Registry manifest (`io.github.compendrix/compendrix-mcp`), validated against the registry schema; tools: `email_verify` $0.003, `web_to_markdown` $0.005, `seo_schema` $0.008, `domain_audit` $0.010 USDC on Base via x402 v2.
- `package.json` + `bin/compendrix-mcp.js` — npm package (`npx compendrix-mcp`); check the name is still available before publishing.
- `pyproject.toml` — Python package metadata.
- Public manifest: https://compendrix.com/mcp-manifest.json (tools, prices, x402 payment details).

Directory checklist: Glama (submit the GitHub repo URL; it builds the `Dockerfile`), Official MCP Registry (publish `server.json` with `mcp-publisher` after the npm package is live).

```bash
docker build -t compendrix-mcp .
printf '%s\n%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | docker run --rm -i compendrix-mcp
```


## Registry status

- **Glama:** listed (release 0.1.0), Dockerfile-based build.
- **Official MCP Registry:** `server.json` in this repo validates against the
  official schema (`io.github.compendrix/compendrix-mcp`). Publishing requires
  the npm package `compendrix-mcp` to exist first, then `mcp-publisher publish`
  with GitHub OAuth as the `compendrix` account.
- **Smithery:** `smithery.yaml` in this repo (stdio, optional `EVM_PRIVATE_KEY`).
  Listing is submitted from the Smithery dashboard with the GitHub account.
