"""Ingest Hunyuan official studio V3.6 GLB: normalize height, stats, renders, log."""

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
EXP = ROOT / "03_model_exploration" / "EXP01_Hunyuan3D"
GLB = EXP / "raw_export" / "EXP01_hunyuan_studio_v36.glb"
SHOT = EXP / "screenshots" / "studio_v36"
OUT_BLEND = EXP / "EXP01_hunyuan_studio_v36.blend"
METRICS = EXP / "notes" / "metrics_studio_v36.json"
RUN = EXP / "notes" / "run_studio_v36.md"
LOG_CSV = ROOT / "03_model_exploration" / "experiment_log.csv"
TARGET_H = 0.200


def log(msg: str) -> None:
    print(f"[exp01-studio] {msg}", flush=True)


def reset() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 1024
    sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"
    eevee = getattr(sc, "eevee", None)
    if eevee and hasattr(eevee, "use_raytracing"):
        try:
            eevee.use_raytracing = True
        except Exception:
            pass


def lights() -> None:
    world = bpy.data.worlds.new("W")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.82, 0.84, 0.87, 1.0)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    for name, e, loc in [
        ("Key", 280, (0.45, -0.85, 0.95)),
        ("Fill", 90, (-0.7, 0.35, 0.55)),
        ("Rim", 70, (0.1, 0.9, 0.5)),
    ]:
        d = bpy.data.lights.new(name, "AREA")
        d.energy = e
        d.size = 0.45
        o = bpy.data.objects.new(name, d)
        o.location = loc
        bpy.context.scene.collection.objects.link(o)


def import_glb(path: Path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def bbox(objs):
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


def stats(objs):
    v = e = f = t = 0
    names = []
    for obj in objs:
        names.append(obj.name)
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
        "object_names": names,
        "vertex_count": v,
        "edge_count": e,
        "face_count": f,
        "triangle_count": t,
    }


def look_at(cam, target, loc):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


def render_view(cam, objs, view: str, path: Path):
    min_v, max_v, size, center = bbox(objs)
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    cam.data.lens = 50
    cam.data.sensor_width = 36
    fov = 2.0 * math.atan((36 / 50) / 2.0)
    dist = max((half_h * 1.4) / math.tan(fov * 0.5), (half_w * 1.4) / math.tan(fov * 0.5), 0.4)
    if view == "front":
        loc = Vector((center.x, center.y - dist, center.z))
    elif view == "back":
        loc = Vector((center.x, center.y + dist, center.z))
    elif view == "right":
        loc = Vector((center.x + dist, center.y, center.z))
    elif view == "top":
        loc = Vector((center.x, center.y, center.z + dist * 1.15))
    else:
        loc = Vector((center.x + dist * 0.7, center.y - dist * 0.85, center.z + half_h * 0.45))
    look_at(cam, center, loc)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {path.name}")


