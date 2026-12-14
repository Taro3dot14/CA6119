"""
Step 2: Import traditional + Meshy 6 Lite baseline into one Blender scene,
compute metrics, save .blend, and render unified comparison views.
"""

from __future__ import annotations

import csv
import json
import math
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
TRAD_OBJ = ROOT / "01_reference" / "traditional_model" / "SnowGlobe_Complete.obj"
AI_OBJ = (
    ROOT
    / "02_baseline"
    / "Meshy_6_Lite"
    / "SnowGlobe_AI_v0.1.0"
    / "SnowGlobe_AI.obj"
)
OUT_BLEND = ROOT / "02_baseline" / "SnowGlobe_Baseline_Compare.blend"
OUT_DIR = ROOT / "05_evaluation"
SHOT_DIR = OUT_DIR / "screenshots" / "baseline"
METRICS_DIR = OUT_DIR / "metrics"
NOTES_PATH = OUT_DIR / "comparison" / "baseline_known_issues.md"

# Report reference dimensions (mm)
REF_TRAD_MM = (237.04, 237.04, 200.00)
REF_AI_MM = (248.88, 248.93, 200.00)

# Side-by-side offset in meters (300 mm)
AI_OFFSET_X_M = 0.300


def log(msg: str) -> None:
    print(f"[baseline] {msg}", flush=True)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"
    # Prefer fast GPU-friendly engine for overview shots
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False


def import_obj(path: Path, scale: float, collection_name: str) -> bpy.types.Collection:
    before = set(bpy.data.objects)
    # Blender 4.x Wavefront importer
    bpy.ops.wm.obj_import(
        filepath=str(path),
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        global_scale=scale,
    )
    imported = [obj for obj in bpy.data.objects if obj not in before]
    coll = bpy.data.collections.new(collection_name)
    bpy.context.scene.collection.children.link(coll)
    for obj in imported:
        # Move into dedicated collection
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        coll.objects.link(obj)
    log(f"Imported {len(imported)} objects from {path.name} (scale={scale})")
    return coll


def iter_mesh_objects(collection: bpy.types.Collection):
    for obj in collection.objects:
        if obj.type == "MESH":
            yield obj


def world_bbox(collection: bpy.types.Collection):
    coords = []
    for obj in iter_mesh_objects(collection):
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
        "min_m": (min_v.x, min_v.y, min_v.z),
        "max_m": (max_v.x, max_v.y, max_v.z),
        "center_m": (center.x, center.y, center.z),
        "size_m": (size.x, size.y, size.z),
        "size_mm": (size.x * 1000.0, size.y * 1000.0, size.z * 1000.0),
    }


def mesh_stats(collection: bpy.types.Collection) -> dict:
    verts = edges = polys = tris = 0
    mesh_objects = 0
    object_names = []
    for obj in iter_mesh_objects(collection):
        mesh_objects += 1
        object_names.append(obj.name)
        me = obj.data
        verts += len(me.vertices)
        edges += len(me.edges)
        polys += len(me.polygons)
        # triangle count from polygon loop lengths
        for poly in me.polygons:
            n = len(poly.vertices)
            if n >= 3:
                tris += n - 2
    return {
        "mesh_object_count": mesh_objects,
        "object_names": object_names,
        "vertex_count": verts,
        "edge_count": edges,
        "face_count": polys,
        "triangle_count": tris,
    }


def translate_collection(collection: bpy.types.Collection, dx: float, dy: float = 0.0, dz: float = 0.0) -> None:
    for obj in collection.objects:
        obj.location.x += dx
        obj.location.y += dy
        obj.location.z += dz


def align_bottoms(trad: bpy.types.Collection, ai: bpy.types.Collection) -> None:
    """Put both models so their bbox bottoms sit at Z=0."""
    for coll in (trad, ai):
        bb = world_bbox(coll)
        if bb is None:
            continue
        dz = -bb["min_m"][2]
        translate_collection(coll, 0.0, 0.0, dz)
        log(f"Aligned {coll.name} bottom by dz={dz*1000:.3f} mm")


