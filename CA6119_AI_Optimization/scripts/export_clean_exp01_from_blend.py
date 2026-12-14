"""Open EXP01 blend, write clean OBJ + metrics/log."""

from __future__ import annotations

import csv
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
EXP = ROOT / "03_model_exploration" / "EXP01_Hunyuan3D"
BLEND = EXP / "EXP01_hunyuan3d21_shape.blend"
CLEAN_OBJ = EXP / "raw_export" / "EXP01_hunyuan3d21_shape_clean.obj"
LOG_CSV = ROOT / "03_model_exploration" / "experiment_log.csv"


def log(msg: str) -> None:
    print(f"[exp01-clean] {msg}", flush=True)


def bbox_mm(objs):
    coords = []
    for obj in objs:
        for c in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(c))
    xs = [v.x for v in coords]
    ys = [v.y for v in coords]
    zs = [v.z for v in coords]
    size = (
        (max(xs) - min(xs)) * 1000,
        (max(ys) - min(ys)) * 1000,
        (max(zs) - min(zs)) * 1000,
    )
    return size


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


def main() -> int:
    try:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND))
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        if not meshes:
            raise RuntimeError("No meshes in blend")

        bpy.ops.object.select_all(action="DESELECT")
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        CLEAN_OBJ.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.obj_export(
            filepath=str(CLEAN_OBJ),
            export_selected_objects=True,
            forward_axis="NEGATIVE_Z",
            up_axis="Y",
            export_materials=False,
        )
        log(f"Wrote clean OBJ {CLEAN_OBJ}")

        size_mm = bbox_mm(meshes)
        st = stats(meshes)
        trad_w, ai_w = 237.04, 248.88
        findings = (
            "Shape-only untextured mesh; outer silhouette shell only; "
            "interior ornaments not recovered; "
            f"tris={st['triangle_count']}; "
            f"size_mm={size_mm[0]:.2f}x{size_mm[1]:.2f}x{size_mm[2]:.2f}; "
            f"width_vs_trad={(size_mm[0]-trad_w)/trad_w*100:.1f}%; "
            f"width_vs_meshy={(size_mm[0]-ai_w)/ai_w*100:.1f}%"
        )
        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source_download": str(EXP / "raw_export" / "white_mesh.obj"),
            "source_note": "Downloaded file begins with %TSD-Header% (nonstandard). Blender imported it; clean OBJ re-exported from blend.",
            "canonical_clean_obj": str(CLEAN_OBJ),
            "platform": "Tencent Hunyuan3D-2.1 HF Space",
            "mode": "Gen Shape (no texture)",
            "bbox_mm_after_height_norm": list(size_mm),
            "target_height_mm": 200.0,
            **st,
            "findings": findings,
            "qualitative_round1": {
                "true_3d_interior": "Fail",
                "usable_as_final_candidate": False,
                "keep_as_comparison_case": True,
            },
        }
        (EXP / "notes" / "metrics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
        (EXP / "notes" / "run.md").write_text(
            f"""# EXP01 Hunyuan3D — run log

- Status: Exported + ingested
- Input: `../input/input.png`
- URL: https://huggingface.co/spaces/tencent/Hunyuan3D-2.1
- Route: HF Demo · Gen Shape (no texture)
- Download: `white_mesh.obj` (file has nonstandard `%TSD-Header%`; Blender could import)
- Clean re-export: `{CLEAN_OBJ.name}`
- Triangle count: {st['triangle_count']}
- Vertices: {st['vertex_count']}
- Size @ 200 mm height: {size_mm[0]:.2f} × {size_mm[1]:.2f} × {size_mm[2]:.2f} mm
- Cost: 0
- Finding: outer snow-globe silhouette only; **no interior trees/bunny/gifts**. Weaker than Meshy 6 Lite for this task. Optional later: Gen Textured Shape / official studio.
- Screenshots: `../screenshots/`
- Blend: `../EXP01_hunyuan3d21_shape.blend`
""",
            encoding="utf-8",
        )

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
        with LOG_CSV.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                clean = {k: (row.get(k) or "") for k in fieldnames}
                if clean["Experiment_ID"] == "EXP01":
                    clean.update(
                        {
                            "Platform": "Tencent Hunyuan3D",
                            "Model_Version": "Hunyuan3D-2.1 (HF Space Gen Shape)",
                            "Input_Image": str(EXP / "input" / "input.png"),
                            "Input_Mode": "Single Image",
                            "Generation_Settings": "Gen Shape; Simplify=off; Transform+Download OBJ",
                            "Seed": "unknown",
                            "Export_Format": "OBJ (clean re-export from Blender)",
                            "Triangle_Count": str(st["triangle_count"]),
                            "Generation_Cost": "0 (HF ZeroGPU)",
                            "Export_Cost": "0",
                            "Export_Path": str(CLEAN_OBJ),
                            "Main_Findings": findings,
                            "Status": "Exported",
                        }
                    )
                rows.append(clean)
        with LOG_CSV.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)

        log(findings)
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
