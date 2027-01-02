"""Fixed, validated Blender operations. No arbitrary shell or Python execution."""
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


def set_material(obj, color):
    mat = bpy.data.materials.new(name=f"{obj.name}_Material")
    mat.diffuse_color = tuple(color)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = tuple(color)
        bsdf.inputs["Roughness"].default_value = 0.38
    obj.data.materials.append(mat)


def add_object(spec):
    kind = spec["type"]
    loc = spec.get("location", [0, 0, 0])
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=2, location=loc)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=loc)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=2, location=loc)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=1, radius2=0, depth=2, location=loc)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12, location=loc)
    elif kind == "monkey":
        bpy.ops.mesh.primitive_monkey_add(location=loc)
    elif kind == "plane":
        bpy.ops.mesh.primitive_plane_add(size=2, location=loc)
    elif kind == "text":
        bpy.ops.object.text_add(location=loc)
        bpy.context.object.data.body = str(spec.get("text", spec.get("name", "Text")))[:200]
    else:
        raise ValueError("Unsupported object type")
    obj = bpy.context.object
    obj.name = str(spec.get("name", kind.title()))[:80]
    obj.scale = spec.get("scale", [1, 1, 1])
    obj.rotation_euler = spec.get("rotation", [0, 0, 0])
    if "color" in spec:
        set_material(obj, spec["color"])
    if kind in {"sphere", "monkey", "torus"} and obj.type == "MESH":
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
    if obj.type == "MESH":
        bevel = obj.modifiers.new("Soft edges", "BEVEL")
        bevel.width = 0.025
        bevel.segments = 2
    return obj


def setup_camera_and_lights(scene):
    bpy.ops.object.camera_add(location=(9, -12, 8))
    camera = bpy.context.object
    camera.name = "Camera"
    direction = Vector((0, 0, 1)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 50
    scene.camera = camera
    bpy.ops.object.light_add(type="AREA", location=(2, -5, 9))
    key = bpy.context.object
    key.name = "Key Light"
    key.data.energy = 1800
    key.data.shape = "DISK"
    key.data.size = 7
    key.rotation_euler = (0.25, 0, 0.15)
    bpy.ops.object.light_add(type="AREA", location=(-5, 3, 5))
    fill = bpy.context.object
    fill.name = "Fill Light"
    fill.data.energy = 900
    fill.data.size = 5
    fill.rotation_euler = (0.5, 0, -0.7)


def configure_render(scene, resolution):
    available_engines = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    if "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in available_engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        raise RuntimeError("This Blender build does not provide a supported Eevee render engine")
    scene.render.resolution_x = 1280
    scene.render.resolution_y = int(resolution)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.08, 0.08, 0.08)
    scene.render.filepath = str(out / "render.png")


if action == "create_scene":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = config["scene_name"]
    configure_render(scene, 720)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, -0.6))
    bpy.context.object.name = "Ground"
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
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.85, location=(0, 0, 1.15))
        for polygon in bpy.context.object.data.polygons:
            polygon.use_smooth = True
    setup_camera_and_lights(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"))
    print("SCENE_CREATED", scene.name, "OBJECTS", len(scene.objects))

elif action == "build_scene":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = config["scene_name"]
    configure_render(scene, config["resolution"])
    for spec in config["objects"]:
        add_object(spec)
    setup_camera_and_lights(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"))
    print("CUSTOM_SCENE_SAVED", scene.name, "OBJECTS", len(scene.objects))
    if config["render"]:
        bpy.ops.render.render(write_still=True)
        print("RENDER_SAVED", out / "render.png")

elif action == "render_scene":
    blend_file = out / "scene.blend"
    if not blend_file.is_file():
        raise RuntimeError("No saved scene found. Call a scene creation tool first.")
    bpy.ops.wm.open_mainfile(filepath=str(blend_file))
    scene = bpy.context.scene
    configure_render(scene, config["resolution"])
    bpy.ops.render.render(write_still=True)
    print("RENDER_SAVED", out / "render.png")

else:
    raise RuntimeError("Unsupported Blender task")
