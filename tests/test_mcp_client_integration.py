"""Exercise the real Streamable HTTP MCP endpoint with the official Python client.

Runs only when BLENDER_BIN points to an installed Blender executable.
The server is bound to loopback, uses a temporary token/output directory,
and is shut down even when an assertion fails.
"""
import asyncio
import os
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
import uvicorn
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

import sys

SERVER_DIR = Path(__file__).resolve().parents[1] / "blender-remote-mcp"
sys.path.insert(0, str(SERVER_DIR))
import server  # noqa: E402

BLENDER_PATH = Path(os.environ.get("BLENDER_BIN", str(server.BLENDER)))


@unittest.skipUnless(BLENDER_PATH.is_file(), "Blender binary is not installed")
class MCPClientIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def test_authenticated_client_discovers_tools_and_runs_blender_flow(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "output"
            token_file = root / "token"
            token = "integration-test-token-not-for-reuse"
            token_file.write_text(token, encoding="utf-8")
            token_file.chmod(0o600)

            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]

            with (
                patch.object(server, "BLENDER", BLENDER_PATH),
                patch.object(server, "OUTPUT", output),
                patch.object(server, "TOKEN_FILE", token_file),
            ):
                config = uvicorn.Config(
                    server.app,
                    host="127.0.0.1",
                    port=port,
                    log_level="error",
                    lifespan="on",
                )
                web_server = uvicorn.Server(config)
                server_task = asyncio.create_task(web_server.serve())
                base_url = f"http://127.0.0.1:{port}"
                mcp_url = f"{base_url}/mcp"

                try:
                    for _ in range(100):
                        if web_server.started:
                            break
                        if server_task.done():
                            await server_task
                        await asyncio.sleep(0.1)
                    self.assertTrue(web_server.started, "MCP HTTP server did not start")

                    async with httpx.AsyncClient(timeout=5) as http:
                        denied = await http.get(mcp_url)
                    self.assertEqual(denied.status_code, 401)

                    async with streamablehttp_client(
                        mcp_url,
                        headers={"Authorization": f"Bearer {token}"},
                    ) as (read_stream, write_stream, _):
                        async with ClientSession(read_stream, write_stream) as session:
                            await session.initialize()
                            tools = await session.list_tools()
                            names = {tool.name for tool in tools.tools}
                            self.assertTrue({
                                "blender_status",
                                "create_starter_scene",
                                "build_blender_scene",
                                "render_saved_scene",
                                "list_blender_outputs",
                            }.issubset(names))

                            status = await session.call_tool("blender_status", {})
                            self.assertFalse(status.isError, str(status.content))

                            starter = await session.call_tool(
                                "create_starter_scene",
                                {
                                    "scene_name": "MCP integration scene",
                                    "cube_count": 2,
                                    "include_sphere": True,
                                },
                            )
                            self.assertFalse(starter.isError, str(starter.content))
                            self.assertTrue((output / "scene.blend").is_file())

                            custom = await session.call_tool(
                                "build_blender_scene",
                                {
                                    "scene_name": "MCP custom scene",
                                    "objects": [
                                        {"type": "cube", "name": "MCP Cube"},
                                        {"type": "text", "name": "MCP Label", "text": "MCP pass"},
                                    ],
                                    "render": False,
                                    "resolution": 360,
                                },
                            )
                            self.assertFalse(custom.isError, str(custom.content))

                            rendered = await session.call_tool(
                                "render_saved_scene", {"resolution": 360}
                            )
                            self.assertFalse(rendered.isError, str(rendered.content))
                            self.assertTrue((output / "render.png").is_file())
                            self.assertGreater((output / "render.png").stat().st_size, 0)

                            listed = await session.call_tool("list_blender_outputs", {})
                            self.assertFalse(listed.isError, str(listed.content))
                            self.assertTrue((output / "scene.blend").is_file())
                            self.assertTrue((output / "render.png").is_file())
                finally:
                    web_server.should_exit = True
                    try:
                        await asyncio.wait_for(server_task, timeout=15)
                    except asyncio.TimeoutError:
                        web_server.force_exit = True
                        await asyncio.wait_for(server_task, timeout=5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
