import os
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parents[1] / "blender-remote-mcp"
sys.path.insert(0, str(SERVER_DIR))
import server  # noqa: E402


class TaskExecutionTests(unittest.TestCase):
    def test_run_task_removes_temporary_config_after_success(self):
        with tempfile.TemporaryDirectory() as directory:
            blender = Path(directory) / "blender"
            blender.touch()
            output = Path(directory) / "output"
            with patch.object(server, "BLENDER", blender), patch.object(server, "OUTPUT", output), patch.object(
                server.subprocess, "run"
            ) as run:
                run.return_value.stdout = "render complete"
                run.return_value.stderr = ""
                run.return_value.returncode = 0
                result = server._run_task({"action": "test"})
                config_path = Path(run.call_args.args[0][-1])
                self.assertEqual(result, "render complete")
                self.assertFalse(config_path.exists())
                self.assertTrue(output.is_dir())

    def test_run_task_removes_temporary_config_after_subprocess_error(self):
        with tempfile.TemporaryDirectory() as directory:
            blender = Path(directory) / "blender"
            blender.touch()
            with patch.object(server, "BLENDER", blender), patch.object(server, "OUTPUT", Path(directory) / "output"), patch.object(
                server.subprocess, "run", side_effect=OSError("process failed")
            ) as run:
                with self.assertRaisesRegex(OSError, "process failed"):
                    server._run_task({"action": "test"})
                config_path = Path(run.call_args.args[0][-1])
                self.assertFalse(config_path.exists())


class ToolInputTests(unittest.TestCase):
    def test_starter_scene_rejects_invalid_inputs_before_running_blender(self):
        with patch.object(server, "_run_task") as run:
            with self.assertRaises(ValueError):
                server.create_starter_scene(cube_count=True)
            with self.assertRaises(ValueError):
                server.create_starter_scene(include_sphere="false")
            run.assert_not_called()

    def test_build_scene_rejects_invalid_render_and_resolution(self):
        with patch.object(server, "_run_task") as run:
            with self.assertRaises(ValueError):
                server.build_blender_scene("Test", [{"type": "cube"}], render="false")
            with self.assertRaises(ValueError):
                server.build_blender_scene("Test", [{"type": "cube"}], resolution=True)
            run.assert_not_called()


class AuthenticationTests(unittest.TestCase):

    def test_private_token_file_is_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            token_file = Path(directory) / "token"
            token_file.write_text("secret-token", encoding="utf-8")
            if os.name == "posix":
                token_file.chmod(0o600)
            self.assertEqual(server._read_private_token_file(token_file), "secret-token")

    @unittest.skipUnless(os.name == "posix", "POSIX permission bits are required")
    def test_group_or_world_readable_token_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            token_file = Path(directory) / "token"
            token_file.write_text("secret-token", encoding="utf-8")
            token_file.chmod(0o644)
            with self.assertRaises(PermissionError):
                server._read_private_token_file(token_file)

    def test_empty_token_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            token_file = Path(directory) / "token"
            token_file.write_text("  ", encoding="utf-8")
            if os.name == "posix":
                token_file.chmod(0o600)
            with self.assertRaises(ValueError):
                server._read_private_token_file(token_file)

    def test_accepts_only_the_exact_nonempty_bearer_token(self):
        self.assertTrue(server._is_authorized("secret-token", "Bearer secret-token"))
        self.assertFalse(server._is_authorized("secret-token", "secret-token"))
        self.assertFalse(server._is_authorized("secret-token", "Bearer wrong-token"))
        self.assertFalse(server._is_authorized("", "Bearer secret-token"))
        self.assertFalse(server._is_authorized("secret-token", "Bearer wrong-🔒"))


