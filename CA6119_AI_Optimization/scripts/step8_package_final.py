"""Step 8: export GLB, final render, reimport check for SnowGlobe_AI_Final."""

from __future__ import annotations

import json
import math
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
FINAL_DIR = ROOT / "06_final_model"
BLEND = FINAL_DIR / "SnowGlobe_AI_Final.blend"
OBJ = FINAL_DIR / "SnowGlobe_AI_Final.obj"
GLB = FINAL_DIR / "SnowGlobe_AI_Final.glb"
RENDER = FINAL_DIR / "final_render.png"
TEX = FINAL_DIR / "textures"
VERIFY = FINAL_DIR / "reimport_check.json"


def log(m: str) -> None:
    print(f"[step8] {m}", flush=True)


def mesh_world_bbox(objects):
    coords = []
    for o in objects:
        if o.type != "MESH" or o.hide_render:
            continue
        for c in o.bound_box:
            coords.append(o.matrix_world @ Vector(c))
    mn = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
    mx = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
    return mn, mx, (mn + mx) * 0.5, mx - mn


def look_at(cam, target, loc):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


def main():
    TEX.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    bpy.context.preferences.filepaths.save_version = 0
    sc = bpy.context.scene

    # Pack images and also save external copies when possible
    for im in bpy.data.images:
        if im.source != "FILE":
            continue
        if not im.packed_file:
            try:
                im.pack()
            except Exception as e:
                log(f"pack skip {im.name}: {e}")
        # try save a png copy into textures/
        try:
            safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in im.name)
            if not safe.lower().endswith((".png", ".jpg", ".jpeg")):
                safe += ".png"
            dest = TEX / safe
            im.filepath_raw = str(dest)
            im.file_format = "PNG"
            im.save()
            log(f"Wrote texture {dest.name}")
        except Exception as e:
            log(f"texture export skip {im.name}: {e}")

    # Export GLB
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(GLB),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
    )
    log(f"Wrote {GLB}")

    # Beauty / documentation render
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = 1280
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    if sc.world is None:
        sc.world = bpy.data.worlds.new("FinalWorld")
    sc.world.use_nodes = True
    bg = next((n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = (0.82, 0.84, 0.87, 1)
        bg.inputs[1].default_value = 1.0

    # hide non-mesh clutter
    for o in list(bpy.data.objects):
        if o.type in {"LIGHT", "CAMERA"}:
            o.hide_render = True

    cam_d = bpy.data.cameras.new("FinalDocCam")
    cam_d.lens = 50
    cam = bpy.data.objects.new("FinalDocCam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    for name, e, loc in [("FK", 280, (0.45, -0.85, 0.95)), ("FF", 90, (-0.65, 0.35, 0.65)), ("FR", 70, (0.05, 0.85, 0.55))]:
        d = bpy.data.lights.new(name, "AREA")
        d.energy = e
        d.size = 0.5
        o = bpy.data.objects.new(name, d)
        o.location = loc
        sc.collection.objects.link(o)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    _, _, center, size = mesh_world_bbox(meshes)
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    fov = 2 * math.atan((36 / 50) * (9 / 16) / 2)
    dist = max((half_h * 1.45) / max(math.tan(fov / 2), 1e-6), (half_w * 1.55) / max(math.tan(fov / 2 * 16 / 9), 1e-6), 0.4)
    look_at(cam, center, Vector((center.x + dist * 0.65, center.y - dist * 0.9, center.z + half_h * 0.45)))
    sc.render.filepath = str(RENDER)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {RENDER}")

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)

    # Reimport OBJ check in clean scene
    tris_src = 0
    for o in meshes:
        me = o.data
        for p in me.polygons:
            if len(p.vertices) >= 3:
                tris_src += len(p.vertices) - 2
    _, _, _, size_src = mesh_world_bbox(meshes)
    size_src_mm = [round(x * 1000, 4) for x in size_src]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=str(OBJ), forward_axis="NEGATIVE_Z", up_axis="Y", global_scale=1.0)
    imp = [o for o in bpy.data.objects if o.type == "MESH"]
    tris_imp = 0
    for o in imp:
        for p in o.data.polygons:
            if len(p.vertices) >= 3:
                tris_imp += len(p.vertices) - 2
    _, _, _, size_imp = mesh_world_bbox(imp)
    size_imp_mm = [round(x * 1000, 4) for x in size_imp]

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "blend": str(BLEND),
        "obj": str(OBJ),
        "glb": str(GLB),
        "final_render": str(RENDER),
        "textures_dir": str(TEX),
        "source_mesh_objects": len(meshes),
        "source_triangles": tris_src,
        "source_size_mm": size_src_mm,
        "obj_reimport_mesh_objects": len(imp),
        "obj_reimport_triangles": tris_imp,
        "obj_reimport_size_mm": size_imp_mm,
        "triangle_delta": tris_imp - tris_src,
        "notes": [
            "OBJ materials/textures are limited vs BLEND/GLB; prefer BLEND for glass review.",
            "Procedural packed images exported to textures/ when Blender could save them.",
        ],
    }
    VERIFY.write_text(json.dumps(report, indent=2), encoding="utf-8")
    log(json.dumps(report, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
