from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse
from starlette.routing import Route
import uvicorn

ROOT = Path("/workspaces/My-chatgpt-skill")
OUTPUT = ROOT / "output"
BLENDER = Path(os.environ.get(
    "BLENDER_BIN",
    str(Path.home() / "apps/blender-5.3.0-linux-x64/blender")
))
TOKEN_FILE = Path.home() / ".config/blender-mcp/token"
SCRIPT_FILE = Path(__file__).with_name("blender_task.py")

mcp = FastMCP("Blender Remote", stateless_http=True, json_response=True)


def _run_task(payload: dict[str, Any], timeout: int = 180) -> str:
    if not BLENDER.is_file():
        raise RuntimeError(f"Blender executable not found: {BLENDER}")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", encoding="utf-8", delete=False
    ) as handle:
        json.dump(payload, handle)
        config_path = Path(handle.name)
    try:
        result = subprocess.run(
            [str(BLENDER), "--background", "--factory-startup",
             "--python", str(SCRIPT_FILE), "--", str(config_path)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        output = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0:
            raise RuntimeError(output[-6000:] or f"Blender exited with {result.returncode}")
        return output[-3000:] or "Blender task completed."
    finally:
        config_path.unlink(missing_ok=True)


@mcp.tool()
def blender_status() -> str:
    """Check Blender version and whether the output folder is ready."""
    result = subprocess.run(
        [str(BLENDER), "--version"], capture_output=True, text=True, timeout=20
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2000:])
    OUTPUT.mkdir(parents=True, exist_ok=True)
    return result.stdout.splitlines()[0] + f"\nOutput folder: {OUTPUT}"


@mcp.tool()
def create_starter_scene(scene_name: str = "Claude Starter Scene",
                         cube_count: int = 3,
                         include_sphere: bool = True) -> str:
    """Create a simple, safe starter 3D scene and save it as output/scene.blend."""
    if not 1 <= cube_count <= 10:
        raise ValueError("cube_count must be between 1 and 10")
    if len(scene_name) > 80:
        raise ValueError("scene_name must be 80 characters or fewer")
    return _run_task({
        "action": "create_scene",
        "scene_name": scene_name,
        "cube_count": cube_count,
        "include_sphere": bool(include_sphere),
        "output_dir": str(OUTPUT),
    })


@mcp.tool()
def render_saved_scene(resolution: int = 720) -> str:
    """Render output/scene.blend to output/render.png. Resolution may be 360, 720, or 1080."""
    if resolution not in (360, 720, 1080):
        raise ValueError("resolution must be 360, 720, or 1080")
    return _run_task({
        "action": "render_scene",
        "resolution": resolution,
        "output_dir": str(OUTPUT),
    }, timeout=300)


@mcp.tool()
def list_blender_outputs() -> list[str]:
    """List files created in the project's output folder."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    return sorted(p.name for p in OUTPUT.iterdir() if p.is_file())


async def health(_: Request):
    return JSONResponse({"status": "ok", "service": "Blender Remote MCP"})


class ApiKeyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path == "/health":
            return await call_next(request)
        try:
            expected = TOKEN_FILE.read_text(encoding="utf-8").strip()
        except OSError:
            return JSONResponse({"error": "server token is not configured"}, status_code=503)
        supplied = request.headers.get("authorization", "")
        if not expected or supplied != f"Bearer {expected}":
            return JSONResponse({"error": "unauthorized"}, status_code=401)
        return await call_next(request)


app = mcp.streamable_http_app()
app.add_middleware(ApiKeyMiddleware)
app.router.routes.append(Route("/health", health, methods=["GET"]))


if __name__ == "__main__":
    if not TOKEN_FILE.is_file():
        raise SystemExit(
            f"Create a private bearer token file first: {TOKEN_FILE}"
        )
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
