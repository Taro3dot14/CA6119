"""
Step 7: Traditional vs Original AI (Meshy) vs Final Optimized AI (GPT-G OPT04).
"""

from __future__ import annotations

import csv
import json
import math
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
TRAD = ROOT / "01_reference" / "traditional_model" / "SnowGlobe_Complete.obj"
MESHY = ROOT / "02_baseline" / "Meshy_6_Lite" / "SnowGlobe_AI_v0.1.0" / "SnowGlobe_AI.obj"
FINAL_BLEND = ROOT / "06_final_model" / "SnowGlobe_AI_Final.blend"
FINAL_OBJ = ROOT / "06_final_model" / "SnowGlobe_AI_Final.obj"

OUT_DIR = ROOT / "05_evaluation"
SHOT = OUT_DIR / "screenshots" / "step7"
METRICS = OUT_DIR / "metrics"
BLEND = OUT_DIR / "comparison" / "Step7_Trad_vs_AI.blend"
SLOT = 0.320
TARGET_H = 0.200


def log(m: str) -> None:
    print(f"[step7] {m}", flush=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"


def studio():
    w = bpy.data.worlds.new("S7")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.82, 0.84, 0.87, 1)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    for name, e, loc in [("K", 280, (0.45, -0.85, 0.95)), ("F", 90, (-0.65, 0.35, 0.65)), ("R", 70, (0.05, 0.85, 0.55))]:
        d = bpy.data.lights.new(name, "AREA")
        d.energy = e
        d.size = 0.5
        o = bpy.data.objects.new(name, d)
        o.location = loc
        bpy.context.scene.collection.objects.link(o)
    cam_d = bpy.data.cameras.new("S7Cam")
    cam_d.lens = 50
    cam = bpy.data.objects.new("S7Cam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def import_obj(path: Path, scale: float, name: str):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=str(path), forward_axis="NEGATIVE_Z", up_axis="Y", global_scale=scale)
    objs = [o for o in bpy.data.objects if o not in before]
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    return coll


def meshes(coll):
    return [o for o in coll.objects if o.type == "MESH"]


def bbox(coll):
    coords = []
    for o in meshes(coll):
        if o.hide_render:
            continue
        for c in o.bound_box:
            coords.append(o.matrix_world @ Vector(c))
    mn = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
    mx = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
    return {"min": mn, "max": mx, "size": mx - mn, "center": (mn + mx) * 0.5}


def translate(coll, dx=0, dy=0, dz=0):
    for o in coll.objects:
        o.location.x += dx
        o.location.y += dy
        o.location.z += dz


def normalize(coll):
    # Flatten parenting so world size is stable
    for o in list(meshes(coll)):
        if o.parent is not None:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
    bpy.context.view_layer.update()
    bb = bbox(coll)
    h = bb["size"].z
    if h <= 1e-12:
        raise RuntimeError(f"zero height: {coll.name}")
    # Skip rescale if already ~200 mm (±0.5%)
    if abs(h - TARGET_H) / TARGET_H < 0.005:
        f = 1.0
        log(f"{coll.name}: already ~200 mm (h={h*1000:.3f} mm), skip scale")
    else:
        f = TARGET_H / h
        pivot = bb["center"]
        for o in coll.objects:
            if o.type != "MESH":
                continue
            o.scale *= f
            o.location = pivot + (o.location - pivot) * f
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for o in list(meshes(coll)):
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            o.select_set(False)
        log(f"{coll.name}: scaled ×{f:.6f}")
    bb2 = bbox(coll)
    translate(coll, -bb2["center"].x, -bb2["center"].y, -bb2["min"].z)
    bpy.context.view_layer.update()
    return bbox(coll)


def place(coll, x):
    bb = bbox(coll)
    translate(coll, x - bb["center"].x, -bb["center"].y, 0)
    bpy.context.view_layer.update()


def stats(coll):
    v = t = n = 0
    for o in meshes(coll):
        n += 1
        me = o.data
        v += len(me.vertices)
        for p in me.polygons:
            if len(p.vertices) >= 3:
                t += len(p.vertices) - 2
    bb = bbox(coll)
    s = bb["size"]
    return {
        "mesh_objects": n,
        "vertices": v,
        "triangles": t,
        "size_mm": [round(s.x * 1000, 4), round(s.y * 1000, 4), round(s.z * 1000, 4)],
    }


def look_at(cam, target, loc):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


def frame_one(cam, coll, view):
    bb = bbox(coll)
    c, s = bb["center"], bb["size"]
    hh, hw = max(s.z * 0.5, 0.05), max(max(s.x, s.y) * 0.5, 0.05)
    fov = 2 * math.atan((36 / 50) * (9 / 16) / 2)
    dist = max((hh * 1.4) / max(math.tan(fov / 2), 1e-6), (hw * 1.5) / max(math.tan(fov / 2 * 16 / 9), 1e-6), 0.4)
    if view == "front":
        loc = Vector((c.x, c.y - dist, c.z + hh * 0.05))
    elif view == "oblique":
        loc = Vector((c.x + dist * 0.7, c.y - dist * 0.85, c.z + hh * 0.55))
    else:
        loc = Vector((c.x, c.y + dist, c.z + hh * 0.05))
    look_at(cam, c, loc)


def set_only(all_colls, only):
    for coll in all_colls:
        show = True if only is None else (coll is only)
        for o in coll.objects:
            o.hide_render = not show
            o.hide_viewport = not show
            o.hide_set(not show)


def render(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {path}")


def main():
    reset()
    cam = studio()
    trad = import_obj(TRAD, 0.001, "Traditional")
    meshy = import_obj(MESHY, 1.0, "Original_AI_Meshy")

    # Load final from BLEND with parents intact, then bake world transforms onto meshes
    final = bpy.data.collections.new("Final_AI_GPTG")
    bpy.context.scene.collection.children.link(final)
    if FINAL_BLEND.exists():
        with bpy.data.libraries.load(str(FINAL_BLEND), link=False) as (data_from, data_to):
            data_to.objects = list(data_from.objects)
        loaded = [o for o in data_to.objects if o is not None]
        for obj in loaded:
            bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.update()
        keep = []
        for obj in loaded:
            if obj.type != "MESH":
                continue
            mw = obj.matrix_world.copy()
            obj.parent = None
            obj.matrix_world = mw
            final.objects.link(obj)
            keep.append(obj)
        # remove non-mesh helpers (empties/lights/cameras) from scene
        for obj in loaded:
            if obj.type != "MESH":
                bpy.data.objects.remove(obj, do_unlink=True)
        bpy.context.view_layer.update()
        log(f"Loaded {len(keep)} meshes from final BLEND (world transforms baked)")
    else:
        final = import_obj(FINAL_OBJ, 1.0, "Final_AI_GPTG")

    for coll in (trad, meshy, final):
        normalize(coll)
    place(trad, 0.0)
    place(meshy, SLOT)
    place(final, SLOT * 2)

    records = []
    for key, label, coll, role in [
        ("traditional", "Traditional Blender", trad, "reference CAD"),
        ("original_ai_meshy6lite_v01", "Original AI · Meshy 6 Lite v01", meshy, "A baseline / pure I2-3D"),
        ("final_ai_gptg", "Final Optimized AI · GPT-G OPT04", final, "selected final"),
    ]:
        st = stats(coll)
        w, d, h = st["size_mm"]
        records.append(
            {
                "id": key,
                "label": label,
                "role": role,
                **st,
                "width_dev_vs_trad_pct": round((w / 237.04 - 1) * 100, 4) if key != "traditional" else 0.0,
                "depth_dev_vs_trad_pct": round((d / 237.04 - 1) * 100, 4) if key != "traditional" else 0.0,
            }
        )

    allc = [trad, meshy, final]
    SHOT.mkdir(parents=True, exist_ok=True)
    for key, coll in [("traditional", trad), ("original_ai", meshy), ("final_ai", final)]:
        set_only(allc, coll)
        for view in ("front", "oblique", "back"):
            frame_one(cam, coll, view)
            render(SHOT / key / f"{view}.png")

    # strip
    set_only(allc, None)
    coords = []
    for coll in allc:
        bb = bbox(coll)
        coords.extend([bb["min"], bb["max"]])
    mn = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
    mx = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
    center, size = (mn + mx) * 0.5, mx - mn
    dist = max(size.x, size.z) * 1.85
    look_at(cam, center, Vector((center.x, center.y - dist, center.z + size.z * 0.12)))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 2048, 768
    render(SHOT / "compare_strip_front.png")
    look_at(cam, center, Vector((center.x + dist * 0.35, center.y - dist * 0.85, center.z + size.z * 0.35)))
    render(SHOT / "compare_strip_oblique.png")
    sc.render.resolution_x = sc.render.resolution_y = 1024

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "definitions": {
            "traditional": str(TRAD),
            "original_ai": str(MESHY),
            "final_ai": str(FINAL_BLEND if FINAL_BLEND.exists() else FINAL_OBJ),
            "note": "Original AI = Meshy 6 Lite v01 (A). Final = GPT-G post OPT04 selected in Step 6.",
        },
        "models": records,
    }
    METRICS.mkdir(parents=True, exist_ok=True)
    (METRICS / "step7_metrics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    with (METRICS / "step7_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        w.writeheader()
        w.writerows(records)

    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    log(f"Saved {BLEND}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
