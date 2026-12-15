# CA6119 — Christmas Snow Globe · AI Modeling

NTU **CA6119** Project Assignment 2: Product Design and Manufacturability Analysis.

**Object:** dry Christmas snow-globe ornament (glass cover, wood base, snow insert, two trees, bunny, three gifts).  
**Deadline:** 2026-12-19 · Repo: https://github.com/Taro3dot14/CA6119

## Team roles

| Member | Focus |
| --- | --- |
| **A** | Traditional Blender CAD; Meshy / Tripo screening; Meshy 6 Lite baseline |
| **This repo (B)** | Extra AI tools, unified eval, optimization, final AI selection, Traditional vs AI comparison |
| **C** | Engineering validation (manifold, wall thickness, fit, manufacturability) |

Upstream A materials: [3d-modeling-and-ai-reconstruction](https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction)

## Quick links

| Item | Path |
| --- | --- |
| Working folder | [`CA6119_AI_Optimization/`](CA6119_AI_Optimization/) |
| Final AI model | [`CA6119_AI_Optimization/06_final_model/`](CA6119_AI_Optimization/06_final_model/) |
| English report | [`CA6119_AI_Optimization/07_report/AI_Optimization_Report.en.md`](CA6119_AI_Optimization/07_report/AI_Optimization_Report.en.md) |
| Handoff for C | [`CA6119_AI_Optimization/07_report/HANDOFF_classmate_C.md`](CA6119_AI_Optimization/07_report/HANDOFF_classmate_C.md) |
| Execution plan (CN) | [`CA6119plan.md`](CA6119plan.md) |

## Final AI selection (2026-12-15)

**Selected:** GPT + Blender **EXP06G** (friend short prompt) + Step 5 **OPT04** post-process.

| | Traditional (A) | Original AI · Meshy 6 Lite v01 | Final AI · GPT-G |
| --- | ---: | ---: | ---: |
| Size @ 200 mm H | 237.04 × 237.04 × 200 | 248.88 × 248.94 × 200 | **237.96 × 237.96 × 200** |
| Width vs traditional | — | +5.0% | **+0.39%** |
| Triangles | 3,811,340 | 380,906 | 404,392 |
| Mesh objects | 9 | 1 (fused) | 69 (grouped) |

**Labeling:** Final is **procedural / hybrid** (GPT-authored Blender Python), not pure neural image-to-3D. Meshy remains the best free **pure I2-3D** baseline in this study.

Course format: `SnowGlobe_AI_Final.obj` (+ MTL). Prefer `.blend` / `.glb` for glass review.

## Repository layout

```text
CA6119/
├── README.md                          # this file
├── CA6119plan.md                      # step-by-step plan (Chinese)
├── CA6119_AI_Optimization/            # main experimental workspace
│   ├── 01_reference/                  # traditional model + shared input image
│   ├── 02_baseline/                   # Meshy 6 Lite v01
│   ├── 03_model_exploration/          # Hunyuan, GPT Blender D–G, etc.
│   ├── 04_optimization/               # OPT01–04
│   ├── 05_evaluation/                 # metrics, screenshots, Step 6–7 notes
│   ├── 06_final_model/                # deliverable package
│   ├── 07_report/                     # English report + C handoff
│   └── scripts/                       # Blender automation (step4–8)
├── 3d-modeling-and-ai-reconstruction-main/   # local copy of A's repo (reference)
└── *.zip                              # local archives (gitignored if listed)
```

Detail for the workspace: [`CA6119_AI_Optimization/README.md`](CA6119_AI_Optimization/README.md).

## Voting comparison (Step 6)

Candidates: **Meshy 6 Lite v01** · **Hunyuan3D Studio V3.6** · **GPT + Blender EXP06G**.  
Appendix only: EXP06F, Hi3D / HF Shape.

Priority used: completeness → geometric accuracy → local detail → **editability** → cost/time.

## Blender / units

- Blender **4.5.17 LTS** (CLI scripts under `CA6119_AI_Optimization/scripts/`)
- Traditional OBJ: coordinates in **mm** (import scale `0.001` in a metric scene)
- AI / Final OBJ: **meters** in Blender export path (import scale `1`)
- OBJ axes: Forward `-Z`, Up `Y`

## Status

Steps **1–8 complete** (exploration → package + report). Manufacturability conclusions await classmate **C**.
