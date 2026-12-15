# Baseline Known Issues and Notes

Generated: 2026-12-14T12:57:56.522184+00:00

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
| Traditional | 237.04 × 237.04 × 200.00 | 237.04 × 237.04 × 200.00 | 0.00 | 0.00 | 0.00 |
| AI Meshy 6 Lite v01 | 248.87 × 248.94 × 200.00 | 248.88 × 248.93 × 200.00 | 0.00 | 0.00 | 0.00 |

## Mesh statistics

| Model | Mesh objects | Vertices | Faces | Triangles |
| --- | ---: | ---: | ---: | ---: |
| Traditional | 9 | 1905314 | 3370985 | 3811340 |
| AI Meshy 6 Lite v01 | 1 | 190279 | 380906 | 380906 |

Traditional object names: Bunny, Gift_Front, Gift_Left, Gift_Right, Glass_Cover, Snow_Insert, Tree_Left, Tree_Right, Wood_Base

## Known issues carried from A's AI report (for baseline context)

- Single fused mesh (not independently editable components)
- Uneven glass transparency / dark seams on snow rim (rear inspection)
- Some decoration detail loss; bow geometry fused
- Width/depth larger than traditional reference at 200 mm height
- Lettering is textured rather than engraved geometry
- Manufacturability (wall thickness / fit) not assessed here (classmate C)

## Outputs

- Blender scene: `D:\CA6119\CA6119_AI_Optimization\02_baseline\SnowGlobe_Baseline_Compare.blend`
- Metrics JSON/CSV: `D:\CA6119\CA6119_AI_Optimization\05_evaluation\metrics`
- Screenshots: `D:\CA6119\CA6119_AI_Optimization\05_evaluation\screenshots\baseline`
