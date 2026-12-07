"""End-to-end integration test for the qBittorrent MCP server.

Launches main.py over stdio (like an MCP client would), connects,
lists the tools, then calls get_application_version to confirm that
authentication and connectivity work.

Credentials are read in this order:
  1. shell environment variables (first), then
  2. the `.env` file at the project root (template: `.env.dist`).

Run from the project root:
    uv run python tests/test_server.py
"""

import asyncio
import os
import sys

from dotenv import load_dotenv
from mcp import Client, StdioServerParameters


async def main() -> int:
    # Project root = two levels up from this file (tests/ -> root)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Load `.env` if present. Does NOT override vars already set in the shell.
    load_dotenv(os.path.join(project_root, ".env"))

    host = os.environ.get("QBITTORRENT_HOST", "http://127.0.0.1:8080")
    username = os.environ.get("QBITTORRENT_USERNAME", "admin")
    password = os.environ.get("QBITTORRENT_PASSWORD")

    if not password:
        print("ERROR: QBITTORRENT_PASSWORD is not set.")
        print("       Copy `.env.dist` to `.env` and fill in the values,")
        print("       or export the variables in your shell.")
        return 2

    print(f"[*] Target WebUI : {host} (user: {username})")

    server_params = StdioServerParameters(
        command="uv",
        args=["--directory", project_root, "run", "main.py"],
        # Pass credentials explicitly to the child server process,
        # so it does not depend on stdio environment inheritance.
        env={
            "QBITTORRENT_HOST": host,
            "QBITTORRENT_USERNAME": username,
            "QBITTORRENT_PASSWORD": password,
        },
    )

    # SDK v2: Client(params) replaces stdio_client + ClientSession + initialize().
    async with Client(server_params) as client:
        # 1) List tools -> confirms the server started.
        tools = (await client.list_tools()).tools
        names = sorted(t.name for t in tools)
        print(f"[*] Server exposes {len(names)} tools :")
        for n in names:
            print(f"      - {n}")

        # 2) Call a read-only tool that requires login.
        print("[*] Calling get_application_version ...")
        result = await client.call_tool("get_application_version", {})
        text = "".join(c.text for c in result.content if hasattr(c, "text"))
        print(f"[+] qBittorrent version : {text.strip()}")

        ok = bool(text.strip()) and not text.strip().lower().startswith(
            ("login failed", "error", "failed")
        )
        if ok:
            print("[OK] MCP server operational and authenticated.")
            return 0
        print("[FAIL] get_application_version did not return a version.")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))