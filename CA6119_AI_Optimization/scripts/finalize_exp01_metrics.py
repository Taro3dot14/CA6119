"""Finalize EXP01 metrics/log after Blender ingest (avoids PowerShell quoting issues)."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import trimesh

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
EXP = ROOT / "03_model_exploration" / "EXP01_Hunyuan3D"
CANON = EXP / "raw_export" / "EXP01_hunyuan3d21_shape.obj"
LOG_CSV = ROOT / "03_model_exploration" / "experiment_log.csv"

# From Blender ingest log (mm interpretation of imported coords * 1000)
RAW_MM = (1987.941026687622, 1985.9628677368164, 1631.7341327667236)


def main() -> None:
    mesh = trimesh.load(str(CANON), force="mesh")
    if isinstance(mesh, trimesh.Scene):
        mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))

    scale = 200.0 / RAW_MM[2]
    size_mm = (RAW_MM[0] * scale, RAW_MM[1] * scale, 200.0)
    trad_w, ai_w = 237.04, 248.88
    tris = int(mesh.faces.shape[0])
    verts = int(mesh.vertices.shape[0])

    # Quick structural hints (not manufacturability claims)
    watertight = bool(getattr(mesh, "is_watertight", False))
    volume = float(mesh.volume) if watertight else None

    findings = (
        "Shape-only untextured mesh; outer snow-globe silhouette only; "
        "no recognizable interior ornaments (trees/bunny/gifts) in renders; "
        f"tris={tris}; size_mm={size_mm[0]:.2f}x{size_mm[1]:.2f}x{size_mm[2]:.2f}; "
        f"width_vs_trad={(size_mm[0]-trad_w)/trad_w*100:.1f}%; "
        f"width_vs_meshy={(size_mm[0]-ai_w)/ai_w*100:.1f}%"
    )

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_file": str(EXP / "raw_export" / "white_mesh.obj"),
        "canonical_file": str(CANON),
        "platform": "Tencent Hunyuan3D-2.1 HF Space",
        "mode": "Gen Shape (no texture)",
        "raw_bbox_mm_before_scale": list(RAW_MM),
        "uniform_scale_to_200mm_height": scale,
        "bbox_mm_after_height_norm": list(size_mm),
        "target_height_mm": 200.0,
        "mesh_object_count": 1,
        "vertex_count": verts,
        "face_count": tris,
        "triangle_count": tris,
        "is_watertight": watertight,
        "volume_if_watertight": volume,
        "object_names": ["white_mesh"],
        "findings": findings,
        "qualitative_round1": {
            "glass_cover_completeness": "Partial (outer dome-like form present)",
            "true_3d_interior": "Fail (interior ornaments not recovered in shape-only result)",
            "usable_as_final_candidate": False,
            "keep_as_comparison_case": True,
        },
    }
    (EXP / "notes" / "metrics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    (EXP / "notes" / "run.md").write_text(
        f"""# EXP01 Hunyuan3D — run log

- Status: Exported + ingested
- Input: `../input/input.png`
- Platform URL: https://huggingface.co/spaces/tencent/Hunyuan3D-2.1
- Route: HF Demo · **Gen Shape** (no texture)
- Model version: Hunyuan3D-2.1
- Export: Transform → Download OBJ (`white_mesh.obj` → `EXP01_hunyuan3d21_shape.obj`)
- Triangle count: {tris}
- Vertices: {verts}
- Size after height-normalize to 200 mm: {size_mm[0]:.2f} × {size_mm[1]:.2f} × {size_mm[2]:.2f} mm
- Cost: 0 (HF ZeroGPU / free path)
- Main finding: recovered an outer snow-globe **silhouette shell**, not the interior scene. Compared with Meshy 6 Lite baseline (true interior 3D), this Round-1 shape-only result is **not** a stronger final candidate. Optional follow-up: Gen Textured Shape or official studio multi-view.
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
                        "Generation_Settings": "Gen Shape; Simplify=off; export obj via Transform",
                        "Seed": "unknown",
                        "Export_Format": "OBJ",
                        "Triangle_Count": str(tris),
                        "Generation_Cost": "0 (HF ZeroGPU)",
                        "Export_Cost": "0",
                        "Export_Path": str(CANON),
                        "Main_Findings": findings,
                        "Status": "Exported",
                    }
                )
            rows.append(clean)
    with LOG_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(json.dumps({"triangle_count": tris, "size_mm": size_mm, "findings": findings}, indent=2))


if __name__ == "__main__":
    main()
