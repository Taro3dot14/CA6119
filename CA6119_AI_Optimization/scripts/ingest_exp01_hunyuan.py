"""Ingest EXP01 Hunyuan3D shape OBJ: scale to 200 mm height, stats, renders."""

from __future__ import annotations

import csv
import json
import math
import shutil
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
EXP = ROOT / "03_model_exploration" / "EXP01_Hunyuan3D"
RAW = EXP / "raw_export" / "white_mesh.obj"
CANON = EXP / "raw_export" / "EXP01_hunyuan3d21_shape.obj"
SHOT = EXP / "screenshots"
OUT_BLEND = EXP / "EXP01_hunyuan3d21_shape.blend"
METRICS_JSON = EXP / "notes" / "metrics.json"
LOG_CSV = ROOT / "03_model_exploration" / "experiment_log.csv"
TARGET_HEIGHT_M = 0.200


def log(msg: str) -> None:
    print(f"[exp01] {msg}", flush=True)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 1024
    sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"


def setup_lights() -> None:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.82, 0.84, 0.87, 1.0)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])

    def add(name, energy, loc):
        data = bpy.data.lights.new(name, type="AREA")
        data.energy = energy
        data.size = 0.5
        obj = bpy.data.objects.new(name, data)
        obj.location = loc
        bpy.context.scene.collection.objects.link(obj)

    add("Key", 300, (0.5, -0.8, 0.9))
    add("Fill", 100, (-0.7, 0.3, 0.6))


def import_obj(path: Path):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(
        filepath=str(path),
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        global_scale=1.0,
    )
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def bbox_world(objs):
    coords = []
    for obj in objs:
        for c in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(c))
    xs = [v.x for v in coords]
    ys = [v.y for v in coords]
    zs = [v.z for v in coords]
    min_v = Vector((min(xs), min(ys), min(zs)))
    max_v = Vector((max(xs), max(ys), max(zs)))
    return min_v, max_v, max_v - min_v, (min_v + max_v) * 0.5


def mesh_stats(objs):
    v = e = f = t = 0
    for obj in objs:
        me = obj.data
        v += len(me.vertices)
        e += len(me.edges)
        f += len(me.polygons)
        for p in me.polygons:
            n = len(p.vertices)
            if n >= 3:
                t += n - 2
    return {
        "mesh_object_count": len(objs),
        "vertex_count": v,
        "edge_count": e,
        "face_count": f,
        "triangle_count": t,
        "object_names": [o.name for o in objs],
    }


def look_at(cam, target, loc):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


def frame_and_render(cam, objs, view: str, path: Path):
    min_v, max_v, size, center = bbox_world(objs)
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    cam.data.lens = 50
    cam.data.sensor_width = 36
    fov_y = 2.0 * math.atan((36 / 50) * 0.5 / 2.0)  # square-ish approx
    # For 1024x1024, use square FOV
    fov = 2.0 * math.atan((36 / 50) / 2.0)
    dist = max((half_h * 1.4) / math.tan(fov * 0.5), (half_w * 1.4) / math.tan(fov * 0.5), 0.4)
    if view == "front":
        loc = Vector((center.x, center.y - dist, center.z))
    elif view == "back":
        loc = Vector((center.x, center.y + dist, center.z))
    elif view == "right":
        loc = Vector((center.x + dist, center.y, center.z))
    elif view == "top":
        loc = Vector((center.x, center.y, center.z + dist * 1.2))
    else:
        loc = Vector((center.x + dist * 0.7, center.y - dist * 0.85, center.z + half_h * 0.45))
    look_at(cam, center, loc)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {path}")


