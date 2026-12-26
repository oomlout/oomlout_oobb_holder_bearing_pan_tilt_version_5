"""Studio views using the shared OOBB catalogue lighting and material helpers."""
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from render_catalogue import material, aim


def render(name, pieces, folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for device in prefs.devices:
            device.use = device.type == "OPTIX"
        if any(d.use for d in prefs.devices):
            scene.cycles.device = "GPU"
    except (TypeError, RuntimeError):
        pass
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.8, 0.8, 1)
    teal = material("Teal PLA", (0, 177, 183))
    black = material("Black PLA", (18, 18, 18))
    yellow = material("Sunflower PLA", (254, 198, 1))
    steel = material("Steel", (185, 193, 201), 0.29)
    steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.88
    points = []
    moving = []
    if name == "rotation":
        pivot = Vector(pieces.pop("pivot")) * .001
        frames = pieces.pop("frames")
        scene.cycles.samples = 8
        scene.render.resolution_x = 800
        scene.render.resolution_y = 720
        scene.render.use_persistent_data = True
    for role, path in pieces.items():
        bpy.ops.wm.stl_import(filepath=path)
        part = bpy.context.object
        if name == "pan_mount":
            part.rotation_euler.x = 3.141592653589793
        if name == "rotation":
            group,role = role.split("_")
            if group == "moving":
                moving.append(part)
        part.scale = (0.001,) * 3
        part.data.materials.append({"teal": teal, "black": black, "yellow": yellow, "steel": steel}[role])
        bpy.context.view_layer.update()
        points.extend(part.matrix_world @ vertex.co for vertex in part.data.vertices)

    def midpoint(vertices):
        return Vector([(min(v[i] for v in vertices) + max(v[i] for v in vertices))/2 for i in range(3)])

    if moving:
        # Bound the complete turn in advance so the camera and floor stay still.
        points.extend(pivot + Vector((.086*math.sin(a), y, .086*math.cos(a)))
                      for y in (-.018,-.009) for a in (i*math.pi/90 for i in range(180)))
    focus = Vector((0, 0, .006)) if name == "pan_mount" else midpoint(points)
    bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, min(v.z for v in points) - 0.00005))
    bpy.context.object.data.materials.append(material("Warm white", (246, 244, 239), 0.8))
    for label, pos, energy, radius in [
        ("Key", (-2, -3, 5), 22, 4), ("Fill", (3, -1, 3), 12, 3), ("Rim", (0, 4, 4), 18, 3),
    ]:
        lamp = bpy.data.lights.new(label, "AREA")
        lamp.energy = energy * 0.085
        lamp.shape = "DISK"
        lamp.size = 0.1 * radius
        obj = bpy.data.objects.new(label, lamp)
        scene.collection.objects.link(obj)
        obj.location = focus + Vector(pos) * 0.1
        aim(obj, focus)
    data = bpy.data.cameras.new("Camera")
    data.type = "ORTHO"
    data.clip_start = 0.0001
    cam = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    direction = {"rotation": (2,-1.55,.85), "payload": (3,-1.4,0.95), "extrusion": (1,-1.8,2.5), "assembled": (1.28,-1.6,1.65), "exploded": (1.4,-1.9,1.25),
                 "pan_mount": (-1.0,1.1,2.65), "stacked": (1.4,-1.9,1.1), "lock_section": (-2.5,0.65,0.5),
                 "hub_front": (0.45,-1,3.5), "hub_rear": (0.85,-1.55,1.8), "track_detail": (1.2,2.1,1.3),
                 "both_faces": (0,-1,3.6), "base": (0.85,-1.55,1.95),
                 "drive_exploded": (-0.86,-1.85,0.9)}[name]
    if name=="lock_section" and "bend_t_" in folder.name:
        direction=(3.5,-.55,.65)
    if name=="exploded" and "pan_" in folder.name:
        direction = (1.65,-1.9,1.06)
    if name=="assembled" and "pan_" in folder.name:
        direction = (-1.7,1.15,2.15)
    if name=="both_faces":
        scene.render.resolution_x = 1750
        scene.render.resolution_y = 960
    if "tilt_" in folder.name and name == "assembled":
        direction = (1.5,-1.7,1.3)
    if name == "exploded" and "tilt_" in folder.name:
        direction = (0.95,-2.2,1.25)
    if name == "drive_exploded" or name == "exploded":
        scene.render.resolution_x = 1920
        scene.render.resolution_y = 850 if name=="drive_exploded" else (1020 if "tilt_" in folder.name else 1920)
    cam.location = focus + Vector(direction).normalized() * 0.85
    aim(cam, focus)
    bpy.context.view_layer.update()
    inverse = cam.matrix_world.inverted()
    projected = [inverse @ v for v in points]
    center = midpoint(projected)
    cam.location += cam.matrix_world.to_quaternion() @ Vector((center.x, center.y, 0))
    span = [max(v[i] for v in projected) - min(v[i] for v in projected) for i in (0, 1)]
    data.ortho_scale = max(span[0], scene.render.resolution_x/scene.render.resolution_y * span[1]) * 1.11
    if name == "pan_mount":
        # Keep the same field of view for the two- and five-bolt joints.
        cam.location = focus + Vector(direction).normalized() * 0.85
        data.ortho_scale = .088
    if moving:
        for index in range(frames):
            for obj in moving:
                obj.rotation_euler.y = math.tau*index/frames
                obj.location = pivot - obj.rotation_euler.to_matrix() @ pivot
            scene.render.filepath = str(Path(config).parent / f"turn_{index:03}.png")
            bpy.ops.render.render(write_still=True)
        return
    scene.render.filepath = str(folder / (name + ".png"))
    bpy.ops.render.render(write_still=True)


config, output = sys.argv[-2:]
for view, meshes in json.loads(Path(config).read_text()).items():
    render(view, meshes, Path(output))

