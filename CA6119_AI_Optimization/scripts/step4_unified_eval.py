"""
Step 4: Unified metrics + standardized studio views for
Traditional, Meshy 6 Lite v01, Hunyuan Studio V3.6, GPT+Blender EXP06G (primary).
EXP06F and Hunyuan HF Shape are rendered as appendix cases.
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
TRAD_OBJ = ROOT / "01_reference" / "traditional_model" / "SnowGlobe_Complete.obj"
MESHY_OBJ = ROOT / "02_baseline" / "Meshy_6_Lite" / "SnowGlobe_AI_v0.1.0" / "SnowGlobe_AI.obj"
HUNYUAN_GLB = (
    ROOT
    / "03_model_exploration"
    / "EXP01_Hunyuan3D"
    / "raw_export"
    / "EXP01_hunyuan_studio_v36.glb"
)
HUNYUAN_SHAPE = (
    ROOT
    / "03_model_exploration"
    / "EXP01_Hunyuan3D"
    / "raw_export"
    / "EXP01_hunyuan3d21_shape_clean.obj"
)
GPT_G_OBJ = (
    ROOT
    / "03_model_exploration"
    / "EXP06_GPT_Blender"
    / "EXP06G_friend_account"
    / "comparison"
    / "scaled.obj"
)
GPT_F_OBJ = (
    ROOT
    / "03_model_exploration"
    / "EXP06_GPT_Blender"
    / "EXP06F_isolated"
    / "comparison"
    / "scaled.obj"
)

OUT_BLEND = ROOT / "05_evaluation" / "comparison" / "Step4_Unified_Compare.blend"
SHOT_DIR = ROOT / "05_evaluation" / "screenshots" / "step4"
METRICS_DIR = ROOT / "05_evaluation" / "metrics"

REF_TRAD_MM = (237.04, 237.04, 200.00)
TARGET_HEIGHT_M = 0.200
SLOT_GAP_M = 0.320


def log(msg: str) -> None:
    print(f"[step4] {msg}", flush=True)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.filepath = "//tmp"


def new_collection(name: str) -> bpy.types.Collection:
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def move_into(collection: bpy.types.Collection, objects) -> None:
    for obj in objects:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        collection.objects.link(obj)


def import_obj(path: Path, scale: float, collection_name: str) -> bpy.types.Collection:
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(
        filepath=str(path),
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        global_scale=scale,
    )
    imported = [o for o in bpy.data.objects if o not in before]
    coll = new_collection(collection_name)
    move_into(coll, imported)
    log(f"OBJ {path.name} -> {len(imported)} objects (scale={scale})")
    return coll


def import_glb(path: Path, collection_name: str) -> bpy.types.Collection:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported = [o for o in bpy.data.objects if o not in before]
    coll = new_collection(collection_name)
    move_into(coll, imported)
    log(f"GLB {path.name} -> {len(imported)} objects")
    return coll


def iter_meshes(collection: bpy.types.Collection):
    for obj in collection.objects:
        if obj.type == "MESH":
            yield obj


def world_bbox(collection: bpy.types.Collection):
    coords = []
    for obj in iter_meshes(collection):
        for corner in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(corner))
    if not coords:
        return None
    xs = [v.x for v in coords]
    ys = [v.y for v in coords]
    zs = [v.z for v in coords]
    min_v = Vector((min(xs), min(ys), min(zs)))
    max_v = Vector((max(xs), max(ys), max(zs)))
    size = max_v - min_v
    center = (min_v + max_v) * 0.5
    return {
        "min": min_v,
        "max": max_v,
        "size": size,
        "center": center,
        "size_mm": (size.x * 1000.0, size.y * 1000.0, size.z * 1000.0),
    }


def mesh_stats(collection: bpy.types.Collection) -> dict:
    verts = edges = polys = tris = 0
    names = []
    for obj in iter_meshes(collection):
        names.append(obj.name)
        me = obj.data
        verts += len(me.vertices)
        edges += len(me.edges)
        polys += len(me.polygons)
        for poly in me.polygons:
            n = len(poly.vertices)
            if n >= 3:
                tris += n - 2
    return {
        "mesh_object_count": len(names),
        "object_names": names[:40],
        "object_name_count": len(names),
        "vertex_count": verts,
        "edge_count": edges,
        "face_count": polys,
        "triangle_count": tris,
    }


def translate_collection(collection: bpy.types.Collection, dx=0.0, dy=0.0, dz=0.0) -> None:
    for obj in collection.objects:
        obj.location.x += dx
        obj.location.y += dy
        obj.location.z += dz


def scale_collection_about(collection: bpy.types.Collection, pivot: Vector, factor: float) -> None:
    for obj in collection.objects:
        obj.scale *= factor
        # Keep relative placement vs pivot by scaling location offset
        offset = obj.location - pivot
        obj.location = pivot + offset * factor


def normalize_height_and_ground(collection: bpy.types.Collection) -> dict:
    bb = world_bbox(collection)
    if bb is None:
        raise RuntimeError(f"No mesh in {collection.name}")
    h = bb["size"].z
    if h <= 1e-9:
        raise RuntimeError(f"Zero height for {collection.name}")
    factor = TARGET_HEIGHT_M / h
    scale_collection_about(collection, bb["center"], factor)
    # Apply scale so bound_box updates cleanly
    bpy.context.view_layer.update()
    for obj in list(collection.objects):
        if obj.type == "MESH":
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            obj.select_set(False)
    bb2 = world_bbox(collection)
    translate_collection(collection, 0.0, 0.0, -bb2["min"].z)
    bpy.context.view_layer.update()
    bb3 = world_bbox(collection)
    log(
        f"{collection.name}: scale×{factor:.6f} -> "
        f"{bb3['size_mm'][0]:.2f}×{bb3['size_mm'][1]:.2f}×{bb3['size_mm'][2]:.2f} mm"
    )
    return {"uniform_scale_factor": factor, "bbox_mm": list(bb3["size_mm"])}


def center_xy(collection: bpy.types.Collection) -> None:
    bb = world_bbox(collection)
    translate_collection(collection, -bb["center"].x, -bb["center"].y, 0.0)
    bpy.context.view_layer.update()


def place_at_x(collection: bpy.types.Collection, x: float) -> None:
    center_xy(collection)
    translate_collection(collection, x, 0.0, 0.0)
    bpy.context.view_layer.update()


def setup_world_and_lights() -> None:
    world = bpy.data.worlds.new("Step4World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.82, 0.84, 0.87, 1.0)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])

    def add_light(name, energy, loc, size=0.35):
        light_data = bpy.data.lights.new(name=name, type="AREA")
        light_data.energy = energy
        light_data.size = size
        light_obj = bpy.data.objects.new(name, light_data)
        light_obj.location = loc
        bpy.context.scene.collection.objects.link(light_obj)

    add_light("KeyLight", 280.0, (0.45, -0.85, 0.95), 0.55)
    add_light("FillLight", 90.0, (-0.65, 0.35, 0.65), 0.65)
    add_light("RimLight", 70.0, (0.05, 0.85, 0.55), 0.45)


def ensure_camera() -> bpy.types.Object:
    cam_data = bpy.data.cameras.new("Step4Camera")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Step4Camera", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def look_at(cam: bpy.types.Object, target: Vector, location: Vector) -> None:
    cam.location = location
    cam.rotation_euler = (target - location).to_track_quat("-Z", "Y").to_euler()


def set_visible(collections, only: bpy.types.Collection | None) -> None:
    for coll in collections:
        show = only is None or coll == only
        for obj in coll.objects:
            obj.hide_viewport = not show
            obj.hide_render = not show
            obj.hide_set(not show)


def combined_bbox(collection: bpy.types.Collection):
    return world_bbox(collection)


def frame_camera(cam: bpy.types.Object, collection: bpy.types.Collection, view: str) -> None:
    bb = combined_bbox(collection)
    center = bb["center"]
    size = bb["size"]
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    cam.data.type = "PERSP"
    cam.data.lens = 50
    cam.data.sensor_width = 36
    fov_y = 2.0 * math.atan((cam.data.sensor_width / cam.data.lens) * (9 / 16) / 2.0)
    dist_h = (half_h * 1.40) / max(math.tan(fov_y * 0.5), 1e-6)
    dist_w = (half_w * 1.50) / max(math.tan(fov_y * 0.5 * (16 / 9)), 1e-6)
    dist = max(dist_h, dist_w, 0.40)

    if view == "front":
        loc = Vector((center.x, center.y - dist, center.z + half_h * 0.05))
    elif view == "back":
        loc = Vector((center.x, center.y + dist, center.z + half_h * 0.05))
    elif view == "right":
        loc = Vector((center.x + dist, center.y, center.z + half_h * 0.05))
    elif view == "top":
        loc = Vector((center.x, center.y, center.z + dist * 1.20))
    elif view == "oblique":
        loc = Vector((center.x + dist * 0.70, center.y - dist * 0.85, center.z + half_h * 0.55))
    else:
        loc = Vector((center.x, center.y - dist, center.z))
    look_at(cam, center, loc)


def render_to(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {path}")


def pct_dev(measured: float, reference: float) -> float:
    if abs(reference) < 1e-12:
        return float("nan")
    return (measured - reference) / reference * 100.0


def hide_glass_like(collection: bpy.types.Collection) -> list[str]:
    hidden = []
    keywords = ("glass", "dome", "cover", "cloche", "globe")
    for obj in iter_meshes(collection):
        name = obj.name.lower()
        if any(k in name for k in keywords):
            obj.hide_render = True
            obj.hide_viewport = True
            obj.hide_set(True)
            hidden.append(obj.name)
    return hidden


def restore_hidden(collection: bpy.types.Collection, names: list[str]) -> None:
    for obj in collection.objects:
        if obj.name in names:
            obj.hide_render = False
            obj.hide_viewport = False
            obj.hide_set(False)


def ensure_clay() -> bpy.types.Material:
    mat = bpy.data.materials.get("Step4Clay")
    if mat:
        return mat
    mat = bpy.data.materials.new("Step4Clay")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
    return mat


def model_record(key: str, label: str, collection: bpy.types.Collection, notes: str) -> dict:
    bb = world_bbox(collection)
    stats = mesh_stats(collection)
    w, d, h = bb["size_mm"]
    return {
        "id": key,
        "label": label,
        "notes": notes,
        "bbox_mm": [round(w, 4), round(d, 4), round(h, 4)],
        "width_dev_vs_trad_pct": round(pct_dev(w, REF_TRAD_MM[0]), 4),
        "depth_dev_vs_trad_pct": round(pct_dev(d, REF_TRAD_MM[1]), 4),
        "height_dev_vs_trad_pct": round(pct_dev(h, REF_TRAD_MM[2]), 4),
        "stats": stats,
        "independently_editable_objects": stats["mesh_object_count"],
        "exportable_obj": True,
    }


def write_outputs(payload: dict) -> None:
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = METRICS_DIR / "step4_metrics.json"
    csv_path = METRICS_DIR / "step4_metrics.csv"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    rows = []
    for m in payload["models"]:
        rows.append(
            {
                "model_id": m["id"],
                "label": m["label"],
                "mesh_objects": m["stats"]["mesh_object_count"],
                "vertices": m["stats"]["vertex_count"],
                "faces": m["stats"]["face_count"],
                "triangles": m["stats"]["triangle_count"],
                "width_mm": m["bbox_mm"][0],
                "depth_mm": m["bbox_mm"][1],
                "height_mm": m["bbox_mm"][2],
                "width_dev_vs_trad_pct": m["width_dev_vs_trad_pct"],
                "depth_dev_vs_trad_pct": m["depth_dev_vs_trad_pct"],
                "height_dev_vs_trad_pct": m["height_dev_vs_trad_pct"],
                "independently_editable_objects": m["independently_editable_objects"],
                "exportable_obj": m["exportable_obj"],
                "notes": m["notes"],
            }
        )
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    log(f"Wrote {json_path}")
    log(f"Wrote {csv_path}")


def main() -> None:
    reset_scene()
    setup_world_and_lights()
    cam = ensure_camera()
    clay = ensure_clay()

    models_spec = []

    trad = import_obj(TRAD_OBJ, 0.001, "Traditional")
    normalize_height_and_ground(trad)
    place_at_x(trad, 0.0)
    models_spec.append(
        (
            "traditional",
            "Traditional Blender (9-part)",
            trad,
            "Reference CAD; nine named components.",
        )
    )

    meshy = import_obj(MESHY_OBJ, 1.0, "Meshy6Lite_v01")
    normalize_height_and_ground(meshy)
    place_at_x(meshy, SLOT_GAP_M)
    models_spec.append(
        (
            "meshy6lite_v01",
            "Meshy 6 Lite v01",
            meshy,
            "A classmate baseline; post-processed materials/scale. Single fused mesh.",
        )
    )

    hunyuan = import_glb(HUNYUAN_GLB, "Hunyuan_Studio_V36")
    normalize_height_and_ground(hunyuan)
    place_at_x(hunyuan, SLOT_GAP_M * 2)
    models_spec.append(
        (
            "hunyuan_studio_v36",
            "Hunyuan3D Studio V3.6",
            hunyuan,
            "Official studio textured high-poly; single mesh object.",
        )
    )

    gptg = import_obj(GPT_G_OBJ, 1.0, "GPT_Blender_EXP06G")
    normalize_height_and_ground(gptg)
    place_at_x(gptg, SLOT_GAP_M * 3)
    models_spec.append(
        (
            "gpt_blender_exp06g",
            "GPT + Blender EXP06G (primary)",
            gptg,
            "Friend-account short-prompt primary GPT control; first script sealed.",
        )
    )

    # Appendix: F (long task + AppContainer) and HF shape-only
    gptf = import_obj(GPT_F_OBJ, 1.0, "GPT_Blender_EXP06F")
    normalize_height_and_ground(gptf)
    place_at_x(gptf, SLOT_GAP_M * 4)
    models_spec.append(
        (
            "gpt_blender_exp06f",
            "GPT + Blender EXP06F (protocol appendix)",
            gptf,
            "Isolated long-task appendix; not the primary GPT comparison slot.",
        )
    )

    shape = import_obj(HUNYUAN_SHAPE, 1.0, "Hunyuan_HF_Shape")
    normalize_height_and_ground(shape)
    place_at_x(shape, SLOT_GAP_M * 5)
    models_spec.append(
        (
            "hunyuan_hf_shape",
            "Hunyuan3D-2.1 HF Gen Shape",
            shape,
            "Shape-only shell; interior ornaments not recovered. Comparison case.",
        )
    )

    collections = [c for _, _, c, _ in models_spec]
    views = ["front", "oblique", "back", "right", "top"]
    SHOT_DIR.mkdir(parents=True, exist_ok=True)

    for key, label, coll, notes in models_spec:
        set_visible(collections, coll)
        out_dir = SHOT_DIR / key
        for view in views:
            frame_camera(cam, coll, view)
            render_to(out_dir / f"{view}.png")
        # Solid / clay
        bpy.context.view_layer.material_override = clay
        frame_camera(cam, coll, "oblique")
        render_to(out_dir / "solid.png")
        bpy.context.view_layer.material_override = None
        # Interior attempt (hide glass-like names)
        hidden = hide_glass_like(coll)
        if hidden:
            frame_camera(cam, coll, "oblique")
            render_to(out_dir / "interior.png")
            bpy.context.view_layer.material_override = clay
            render_to(out_dir / "interior_solid.png")
            bpy.context.view_layer.material_override = None
            restore_hidden(coll, hidden)
            log(f"{key}: hid glass-like objects for interior: {hidden}")
        else:
            log(f"{key}: no glass-like object names; skip dedicated interior hide")

    # Quad strip: traditional + primary three AI (hide F appendix + HF shape)
    set_visible(collections, None)
    for coll in (gptf, shape):
        for obj in coll.objects:
            obj.hide_render = True
            obj.hide_viewport = True
            obj.hide_set(True)
    # Frame all primary four
    coords = []
    for coll in (trad, meshy, hunyuan, gptg):
        bb = world_bbox(coll)
        for corner in (bb["min"], bb["max"]):
            coords.append(corner)
    min_v = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
    max_v = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
    center = (min_v + max_v) * 0.5
    size = max_v - min_v
    dist = max(size.x, size.z) * 1.8
    look_at(cam, center, Vector((center.x, center.y - dist, center.z + size.z * 0.15)))
    bpy.context.scene.render.resolution_x = 2048
    bpy.context.scene.render.resolution_y = 768
    render_to(SHOT_DIR / "compare_strip_front.png")
    look_at(
        cam,
        center,
        Vector((center.x + dist * 0.35, center.y - dist * 0.85, center.z + size.z * 0.35)),
    )
    render_to(SHOT_DIR / "compare_strip_oblique.png")
    bpy.context.scene.render.resolution_x = 1024
    bpy.context.scene.render.resolution_y = 1024

    records = [model_record(k, lab, coll, note) for k, lab, coll, note in models_spec]
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "reference_trad_mm": list(REF_TRAD_MM),
        "normalization": "Uniform scale to height 200 mm; bottoms grounded at Z=0; XY centered per slot",
        "renderer": "BLENDER_EEVEE_NEXT",
        "resolution": "1024x1024 (strip 2048x768)",
        "models": records,
        "blend": str(OUT_BLEND),
        "screenshots": str(SHOT_DIR),
    }
    write_outputs(payload)

    # Show all including HF for archive scene
    set_visible(collections, None)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    log(f"Saved {OUT_BLEND}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