def update_csv(metrics: dict) -> None:
    rows = []
    with LOG_CSV.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        for row in reader:
            if row.get("Experiment_ID") == "EXP01":
                row.update(
                    {
                        "Platform": "Tencent Hunyuan3D",
                        "Model_Version": "Hunyuan3D-2.1 (HF Space Gen Shape)",
                        "Input_Image": str(EXP / "input" / "input.png"),
                        "Input_Mode": "Single Image",
                        "Generation_Settings": "Gen Shape; Simplify=off; export obj via Transform",
                        "Seed": "unknown",
                        "Generation_Time_sec": "",
                        "Export_Format": "OBJ",
                        "Triangle_Count": str(metrics["triangle_count"]),
                        "Generation_Cost": "0 (HF ZeroGPU)",
                        "Export_Cost": "0",
                        "Export_Path": str(CANON),
                        "Main_Findings": metrics["findings"],
                        "Status": "Exported",
                    }
                )
            rows.append(row)
    with LOG_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    try:
        if not RAW.exists():
            raise FileNotFoundError(RAW)
        if RAW.resolve() != CANON.resolve():
            shutil.copy2(RAW, CANON)
            log(f"Copied to {CANON.name}")

        reset_scene()
        setup_lights()
        objs = import_obj(CANON)
        if not objs:
            raise RuntimeError("No mesh imported")

        # Join for simpler scale if multiple
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]

        min_v, max_v, size0, center0 = bbox_world(objs)
        raw_mm = (size0.x * 1000, size0.y * 1000, size0.z * 1000)
        log(f"Raw bbox mm: {raw_mm}")
        if size0.z <= 1e-9:
            raise RuntimeError("Degenerate height")
        scale = TARGET_HEIGHT_M / size0.z
        for o in objs:
            o.scale = o.scale * scale
            bpy.context.view_layer.update()
        # apply scale
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

        # bottom to Z=0
        min_v, max_v, size, center = bbox_world(objs)
        dz = -min_v.z
        for o in objs:
            o.location.z += dz
        bpy.context.view_layer.update()
        min_v, max_v, size, center = bbox_world(objs)
        size_mm = (size.x * 1000, size.y * 1000, size.z * 1000)
        stats = mesh_stats(objs)

        # simple clay material for visibility
        mat = bpy.data.materials.new("Clay")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.75, 0.75, 0.78, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.55
        for o in objs:
            if o.data.materials:
                o.data.materials[0] = mat
            else:
                o.data.materials.append(mat)

        cam_data = bpy.data.cameras.new("Cam")
        cam = bpy.data.objects.new("Cam", cam_data)
        bpy.context.scene.collection.objects.link(cam)
        bpy.context.scene.camera = cam
        SHOT.mkdir(parents=True, exist_ok=True)
        for view in ("oblique", "front", "back", "right", "top"):
            frame_and_render(cam, objs, view, SHOT / f"exp01_{view}.png")

        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

        # vs traditional / meshy width at 200mm height
        trad_w, ai_w = 237.04, 248.88
        findings = (
            f"Shape-only untextured mesh; objects={stats['mesh_object_count']}; "
            f"tris={stats['triangle_count']}; "
            f"size_mm={size_mm[0]:.2f}x{size_mm[1]:.2f}x{size_mm[2]:.2f}; "
            f"width_vs_trad={(size_mm[0]-trad_w)/trad_w*100:.1f}%; "
            f"width_vs_meshy={(size_mm[0]-ai_w)/ai_w*100:.1f}%"
        )
        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source_file": str(RAW),
            "canonical_file": str(CANON),
            "platform": "Tencent Hunyuan3D-2.1 HF Space",
            "mode": "Gen Shape (no texture)",
            "raw_bbox_mm_before_scale": list(raw_mm),
            "scale_applied": scale,
            "bbox_mm_after_height_norm": list(size_mm),
            "target_height_mm": 200.0,
            **stats,
            "findings": findings,
        }
        METRICS_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        update_csv(payload)

        run_md = EXP / "notes" / "run.md"
        run_md.write_text(
            f"""# EXP01 Hunyuan3D — run log

- Status: Exported + ingested
- Input: `../input/input.png`
- Platform URL: https://huggingface.co/spaces/tencent/Hunyuan3D-2.1
- Route: HF Demo · **Gen Shape** (no texture)
- Model version: Hunyuan3D-2.1
- Export: Transform → Download OBJ (`white_mesh.obj`)
- Canonical path: `{CANON}`
- Triangle count: {stats['triangle_count']}
- Mesh objects: {stats['mesh_object_count']} ({', '.join(stats['object_names'])})
- Size after height-normalize to 200 mm: {size_mm[0]:.2f} × {size_mm[1]:.2f} × {size_mm[2]:.2f} mm
- Cost: 0 (HF ZeroGPU / free path)
- Notes: Preview appeared as dark silhouette; shape-only mesh by design. Texture pass (Gen Textured Shape) not required for Round-1 geometry comparison.
- Screenshots: `../screenshots/`
- Blend: `{OUT_BLEND}`
""",
            encoding="utf-8",
        )
        log(findings)
        log("EXP01 ingest complete")
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
