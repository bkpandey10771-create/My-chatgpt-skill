"""End-to-end tests that run only when BLENDER_BIN points to a Blender executable."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys

SERVER_DIR = Path(__file__).resolve().parents[1] / "blender-remote-mcp"
sys.path.insert(0, str(SERVER_DIR))
import server  # noqa: E402

BLENDER_PATH = Path(os.environ.get("BLENDER_BIN", str(server.BLENDER)))


@unittest.skipUnless(BLENDER_PATH.is_file(), "Blender binary is not installed")
class BlenderIntegrationTests(unittest.TestCase):
    def test_create_scene_and_render_saved_scene(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output"
            with patch.object(server, "BLENDER", BLENDER_PATH), patch.object(server, "OUTPUT", output):
                create_log = server.create_starter_scene(
                    scene_name="CI integration scene",
                    cube_count=2,
                    include_sphere=True,
                )
                self.assertIn("SCENE_CREATED", create_log)
                self.assertIn("CI integration scene", create_log)
                self.assertTrue((output / "scene.blend").is_file())

                render_log = server.render_saved_scene(resolution=360)
                self.assertIn("RENDER_SAVED", render_log)
                render_file = output / "render.png"
                self.assertTrue(render_file.is_file())
                self.assertGreater(render_file.stat().st_size, 0)

    def test_build_custom_scene_and_render(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output"
            with patch.object(server, "BLENDER", BLENDER_PATH), patch.object(server, "OUTPUT", output):
                log = server.build_blender_scene(
                    "CI custom scene",
                    [
                        {"type": "cube", "name": "CI Cube", "color": [0.2, 0.5, 0.8, 1]},
                        {"type": "text", "name": "CI Label", "text": "CI pass", "location": [0, 0, 2]},
                    ],
                    render=True,
                    resolution=360,
                )
                self.assertIn("CUSTOM_SCENE_SAVED", log)
                self.assertIn("CI custom scene", log)
                self.assertTrue((output / "scene.blend").is_file())
                render_file = output / "render.png"
                self.assertTrue(render_file.is_file())
                self.assertGreater(render_file.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
