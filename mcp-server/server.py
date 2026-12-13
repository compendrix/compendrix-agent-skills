#!/usr/bin/env python3
"""Compendrix MCP server (stdio, JSON-RPC 2.0).

Exposes the Compendrix x402 micro-APIs as MCP tools. Payment is automatic
when EVM_PRIVATE_KEY is set (agent wallet with USDC on Base). Without a key,
paid tools return the HTTP 402 payment requirements so the operator can fund
a wallet. No key is ever sent anywhere except used locally to sign payments.
"""
import asyncio
import json
import os
import sys

import httpx

API = os.environ.get("COMPENDRIX_API", "https://api.compendrix.com")

TOOLS = [
    {
        "name": "catalog",
        "description": "List Compendrix paid endpoints and prices (free).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "web_to_markdown",
        "description": "Extract clean Markdown + metadata from a public URL or PDF. Costs $0.005 USDC via x402.",
        "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
    },
    {
        "name": "domain_audit",
        "description": "Technical audit of a domain: DNS, SPF/DMARC, TLS, security headers, stack. Costs $0.010 USDC via x402.",
        "inputSchema": {"type": "object", "properties": {"domain": {"type": "string"}}, "required": ["domain"]},
    },
    {
        "name": "seo_schema",
        "description": "SEO/OpenGraph/JSON-LD structure, headings, broken internal links and score for a URL. Costs $0.008 USDC via x402.",
        "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
    },
    {
        "name": "email_verify",
        "description": "Verify an email address: RFC syntax, free/disposable provider detection, MX/SPF/DMARC DNS checks, deliverability score. Costs $0.003 USDC via x402.",
        "inputSchema": {"type": "object", "properties": {"email": {"type": "string"}}, "required": ["email"]},
    },
]

ROUTES = {
    "web_to_markdown": "/v1/web-to-markdown",
    "domain_audit": "/v1/domain-audit",
    "seo_schema": "/v1/seo-schema",
    "email_verify": "/v1/email-verify",
}


async def call_paid(path: str, payload: dict) -> dict:
    key = os.environ.get("EVM_PRIVATE_KEY")
    if not key:
        async with httpx.AsyncClient(timeout=30) as http:
            resp = await http.post(API + path, json=payload)
        return {
            "error": "EVM_PRIVATE_KEY not set; payment required",
            "status": resp.status_code,
            "payment_requirements": resp.text[:2000],
            "hint": "Fund an agent wallet with USDC on Base and set EVM_PRIVATE_KEY.",
        }
    from eth_account import Account
    from x402 import x402Client
    from x402.http.clients import x402HttpxClient
    from x402.mechanisms.evm.exact import register_exact_evm_client
    from x402.mechanisms.evm.signers import EthAccountSigner

    account = Account.from_key(key)
    client = x402Client()
    register_exact_evm_client(client, EthAccountSigner(account))
    async with x402HttpxClient(client) as http:
        resp = await http.post(API + path, json=payload, timeout=60)
    try:
        return resp.json()
    except Exception:
        return {"status": resp.status_code, "body": resp.text[:4000]}


async def call_tool(name: str, args: dict) -> dict:
    if name == "catalog":
        async with httpx.AsyncClient(timeout=30) as http:
            resp = await http.get(API + "/v1/catalog")
        return resp.json()
    if name in ROUTES:
        return await call_paid(ROUTES[name], args)
    return {"error": f"unknown tool {name}"}


def reply(id_, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": id_, "result": result}) + "\n")
    sys.stdout.flush()


async def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        method = msg.get("method")
        id_ = msg.get("id")
        if method == "initialize":
            reply(id_, {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "compendrix", "version": "1.0.0"},
            })
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            reply(id_, {"tools": TOOLS})
        elif method == "tools/call":
            params = msg.get("params", {})
            result = await call_tool(params.get("name", ""), params.get("arguments", {}))
            reply(id_, {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]})
        elif id_ is not None:
            reply(id_, {})


if __name__ == "__main__":
    asyncio.run(main())