def upsert_csv(row_update: dict) -> None:
    fieldnames = [
        "Experiment_ID",
        "Platform",
        "Model_Version",
        "Input_Image",
        "Input_Mode",
        "Generation_Settings",
        "Seed",
        "Generation_Time_sec",
        "Export_Format",
        "Triangle_Count",
        "Generation_Cost",
        "Export_Cost",
        "Export_Path",
        "Main_Findings",
        "Status",
    ]
    rows = []
    found = False
    if LOG_CSV.exists():
        with LOG_CSV.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                clean = {k: (row.get(k) or "") for k in fieldnames}
                if clean["Experiment_ID"] == row_update["Experiment_ID"]:
                    clean.update(row_update)
                    found = True
                rows.append(clean)
    if not found:
        rows.append({k: row_update.get(k, "") for k in fieldnames})
    with LOG_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    try:
        if not GLB.exists():
            raise FileNotFoundError(GLB)
        reset()
        lights()
        objs = import_glb(GLB)
        if not objs:
            raise RuntimeError("No meshes from GLB")

        min_v, max_v, size0, _ = bbox(objs)
        raw_mm = (size0.x * 1000, size0.y * 1000, size0.z * 1000)
        log(f"Raw bbox mm: {raw_mm}")
        if size0.z < 1e-9:
            raise RuntimeError("Degenerate height")
        scale = TARGET_H / size0.z
        for o in objs:
            o.scale = o.scale * scale
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

        min_v, max_v, size, center = bbox(objs)
        dz = -min_v.z
        for o in objs:
            o.location.z += dz
        bpy.context.view_layer.update()
        min_v, max_v, size, center = bbox(objs)
        size_mm = (size.x * 1000, size.y * 1000, size.z * 1000)
        st = stats(objs)

        cam_data = bpy.data.cameras.new("Cam")
        cam = bpy.data.objects.new("Cam", cam_data)
        bpy.context.scene.collection.objects.link(cam)
        bpy.context.scene.camera = cam
        for view in ("oblique", "front", "back", "right", "top"):
            render_view(cam, objs, view, SHOT / f"studio_{view}.png")

        # hide nothing; optional solid-ish already textured
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

        trad_w, meshy_w = 237.04, 248.88
        findings = (
            "Official studio V3.6 textured high-poly; interior ornaments visible in preview; "
            f"objs={st['mesh_object_count']}; tris={st['triangle_count']}; "
            f"size_mm={size_mm[0]:.2f}x{size_mm[1]:.2f}x{size_mm[2]:.2f}; "
            f"width_vs_trad={(size_mm[0]-trad_w)/trad_w*100:.1f}%; "
            f"width_vs_meshy={(size_mm[0]-meshy_w)/meshy_w*100:.1f}%"
        )
        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "glb": str(GLB),
            "obj_zip": str(EXP / "raw_export" / "EXP01_hunyuan_studio_v36_obj.zip"),
            "platform": "Tencent Hunyuan3D Official Studio (3d.hunyuan.tencent.com)",
            "model_version": "V3.6 high-poly image-to-3D",
            "settings": {
                "mode": "图生3D / 单图",
                "face_option_selected_in_ui": "2M",
                "texture": "on (delighting on; 2K png requested)",
                "ui_reported_faces_vertices": "488080 faces / 321220 verts (studio overlay)",
            },
            "raw_bbox_mm": list(raw_mm),
            "scale_to_200mm_height": scale,
            "bbox_mm_after_norm": list(size_mm),
            **st,
            "findings": findings,
        }
        METRICS.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        RUN.write_text(
            f"""# EXP01B Hunyuan Official Studio V3.6 — run log

- Status: Exported + ingested
- Site: https://3d.hunyuan.tencent.com/studio/creation/model/high
- Input: `../input/input.png` (single image)
- Model: **V3.6** high-poly, texture on
- UI face option: 2M (studio overlay showed ~488k faces / ~321k verts)
- Downloads:
  - `{GLB.name}`
  - `EXP01_hunyuan_studio_v36_obj.zip` (obj+mtl+pbr textures)
- Measured triangles (Blender): {st['triangle_count']}
- Mesh objects: {st['mesh_object_count']}
- Size @ 200 mm height: {size_mm[0]:.2f} × {size_mm[1]:.2f} × {size_mm[2]:.2f} mm
- Remaining daily gens after run: 4 (from UI screenshot)
- Cost: free daily quota (no paid upgrade)
- Visual note: preview retained glass + interior trees/bunny/gifts much better than HF Gen Shape shell.
- Screenshots: `../screenshots/studio_v36/`
- Blend: `{OUT_BLEND.name}`
""",
            encoding="utf-8",
        )
        upsert_csv(
            {
                "Experiment_ID": "EXP01B",
                "Platform": "Tencent Hunyuan3D Official Studio",
                "Model_Version": "V3.6 high-poly image-to-3D + texture",
                "Input_Image": str(EXP / "input" / "input.png"),
                "Input_Mode": "Single Image",
                "Generation_Settings": "高模; 图生3D; 单图; face UI=2M; texture on; delighting on; tex 2K png",
                "Seed": "n/a",
                "Generation_Time_sec": "~400+",
                "Export_Format": "GLB+OBJ zip",
                "Triangle_Count": str(st["triangle_count"]),
                "Generation_Cost": "0 (daily free quota)",
                "Export_Cost": "0",
                "Export_Path": str(GLB),
                "Main_Findings": findings,
                "Status": "Exported",
            }
        )
        log(findings)
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
