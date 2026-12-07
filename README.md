# qBittorrent MCP Server

An MCP (Model Context Protocol) server that exposes the qBittorrent WebUI API as tools for AI assistants. Built on the [mcp Python SDK](https://github.com/modelcontextprotocol/python-sdk) v2 (`MCPServer`), running over stdio.

## Requirements

- Python >= 3.11
- [uv](https://docs.astral.sh/uv/)
- A reachable qBittorrent WebUI (e.g. `http://192.168.1.10:8080`)

## Setup

```bash
uv sync
cp .env.dist .env   # then edit .env with your real credentials
```

## Configuration

Credentials are read in this order: shell environment variables, then the `.env` file at the project root (loaded via `python-dotenv`), then hardcoded defaults.

| Variable | Default | Description |
|---|---|---|
| `QBITTORRENT_HOST` | `http://127.0.0.1:8080` | WebUI base URL |
| `QBITTORRENT_USERNAME` | `admin` | WebUI username |
| `QBITTORRENT_PASSWORD` | `adminadmin` | WebUI password |

`.env` is gitignored; `.env.dist` only contains safe placeholders. Never commit real credentials.

## Tools (15)

### Torrent management
- `add_torrent` — add a torrent (URL or local file) to qBittorrent
- `delete_torrent` — delete a torrent (optionally its files too)
- `pause_torrent` / `resume_torrent` — pause or resume a torrent
- `get_torrent_list` — list all torrents
- `search_torrents` — search for torrents on plugin sites (pattern, category, max size, pagination)

### Trackers and tags
- `get_torrent_trackers` — get the tracker list of a torrent
- `add_trackers_to_torrent` — add trackers to a torrent
- `add_torrent_tags` — add tags to a torrent

### Speed and priority
- `set_global_download_limit` / `set_global_upload_limit` — global speed limits (KiB/s)
- `set_torrent_download_limit` / `set_torrent_upload_limit` — per-torrent speed limits
- `set_file_priority` — set the download priority of a file inside a torrent

### System
- `get_application_version` — qBittorrent application version

## Running

```bash
uv run main.py
```

The server speaks MCP over stdio; it is meant to be launched by an MCP client, not used interactively.

## Testing

End-to-end integration test: spawns the server over stdio like a real MCP client, lists the tools, and calls `get_application_version` to prove authentication works.

```bash
uv run python tests/test_server.py
```

Expected output ends with `[OK] MCP server operational and authenticated.`

## Registering the server in an MCP client

Example stdio registration (no secrets — credentials come from `.env`):

```json
{
  "mcpServers": {
    "qbittorrent": {
      "command": "uv",
      "args": ["--directory", "/path/to/qbittorrent-mcp-server", "run", "main.py"]
    }
  }
}
```

`--directory <project root>` is required: it sets the server's working directory so `load_dotenv()` finds `.env`.

## Project structure

- `main.py` — MCP server: tool definitions and configuration
- `api.py` — qBittorrent WebUI API client (httpx)
- `tests/test_server.py` — end-to-end integration test
- `.env.dist` — configuration template (placeholders only)