class SceneValidationTests(unittest.TestCase):
    def test_accepts_valid_scene_name(self):
        self.assertEqual(server._validate_scene_name("Test scene"), "Test scene")

    def test_rejects_blank_or_non_string_scene_name(self):
        for value in ("", "   ", None, 42):
            with self.subTest(value=value), self.assertRaises(ValueError):
                server._validate_scene_name(value)

    def test_resolution_accepts_supported_integer_values(self):
        for value in (360, 720, 1080):
            self.assertEqual(server._validate_resolution(value), value)

    def test_resolution_rejects_bool_and_unsupported_values(self):
        for value in (True, 480, "720", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                server._validate_resolution(value)

    def test_accepts_valid_object_description(self):
        objects = [{"type": "cube", "location": [0, 1, 2], "color": [0.1, 0.2, 0.3, 1]}]
        self.assertEqual(server._validate_objects(objects), objects)

    def test_boolean_options_require_actual_booleans(self):
        with self.assertRaises(ValueError):
            server._validate_boolean("false", "render")
        self.assertIs(server._validate_boolean(False, "render"), False)

    def test_rejects_invalid_object_shapes_and_numeric_values(self):
        invalid = (
            [None],
            [{"type": "unknown"}],
            [{"type": ["cube"]}],
            [{"type": {"kind": "cube"}}],
            [{"type": "cube", "location": [0, float("nan"), 0]}],
            [{"type": "cube", "location": [0, 10**10000, 0]}],
            [{"type": "cube", "scale": [1, True, 1]}],
            [{"type": "cube", "color": [0, 0, 0, 2]}],
            [{"type": "text", "text": "x" * 201}],
            [{"type": "cube", "unexpected": "ignored"}],
            [{"type": "cube", "scale": [1, 0, 1]}],
            [{"type": "cube", "location": [0, 10001, 0]}],
            [{"type": "cube", "name": "   "}],
            [{"type": "cube", "text": "not a text object"}],
        )
        for objects in invalid:
            with self.subTest(objects=objects), self.assertRaises(ValueError):
                server._validate_objects(objects)



class AuthenticationMiddlewareTests(unittest.IsolatedAsyncioTestCase):
    @staticmethod
    def make_request(path="/mcp", authorization=None):
        headers = []
        if authorization is not None:
            headers.append((b"authorization", authorization.encode("utf-8")))
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": path,
            "raw_path": path.encode("ascii"),
            "query_string": b"",
            "headers": headers,
            "server": ("testserver", 80),
            "client": ("127.0.0.1", 12345),
        }
        return server.Request(scope)

    async def test_rejects_request_when_token_file_is_missing(self):
        middleware = server.ApiKeyMiddleware(app=None)
        request = self.make_request(authorization="Bearer secret-token")
        with patch.object(server, "_read_private_token_file") as patcher:
            patcher.side_effect = OSError("missing")
            response = await middleware.dispatch(request, lambda _: self.fail("request must not pass"))
        self.assertEqual(response.status_code, 503)

    async def test_rejects_invalid_bearer_token(self):
        middleware = server.ApiKeyMiddleware(app=None)
        request = self.make_request(authorization="Bearer wrong-token")
        with patch.object(server, "_read_private_token_file", return_value="secret-token"):
            response = await middleware.dispatch(request, lambda _: self.fail("request must not pass"))
        self.assertEqual(response.status_code, 401)

    async def test_accepts_valid_bearer_token(self):
        middleware = server.ApiKeyMiddleware(app=None)
        request = self.make_request(authorization="Bearer secret-token")
        async def next_handler(_):
            from starlette.responses import Response
            return Response("ok", status_code=200)
        with patch.object(server, "_read_private_token_file", return_value="secret-token"):
            response = await middleware.dispatch(request, next_handler)
        self.assertEqual(response.status_code, 200)

    async def test_health_endpoint_bypasses_token_check(self):
        middleware = server.ApiKeyMiddleware(app=None)
        request = self.make_request(path="/health")
        async def next_handler(_):
            from starlette.responses import Response
            return Response("ok", status_code=200)
        with patch.object(server, "_read_private_token_file") as token_reader:
            response = await middleware.dispatch(request, next_handler)
            token_reader.assert_not_called()
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
