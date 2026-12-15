"""Re-render OPT04 GPT-G before/after with correct framing."""
from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
SRC = (
    ROOT
    / "03_model_exploration"
    / "EXP06_GPT_Blender"
    / "EXP06G_friend_account"
    / "comparison"
    / "scaled.blend"
)
POST = ROOT / "04_optimization" / "OPT04_gptg_postprocess" / "EXP06G_post.blend"
OUT = ROOT / "04_optimization" / "OPT04_gptg_postprocess"


def log(m):
    print(f"[step5-gptg] {m}", flush=True)


def setup_cam_lights():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    bg = next((n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = (0.82, 0.84, 0.87, 1)
        bg.inputs[1].default_value = 1.0
    cam_data = bpy.data.cameras.new("FixCam")
    cam_data.type = "PERSP"
    cam_data.lens = 50
    cam = bpy.data.objects.new("FixCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    for name, energy, loc in [
        ("K", 280, (0.45, -0.85, 0.95)),
        ("F", 90, (-0.65, 0.35, 0.65)),
        ("R", 70, (0.05, 0.85, 0.55)),
    ]:
        d = bpy.data.lights.new(name, "AREA")
        d.energy = energy
        d.size = 0.5
        o = bpy.data.objects.new(name, d)
        o.location = loc
        sc.collection.objects.link(o)
    return cam


def bbox_meshes(meshes):
    coords = []
    for obj in meshes:
        if obj.hide_render:
            continue
        for c in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(c))
    mn = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
    mx = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
    return (mn + mx) * 0.5, mx - mn


def look_at(cam, target, loc):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


def frame(cam, center, size, view):
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    fov_y = 2.0 * math.atan((36 / 50) * (9 / 16) / 2.0)
    dist = max(
        (half_h * 1.45) / max(math.tan(fov_y * 0.5), 1e-6),
        (half_w * 1.55) / max(math.tan(fov_y * 0.5 * 16 / 9), 1e-6),
        0.35,
    )
    if view == "front":
        loc = Vector((center.x, center.y - dist, center.z + half_h * 0.05))
    elif view == "back":
        loc = Vector((center.x, center.y + dist, center.z + half_h * 0.05))
    else:
        loc = Vector((center.x + dist * 0.7, center.y - dist * 0.85, center.z + half_h * 0.55))
    look_at(cam, center, loc)


def prepare(blend: Path):
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    bpy.context.preferences.filepaths.save_version = 0
    for o in list(bpy.data.objects):
        if o.type in {"LIGHT", "CAMERA"}:
            o.hide_render = True
    return setup_cam_lights()


def render_views(cam, meshes, folder: Path, views):
    folder.mkdir(parents=True, exist_ok=True)
    visible = [o for o in meshes if not o.hide_render]
    center, size = bbox_meshes(visible)
    for view in views:
        frame(cam, center, size, view)
        path = folder / f"{view}.png"
        bpy.context.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        log(f"Wrote {path}")


cam = prepare(SRC)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
render_views(cam, meshes, OUT / "before", ["front", "oblique", "back"])

cam = prepare(POST)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
render_views(cam, meshes, OUT / "after", ["front", "oblique", "back"])

# interior
for o in meshes:
    if any(k in o.name.lower() for k in ["glass", "blown", "dome", "crystal"]):
        o.hide_render = True
        o.hide_viewport = True
        o.hide_set(True)
render_views(cam, meshes, OUT / "after", ["oblique"])
# rename last oblique overwrite - write interior explicitly
visible = [o for o in meshes if not o.hide_render]
center, size = bbox_meshes(visible)
frame(cam, center, size, "oblique")
path = OUT / "after" / "interior.png"
bpy.context.scene.render.filepath = str(path)
bpy.ops.render.render(write_still=True)
log(f"Wrote {path}")
# restore after oblique (without glass hide) already saved before hide; re-save oblique with glass
for o in meshes:
    o.hide_render = False
    o.hide_viewport = False
    o.hide_set(False)
render_views(cam, meshes, OUT / "after", ["oblique"])
