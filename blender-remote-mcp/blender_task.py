"""Internal, fixed-operation Blender script. Do not expose arbitrary Python execution."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
config = json.loads(Path(args[0]).read_text(encoding="utf-8"))
action = config["action"]
out = Path(config["output_dir"])
out.mkdir(parents=True, exist_ok=True)

if action == "create_scene":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world.color = (0.08, 0.08, 0.08)

    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, -0.6))
    floor = bpy.context.object
    floor.name = "Ground"

    for i in range(config["cube_count"]):
        x = (i - (config["cube_count"] - 1) / 2) * 2.2
        bpy.ops.mesh.primitive_cube_add(size=1.5, location=(x, 0, 0.25))
        cube = bpy.context.object
        cube.name = f"Cube_{i + 1}"
        cube.rotation_euler[2] = 0.15 * i
        bevel = cube.modifiers.new("Soft edges", "BEVEL")
        bevel.width = 0.08
        bevel.segments = 3
        cube.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

    if config["include_sphere"]:
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32, ring_count=16, radius=0.85,
            location=(0, 0, 1.15)
        )
        sphere = bpy.context.object
        sphere.name = "Sphere"
        for polygon in sphere.data.polygons:
            polygon.use_smooth = True

    bpy.ops.object.camera_add(location=(8, -12, 8))
    camera = bpy.context.object
    camera.name = "Camera"
    direction = Vector((0, 0, 0.2)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 50
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(1, -5, 8))
    key = bpy.context.object
    key.name = "Key Light"
    key.data.energy = 1600
    key.data.shape = "DISK"
    key.data.size = 6
    key.rotation_euler = (0.25, 0, 0.15)

    bpy.ops.object.light_add(type="AREA", location=(-5, 2, 4))
    fill = bpy.context.object
    fill.name = "Fill Light"
    fill.data.energy = 700
    fill.data.size = 5
    fill.rotation_euler = (0.5, 0, -0.7)

    scene.render.filepath = str(out / "render.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"))
    print("SCENE_CREATED", config["scene_name"], "OBJECTS", len(scene.objects))

elif action == "render_scene":
    blend_file = out / "scene.blend"
    if not blend_file.is_file():
        raise RuntimeError("No saved scene found. Call create_starter_scene first.")
    bpy.ops.wm.open_mainfile(filepath=str(blend_file))
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = int(config["resolution"])
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out / "render.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER_SAVED", out / "render.png")

else:
    raise RuntimeError("Unsupported Blender task")
