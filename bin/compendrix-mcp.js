#!/usr/bin/env node
// Lightweight launcher: runs the Python MCP server (stdio) so the package
// can be published to npm and started with `npx compendrix-mcp`.
const { spawn } = require("child_process");
const path = require("path");

const server = path.join(__dirname, "..", "mcp-server", "server.py");
const python = process.env.PYTHON || "python3";
const child = spawn(python, [server], { stdio: "inherit", env: process.env });
child.on("exit", (code) => process.exit(code ?? 0));
child.on("error", (err) => {
  console.error(`compendrix-mcp: failed to start ${python}: ${err.message}`);
  console.error("Install Python 3.10+ and: pip install \"x402[httpx,evm]\" eth-account httpx");
  process.exit(1);
});
