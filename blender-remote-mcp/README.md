# Blender Remote MCP (Codespaces)

A small authenticated Streamable HTTP MCP server that drives Blender in background mode.
It exposes a limited set of fixed tools; it does not expose arbitrary Python execution.

## Requirements

- GitHub Codespaces (Linux x86_64)
- Blender 5.3.0 extracted at `~/apps/blender-5.3.0-linux-x64/blender`
- Python 3.10+
- A private bearer token file at `~/.config/blender-mcp/token`

## Install and run

From the repository root:

```bash
python3 -m venv .venv-mcp
source .venv-mcp/bin/activate
python -m pip install --upgrade pip
python -m pip install -r blender-remote-mcp/requirements.txt
mkdir -p "$HOME/.config/blender-mcp"
python3 -c 'import secrets,pathlib; p=pathlib.Path.home()/".config/blender-mcp/token"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(secrets.token_urlsafe(32)); p.chmod(0o600); print("Bearer token created at",p)'
cat "$HOME/.config/blender-mcp/token"
python blender-remote-mcp/server.py
```

Copy the token directly from the terminal into Claude's connector API-key field. Do not paste it into chat or commit it to GitHub.

## Tools

- `blender_status`
- `create_starter_scene`
- `render_saved_scene`
- `list_blender_outputs`

The server listens on port 8000 and exposes MCP at `/mcp`, plus an unauthenticated non-sensitive `/health` check.

## Codespaces port forwarding

Forward port 8000. The forwarded port must be HTTPS and reachable by Anthropic's cloud. Keep the MCP port protected by the bearer token; never use an unauthenticated public port. Claude's custom connector requires a publicly reachable HTTPS server on standard port 443. A Codespaces forwarded HTTPS URL normally provides this.

Codespaces can stop due to inactivity, so the connector is unavailable while the Codespace or server is stopped.

## Data

Generated `.blend` and render files are stored in the repository's `output/` directory. Commit or download project files if you need a durable backup. The token file is outside the repository in the Codespace home directory.
