from __future__ import annotations

import hmac
import json
import math
import os
import stat
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route
import uvicorn

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"
BLENDER = Path(os.environ.get(
    "BLENDER_BIN",
    str(Path.home() / "apps/blender-5.3.0-linux-x64/blender")
))
HOST = os.environ.get("BLENDER_MCP_HOST", "127.0.0.1")
TOKEN_FILE = Path.home() / ".config/blender-mcp/token"
SCRIPT_FILE = Path(__file__).with_name("blender_task.py")

mcp = FastMCP("Blender Remote", stateless_http=True, json_response=True)


def _is_authorized(expected: str, supplied: str) -> bool:
    """Compare a bearer credential without ordinary early-exit string equality."""
    if not expected:
        return False
    try:
        supplied_bytes = supplied.encode("utf-8")
        expected_bytes = f"Bearer {expected}".encode("utf-8")
    except (AttributeError, UnicodeError):
        return False
    return hmac.compare_digest(supplied_bytes, expected_bytes)



def _read_private_token_file(path: Path) -> str:
    """Read the bearer token, rejecting group/world-readable POSIX files."""
    try:
        file_stat = path.stat()
    except OSError:
        raise
    if os.name == "posix" and file_stat.st_mode & (stat.S_IRGRP | stat.S_IROTH):
        raise PermissionError("token file permissions are too broad")
    token = path.read_text(encoding="utf-8").strip()
    if not token:
        raise ValueError("token file is empty")
    return token


def _validate_scene_name(scene_name: Any) -> str:
    if not isinstance(scene_name, str) or not scene_name.strip() or len(scene_name) > 80:
        raise ValueError("scene_name must be 1-80 non-whitespace characters")
    return scene_name


def _validate_resolution(resolution: Any) -> int:
    if isinstance(resolution, bool) or not isinstance(resolution, int) or resolution not in (360, 720, 1080):
        raise ValueError("resolution must be 360, 720, or 1080")
    return resolution


def _validate_boolean(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{field} must be a boolean")
    return value


def _is_finite_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except (OverflowError, TypeError):
        return False


def _validate_objects(objects: Any) -> list[dict[str, Any]]:
    if not isinstance(objects, list) or not 1 <= len(objects) <= 50:
        raise ValueError("objects must contain between 1 and 50 items")
    allowed_types = {"cube", "sphere", "cylinder", "cone", "torus", "monkey", "plane", "text"}
    allowed_fields = {"type", "name", "location", "scale", "rotation", "color", "text"}
    for obj in objects:
        if not isinstance(obj, dict):
            raise ValueError("each object must be an object description")
        if set(obj) - allowed_fields:
            raise ValueError("object description contains unsupported fields")
        kind = obj.get("type")
        if not isinstance(kind, str) or kind not in allowed_types:
            raise ValueError(f"Unsupported object type: {kind}")
        for field, size in (("location", 3), ("scale", 3), ("rotation", 3), ("color", 4)):
            if field in obj:
                values = obj[field]
                if (not isinstance(values, list) or len(values) != size
                        or any(not _is_finite_number(v) for v in values)):
                    raise ValueError(f"{field} must be a list of {size} finite numbers")
                if field == "scale" and any(not 0.001 <= abs(v) <= 1000 for v in values):
                    raise ValueError("scale components must have an absolute value from 0.001 to 1000")
                if field in {"location", "rotation"} and any(abs(v) > 10000 for v in values):
                    raise ValueError(f"{field} components must be within -10000 and 10000")
        if "color" in obj and any(not 0 <= v <= 1 for v in obj["color"]):
            raise ValueError("color components must be between 0 and 1")
        if "name" in obj and (
            not isinstance(obj["name"], str) or not obj["name"].strip() or len(obj["name"]) > 80
        ):
            raise ValueError("object names must be 1-80 non-whitespace characters")
        if "text" in obj:
            if kind != "text":
                raise ValueError("text is only valid for text objects")
            if not isinstance(obj["text"], str) or len(obj["text"]) > 200:
                raise ValueError("text must be a string of 200 characters or fewer")
    return objects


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
             "--python-exit-code", "1", "--python", str(SCRIPT_FILE),
             "--", str(config_path)],
            cwd=str(ROOT), capture_output=True, text=True,
            timeout=timeout, check=False,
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
    """Create a simple starter scene and save output/scene.blend."""
    scene_name = _validate_scene_name(scene_name)
    if isinstance(cube_count, bool) or not isinstance(cube_count, int) or not 1 <= cube_count <= 10:
        raise ValueError("cube_count must be an integer between 1 and 10")
    include_sphere = _validate_boolean(include_sphere, "include_sphere")
    return _run_task({
        "action": "create_scene", "scene_name": scene_name,
        "cube_count": cube_count, "include_sphere": bool(include_sphere),
        "output_dir": str(OUTPUT),
    })


@mcp.tool()
def build_blender_scene(scene_name: str, objects: list[dict[str, Any]],
                        render: bool = True, resolution: int = 720) -> str:
    """Build a custom Blender scene from structured primitive/object descriptions, assign materials, add camera and lights, save a .blend file, and optionally render a PNG. Object types: cube, sphere, cylinder, cone, torus, monkey, plane, text. Each object may include name, location [x,y,z], scale [x,y,z], rotation [x,y,z] in radians, and color [r,g,b,a] in 0..1."""
    scene_name = _validate_scene_name(scene_name)
    objects = _validate_objects(objects)
    render = _validate_boolean(render, "render")
    resolution = _validate_resolution(resolution)
    return _run_task({
        "action": "build_scene", "scene_name": scene_name,
        "objects": objects, "render": render, "resolution": resolution,
        "output_dir": str(OUTPUT),
    }, timeout=300)


@mcp.tool()
def render_saved_scene(resolution: int = 720) -> str:
    """Render output/scene.blend to output/render.png. Resolution may be 360, 720, or 1080."""
    resolution = _validate_resolution(resolution)
    return _run_task({
        "action": "render_scene", "resolution": resolution,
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
            expected = _read_private_token_file(TOKEN_FILE)
        except (OSError, ValueError):
            return JSONResponse({"error": "server token is not configured or has unsafe permissions"}, status_code=503)
        supplied = request.headers.get("authorization", "")
        if not _is_authorized(expected, supplied):
            return JSONResponse({"error": "unauthorized"}, status_code=401)
        return await call_next(request)


app = mcp.streamable_http_app()
app.add_middleware(ApiKeyMiddleware)
app.router.routes.append(Route("/health", health, methods=["GET"]))


if __name__ == "__main__":
    if not TOKEN_FILE.is_file():
        raise SystemExit(f"Create a private bearer token file first: {TOKEN_FILE}")
    uvicorn.run(app, host=HOST, port=8000, log_level="info")