def setup_world_and_lights() -> None:
    world = bpy.data.worlds.new("BaselineWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.85, 0.87, 0.90, 1.0)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])

    # Key + fill lights
    def add_light(name, energy, loc, size=0.3):
        light_data = bpy.data.lights.new(name=name, type="AREA")
        light_data.energy = energy
        light_data.size = size
        light_obj = bpy.data.objects.new(name, light_data)
        light_obj.location = loc
        bpy.context.scene.collection.objects.link(light_obj)
        return light_obj

    add_light("KeyLight", 250.0, (0.4, -0.8, 0.9), 0.5)
    add_light("FillLight", 80.0, (-0.6, 0.4, 0.6), 0.6)
    add_light("RimLight", 60.0, (0.0, 0.8, 0.5), 0.4)


def ensure_camera() -> bpy.types.Object:
    cam_data = bpy.data.cameras.new("BaselineCamera")
    cam_data.lens = 50
    cam = bpy.data.objects.new("BaselineCamera", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def look_at(cam: bpy.types.Object, target: Vector, location: Vector) -> None:
    cam.location = location
    direction = target - location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def set_collection_visibility(collection: bpy.types.Collection, visible: bool) -> None:
    # Hide via exclude on view layer + hide_render/viewport
    for obj in collection.objects:
        obj.hide_viewport = not visible
        obj.hide_render = not visible
        obj.hide_set(not visible)


def combined_bbox(collections) -> dict | None:
    coords = []
    for coll in collections:
        for obj in iter_mesh_objects(coll):
            if obj.hide_render:
                continue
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
    return {"min": min_v, "max": max_v, "size": size, "center": center}


def frame_camera(cam: bpy.types.Object, collections, view: str) -> None:
    bb = combined_bbox(collections)
    if bb is None:
        return
    center = bb["center"]
    size = bb["size"]
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    cam.data.type = "PERSP"
    cam.data.lens = 50
    cam.data.sensor_width = 36
    fov_y = 2.0 * math.atan((cam.data.sensor_width / cam.data.lens) * (9 / 16) / 2.0)
    dist_h = (half_h * 1.35) / max(math.tan(fov_y * 0.5), 1e-6)
    dist_w = (half_w * 1.45) / max(math.tan(fov_y * 0.5 * (16 / 9)), 1e-6)
    dist = max(dist_h, dist_w, 0.45)

    if view == "front":
        loc = Vector((center.x, center.y - dist, center.z + half_h * 0.05))
    elif view == "back":
        loc = Vector((center.x, center.y + dist, center.z + half_h * 0.05))
    elif view == "right":
        loc = Vector((center.x + dist, center.y, center.z + half_h * 0.05))
    elif view == "top":
        loc = Vector((center.x, center.y, center.z + dist * 1.15))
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
    if reference == 0:
        return float("nan")
    return abs(measured - reference) / reference * 100.0


def write_metrics(payload: dict) -> None:
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = METRICS_DIR / "baseline_metrics.json"
    csv_path = METRICS_DIR / "baseline_metrics.csv"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    rows = []
    for key in ("traditional", "ai_meshy6lite_v01"):
        m = payload[key]
        size = m["bbox_mm"]
        ref = m["report_ref_mm"]
        rows.append(
            {
                "model": key,
                "mesh_objects": m["stats"]["mesh_object_count"],
                "vertices": m["stats"]["vertex_count"],
                "faces": m["stats"]["face_count"],
                "triangles": m["stats"]["triangle_count"],
                "width_mm": round(size[0], 3),
                "depth_mm": round(size[1], 3),
                "height_mm": round(size[2], 3),
                "ref_width_mm": ref[0],
                "ref_depth_mm": ref[1],
                "ref_height_mm": ref[2],
                "width_dev_pct": round(pct_dev(size[0], ref[0]), 3),
                "depth_dev_pct": round(pct_dev(size[1], ref[1]), 3),
                "height_dev_pct": round(pct_dev(size[2], ref[2]), 3),
            }
        )
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    log(f"Wrote {json_path}")
    log(f"Wrote {csv_path}")


def write_notes(payload: dict) -> None:
    NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
    trad = payload["traditional"]
    ai = payload["ai_meshy6lite_v01"]
    text = f"""# Baseline Known Issues and Notes

Generated: {payload['generated_at']}

## Source limitation

The AI package used here is **Meshy 6 Lite v01** (`SnowGlobe_AI_v0.1.0`), which already includes classmate A's material / glass / scale adjustments.

**The raw unrefined Meshy 6 Lite generation file was not available locally.**  
Therefore this baseline must **not** be treated as an unmodified generation result. Later comparisons that need “original AI vs optimized AI” require the raw export from classmate A.

## Unit / import settings used

- Scene: Metric, Unit Scale = 1, length display in millimeters
- Traditional OBJ import scale = **0.001** (coordinates stored in mm)
- AI OBJ import scale = **1** (coordinates stored in m)
- OBJ axes: Forward = -Z, Up = Y
- AI model translated +300 mm on X for side-by-side viewing
- Both models bottom-aligned to Z = 0

## Measured vs report dimensions

| Model | Measured W×D×H (mm) | Report W×D×H (mm) | |ΔW|% | |ΔD|% | |ΔH|% |
| --- | --- | --- | ---: | ---: | ---: |
| Traditional | {trad['bbox_mm'][0]:.2f} × {trad['bbox_mm'][1]:.2f} × {trad['bbox_mm'][2]:.2f} | {trad['report_ref_mm'][0]:.2f} × {trad['report_ref_mm'][1]:.2f} × {trad['report_ref_mm'][2]:.2f} | {pct_dev(trad['bbox_mm'][0], trad['report_ref_mm'][0]):.2f} | {pct_dev(trad['bbox_mm'][1], trad['report_ref_mm'][1]):.2f} | {pct_dev(trad['bbox_mm'][2], trad['report_ref_mm'][2]):.2f} |
| AI Meshy 6 Lite v01 | {ai['bbox_mm'][0]:.2f} × {ai['bbox_mm'][1]:.2f} × {ai['bbox_mm'][2]:.2f} | {ai['report_ref_mm'][0]:.2f} × {ai['report_ref_mm'][1]:.2f} × {ai['report_ref_mm'][2]:.2f} | {pct_dev(ai['bbox_mm'][0], ai['report_ref_mm'][0]):.2f} | {pct_dev(ai['bbox_mm'][1], ai['report_ref_mm'][1]):.2f} | {pct_dev(ai['bbox_mm'][2], ai['report_ref_mm'][2]):.2f} |

## Mesh statistics

| Model | Mesh objects | Vertices | Faces | Triangles |
| --- | ---: | ---: | ---: | ---: |
| Traditional | {trad['stats']['mesh_object_count']} | {trad['stats']['vertex_count']} | {trad['stats']['face_count']} | {trad['stats']['triangle_count']} |
| AI Meshy 6 Lite v01 | {ai['stats']['mesh_object_count']} | {ai['stats']['vertex_count']} | {ai['stats']['face_count']} | {ai['stats']['triangle_count']} |

Traditional object names: {', '.join(trad['stats']['object_names'])}

## Known issues carried from A's AI report (for baseline context)

- Single fused mesh (not independently editable components)
- Uneven glass transparency / dark seams on snow rim (rear inspection)
- Some decoration detail loss; bow geometry fused
- Width/depth larger than traditional reference at 200 mm height
- Lettering is textured rather than engraved geometry
- Manufacturability (wall thickness / fit) not assessed here (classmate C)

## Outputs

- Blender scene: `{OUT_BLEND}`
- Metrics JSON/CSV: `{METRICS_DIR}`
- Screenshots: `{SHOT_DIR}`
"""
    NOTES_PATH.write_text(text, encoding="utf-8")
    log(f"Wrote {NOTES_PATH}")


def main() -> int:
    try:
        if not TRAD_OBJ.exists():
            raise FileNotFoundError(TRAD_OBJ)
        if not AI_OBJ.exists():
            raise FileNotFoundError(AI_OBJ)

        reset_scene()
        setup_world_and_lights()

        log("Importing traditional model...")
        trad_coll = import_obj(TRAD_OBJ, scale=0.001, collection_name="Traditional")
        log("Importing AI Meshy 6 Lite v01...")
        ai_coll = import_obj(AI_OBJ, scale=1.0, collection_name="AI_Meshy6Lite_v01")

        # Side-by-side placement then bottom align
        translate_collection(ai_coll, AI_OFFSET_X_M, 0.0, 0.0)
        align_bottoms(trad_coll, ai_coll)

        trad_bb = world_bbox(trad_coll)
        ai_bb = world_bbox(ai_coll)
        if trad_bb is None or ai_bb is None:
            raise RuntimeError("Failed to compute bounding boxes")

        trad_stats = mesh_stats(trad_coll)
        ai_stats = mesh_stats(ai_coll)

        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "blender_version": bpy.app.version_string,
            "import_settings": {
                "unit_system": "METRIC",
                "unit_scale": 1.0,
                "traditional_import_scale": 0.001,
                "ai_import_scale": 1.0,
                "forward": "-Z",
                "up": "Y",
                "ai_offset_x_mm": AI_OFFSET_X_M * 1000.0,
            },
            "source_files": {
                "traditional_obj": str(TRAD_OBJ),
                "ai_obj": str(AI_OBJ),
                "ai_version_note": "Meshy 6 Lite v01 (post material/glass/scale adjustments by classmate A); raw generation unavailable",
            },
            "traditional": {
                "bbox_mm": list(trad_bb["size_mm"]),
                "report_ref_mm": list(REF_TRAD_MM),
                "stats": trad_stats,
            },
            "ai_meshy6lite_v01": {
                "bbox_mm": list(ai_bb["size_mm"]),
                "report_ref_mm": list(REF_AI_MM),
                "stats": ai_stats,
            },
        }

        write_metrics(payload)
        write_notes(payload)

        cam = ensure_camera()
        SHOT_DIR.mkdir(parents=True, exist_ok=True)

        # Side-by-side views
        set_collection_visibility(trad_coll, True)
        set_collection_visibility(ai_coll, True)
        for view in ("oblique", "front", "top"):
            frame_camera(cam, [trad_coll, ai_coll], view)
            render_to(SHOT_DIR / f"compare_{view}.png")

        # Traditional only
        set_collection_visibility(trad_coll, True)
        set_collection_visibility(ai_coll, False)
        for view in ("oblique", "front", "back", "right", "top"):
            frame_camera(cam, [trad_coll], view)
            render_to(SHOT_DIR / f"traditional_{view}.png")

        # AI only
        set_collection_visibility(trad_coll, False)
        set_collection_visibility(ai_coll, True)
        for view in ("oblique", "front", "back", "right", "top"):
            frame_camera(cam, [ai_coll], view)
            render_to(SHOT_DIR / f"ai_meshy6lite_v01_{view}.png")

        # Restore both visible for saved scene
        set_collection_visibility(trad_coll, True)
        set_collection_visibility(ai_coll, True)
        frame_camera(cam, [trad_coll, ai_coll], "oblique")

        OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
        log(f"Saved {OUT_BLEND}")
        log("Step 2 baseline build finished successfully")
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
