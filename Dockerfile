# Compendrix MCP server (stdio) — Glama / MCP directory image.
# No secrets required: initialize and tools/list work with zero configuration.
# Paid tools use EVM_PRIVATE_KEY (agent wallet with USDC on Base) only if the
# operator provides it at runtime; it is never baked into the image.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN pip install --no-cache-dir "httpx" "eth-account" "x402[httpx,evm]"

COPY mcp-server/server.py /app/mcp-server/server.py
COPY README.md LICENSE /app/

# stdio transport: the MCP client speaks JSON-RPC over stdin/stdout.
ENTRYPOINT ["python", "/app/mcp-server/server.py"]
