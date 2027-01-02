# Blender Remote MCP beta testing

This guide is for people who want to test the experimental Blender Remote MCP server and report reproducible results. It is not a production deployment guide.

## Before you start

- Use a disposable Linux x86_64 environment (for example, a temporary development container).
- Install the Blender version listed in the root README, or set `BLENDER_BIN` to your Blender executable.
- Do not expose the server to the public internet. Keep its port private to your development environment.
- Never share your bearer token, token file, or unredacted environment details in an issue.

## Install and run checks

From the repository root:

```bash
python3 -m venv .venv-mcp
source .venv-mcp/bin/activate
python -m pip install -r blender-remote-mcp/requirements.txt
python -m unittest discover -s tests -v
python -m compileall -q blender-remote-mcp
```

## Configure a private token

```bash
mkdir -p "$HOME/.config/blender-mcp"
python3 -c 'import secrets,pathlib; p=pathlib.Path.home()/".config/blender-mcp/token"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(secrets.token_urlsafe(32)); p.chmod(0o600)'
```

The server also checks the token file before using it. On POSIX systems, group-readable or world-readable token files are rejected; keep the file mode at `0600`. On platforms without POSIX permission bits, this specific mode check is skipped, so protect the token using the platform's account and file-access controls. Empty or unreadable token files are rejected. The token is never included in the error response.

Start the server in the same private environment:

```bash
python blender-remote-mcp/server.py
```

The server listens on port 8000 and binds to `127.0.0.1` by default. For a private development container that requires a forwarded listener, explicitly set `BLENDER_MCP_HOST=0.0.0.0` before starting it, and keep the forwarded port private. Never expose the service publicly. The unauthenticated `/health` endpoint only reports service status; MCP requests require the bearer token.

## Suggested smoke-test sequence

Using an MCP-compatible client configured to connect to your private server:

1. Call `blender_status` and confirm the Blender version is reported.
2. Call `create_starter_scene` with a small cube count.
3. Call `list_blender_outputs` and confirm that `scene.blend` exists.
4. Call `render_saved_scene` at resolution 360.
5. Confirm that `render.png` is created and can be opened.
6. Try one invalid input (for example, an unsupported resolution) and confirm the server rejects it with a validation error.

Do not include tokens, private URLs, or personal data in test reports.

## Report a result

When opening an issue, include:

- Operating system and architecture
- Blender version
- Python version
- Which tool call you tested
- Expected result and actual result
- Relevant error text with secrets and private paths removed
- Whether the problem is reproducible

Please distinguish between tests you personally ran and tests that only passed in CI. A report that a test was not run is useful too.
