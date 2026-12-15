# Handoff for classmate C — engineering validation

Date: 2026-12-15  
From: AI optimization track (Steps 3–8)  
To: Manufacturability / geometry QA

## What to validate

Wall thickness, watertightness / manifold status, assembly fit (cover ↔ base ↔ insert), and print-oriented cleanup. **Do not treat visual beauty renders as manufacturing proof.**

## Files to use

| Priority | Path | Notes |
| --- | --- | --- |
| Primary CAD review | `06_final_model/SnowGlobe_AI_Final.blend` | Full materials; preferred for glass |
| Course mesh | `06_final_model/SnowGlobe_AI_Final.obj` (+ `.mtl`, `textures/`) | Reimport checked @ 200 mm H |
| Portable | `06_final_model/SnowGlobe_AI_Final.glb` | Shaded preview |
| Provenance | `06_final_model/model_information.md` | Pipeline + limits |
| Reimport log | `06_final_model/reimport_check.json` | Size / triangle check |

Compare against traditional reference:

- `01_reference/traditional_model/SnowGlobe_Complete.obj` (+ textures)
- Target envelope: **237.04 × 237.04 × 200 mm**

Original AI baseline (not the final pick):

- `02_baseline/Meshy_6_Lite/SnowGlobe_AI_v0.1.0/`

## Units

- Final package is authored/exported so that **height ≈ 200 mm** when Blender Metric Unit Scale = 1 and the OBJ is treated in **meters** (Blender default for this export path). Measured reimport: **237.96 × 237.96 × 200.00 mm**.
- Traditional OBJ from A is documented as **millimeter** coordinates — use import scale `0.001` if mixing in one scene (see root `CA6119_AI_Optimization/README.md`).

OBJ import axes used throughout this project: Forward = `-Z`, Up = `Y`.

## Measured Final vs Traditional

| | Traditional | Final AI (GPT-G OPT04) |
| --- | ---: | ---: |
| W × D × H (mm) | 237.04 × 237.04 × 200 | 237.96 × 237.96 × 200 |
| Width deviation | — | +0.39% |
| Triangles | 3,811,340 | 404,392 |
| Mesh objects | 9 named | 69 (grouped collections) |

## Labeling (required in any shared write-up)

Final AI = **GPT + Blender Python (procedural / hybrid)** from EXP06G short prompt + Step 5 OPT04.  
It is **not** a pure Meshy/Hunyuan neural mesh.

## Known defects / caveats (do not invent fixes as “already done”)

- Hidden surfaces, bows, and branch tips are **authored estimates**, not scanned.
- OBJ glass / PBR is incomplete vs BLEND; transparency may look wrong in OBJ viewers.
- Part interfaces (cover seat, snow insert, gift seats) were **not** thickness-checked here.
- Some texture sources were packed Blender images; MTL maps point to `textures/*.png` with sanitized filenames.
- Internal `_ref_scaled_from_seal.*` under `06_final_model/` are backup refs only — **not** the deliverable.

## Suggested C checklist

1. Import BLEND (or OBJ) and confirm envelope ≈ 238 × 238 × 200 mm.  
2. Separate Glass / Base / Snow / Trees / Bunny / Gifts; check non-manifold edges.  
3. Measure glass wall thickness vs traditional ~2.13 mm (may differ).  
4. Check cover opening vs base / snow insert clearance.  
5. Note any Boolean or print repairs you apply; keep originals untouched.

## Contact evidence if needed

- Selection: `05_evaluation/comparison/step6_final_selection.md`  
- Trad vs AI: `05_evaluation/comparison/step7_traditional_vs_ai.md`  
- English report: `07_report/AI_Optimization_Report.en.md`
