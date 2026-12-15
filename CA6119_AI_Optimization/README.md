# CA6119 AI Optimization — Christmas Snow Globe

Working directory for AI 3D model exploration, optimization, selection, and comparison against the traditional Blender model.

Course: NTU CA6119 Project Assignment 2  
Target object: Christmas Snow Globe Ornament (dry display, nine main components)  
Deadline: 2026-12-19

## Scope

This folder covers **AI tool exploration, unified evaluation, optimization, final selection, and Traditional vs AI comparison**.

It does **not** replace:

- Classmate A's original Blender modeling and Meshy/Tripo screening
- Classmate C's engineering validation (manifold / watertight / wall thickness / manufacturability)

Upstream source materials (read-only reference):

- Local clone/docs: `D:\CA6119\3d-modeling-and-ai-reconstruction-main\`
- GitHub: https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction

## Directory layout

```text
CA6119_AI_Optimization/
├── 01_reference/          # Traditional model, images, reports
├── 02_baseline/           # Meshy 6 Lite baseline (A's selected export)
├── 03_model_exploration/  # New AI platform experiments
├── 04_optimization/       # Multi-view / component-wise / post-process
├── 05_evaluation/         # Screenshots, metrics, comparison tables
├── 06_final_model/        # Final selected AI model deliverables
├── 07_report/             # English technical report drafts
├── scripts/               # Blender/Python automation
└── README.md
```

## Local environment (checked 2026-12-14)

| Tool / package | Status |
| --- | --- |
| Python | 3.13.12 (`D:\Anaconda`) |
| pip | 26.0.1 |
| Git | 2.54.0 |
| Blender | **4.5.17 LTS** at `D:\software\blender.exe` (not on PATH) |
| Blender Python API | OK (`bpy` via `blender -b --python-expr`) |
| numpy | 2.4.4 |
| Pillow | 12.2.0 |
| OpenCV (cv2) | 4.13.0 |
| trimesh | 5.2.5 |
| pandas | 3.1.2 |

### Blender CLI examples

```powershell
& "D:\software\blender.exe" --version
& "D:\software\blender.exe" -b --python-expr "import bpy; print(bpy.app.version_string)"
& "D:\software\blender.exe" -b -P .\scripts\some_script.py
```

**Units reminder (from A's README):**

- Traditional OBJ coordinates are in **millimeters**
- AI OBJ coordinates are in **meters**
- OBJ import: Forward = `-Z`, Up = `Y`
- Same scene comparison: Metric, Unit Scale = `1`; import scale traditional `0.001`, AI `1`

## Baseline assets

| Asset | Path |
| --- | --- |
| Traditional OBJ | `01_reference/traditional_model/SnowGlobe_Complete.obj` (+ MTL + `textures/`) |
| AI Meshy 6 Lite OBJ (v0.1.0) | `02_baseline/Meshy_6_Lite/SnowGlobe_AI_v0.1.0/SnowGlobe_AI.obj` (+ MTL + `textures/`) |
| Unified input image | `01_reference/images/ai/input.png` |
| Traditional report | `01_reference/reports/Traditional_Modeling_Report.en.md` |
| AI report | `01_reference/reports/AI_Reconstruction_Report.en.md` |

Original ZIPs remain at `D:\CA6119\` (not duplicated under `source_archives/` to save disk space). See `01_reference/source_archives/ARCHIVE_LOCATIONS.md`.

## Missing inputs to request from classmate A

Please obtain these if available (do not invent substitutes):

1. Traditional model original `.blend` file
2. `SnowGlobe_AI_Editable.blend` (A's editable AI scene)
3. Raw AI generation export **before** material / post-processing (to separate generation quality from A's refinement)

Until those arrive, baseline work uses the released OBJ packages only, and reports must state that the “original unrefined AI mesh” may be unavailable.

## Progress (2026-12-15)

| Step | Status | Key outputs |
| --- | --- | --- |
| 1–2 | Done | Traditional + Meshy baselines staged |
| 3 | Done | Hunyuan Studio V3.6; GPT EXP06G (primary) / F (appendix) |
| 4 | Done | `05_evaluation/metrics/step4_*` |
| 5 | Done | `04_optimization/OPT01–04` (Final uses OPT04) |
| 6 | Done | Final = GPT-G OPT04 · `05_evaluation/comparison/step6_final_selection.md` |
| 7 | Done | Trad vs Meshy vs Final · `05_evaluation/comparison/step7_traditional_vs_ai.md` |
| 8 | Done | `06_final_model/SnowGlobe_AI_Final.*` · report `07_report/AI_Optimization_Report.en.md` · C handoff `07_report/HANDOFF_classmate_C.md` |

**Final AI label:** GPT + Blender Python (procedural / hybrid), not pure image-to-3D.  
**OBJ reimport check:** 237.96 × 237.96 × 200 mm · 404,392 tris · 69 meshes.

## Notes

- Do not modify or overwrite files under `3d-modeling-and-ai-reconstruction-main/` or the root ZIP originals.
- Do not purchase AI-platform credits without explicit confirmation.
- Do not fabricate metrics, renders, or selection results.
