# Step 5 · AI model optimization summary

Date: 2026-12-15

## Selection (1–2 models)

From Step 4, optimize:

1. **Meshy 6 Lite v01** — strong single-mesh interiors; weak editability / glass seams  
2. **GPT + Blender EXP06G** — best proportions and native part editability (primary GPT control)

**Not selected for deep optimize:** Hunyuan Studio V3.6 (incomplete glass relative to Meshy/G; kept as Step 3/4 comparator only).

## 5.1 Multi-view generation

### Done locally
Traditional Blender multi-view references (same height framing family as Step 4):

`04_optimization/OPT01_multiview_refs/`

- `trad_front.png` / `trad_back.png` / `trad_left.png` / `trad_right.png` / `trad_top.png` / `trad_oblique.png`
- `single_view_input.png` (shared experiment image copy)

### Platform AI multi-view (manual, free quota)
Neural multi-view requires uploading these views to a platform UI (Hunyuan Studio supports multi-view). **Not executed unpaid / without confirmation** in this run.

Follow: `04_optimization/notes/MANUAL_HUNYUAN_MULTIVIEW.md`

Until a multi-view export is obtained, single-view Meshy / Hunyuan / GPT-G remain the quantitative baseline.

## 5.2 Component-wise generation

### Done locally
Component reference images from the traditional model:

`04_optimization/OPT02_component_refs/`

- Interior assembly (glass hidden): `interior_assembly_*.png`
- Glass only (transparent): `glass_only_*.png`
- Opaque grey glass geometry cue: `glass_opaque_grey_front.png`

### Interpretation
- Separate neural jobs for “glass only” vs “interior only” were **prepared but not purchased/run** on Meshy/Hunyuan (same no-fee rule).
- **GPT EXP06G already satisfies the hybrid/component goal in practice:** glass, base, snow, trees, bunny, gifts are separate meshes. Label remains **GPT + Blender procedural / hybrid**, not pure image-to-3D.
- Meshy `Separate by Loose Parts` on a duplicate produced **4** objects (not 9 clean BOM parts). Useful partial split; not a full component-wise AI generation.

## 5.3 Blender post-processing

### OPT03 · Meshy
Folder: `04_optimization/OPT03_meshy_postprocess/`

| Action | Result |
| --- | --- |
| Material glass tuning (transmission / IOR / hashed blend) | Applied on material copies |
| `mesh.separate(LOOSE)` | **1 → 4** mesh objects; triangle count unchanged (380,906) |
| Size @ 200 mm | unchanged 248.88 × 248.94 × 200 |
| Exports | `Meshy6Lite_v01_post.blend`, `.obj` |
| Before/after | `before/`, `after/` |

Honest limit: fused topology still prevents clean 9-part manufacturing split; glass/material and partial loose split are the real gains.

### OPT04 · GPT EXP06G
Folder: `04_optimization/OPT04_gptg_postprocess/`

| Action | Result |
| --- | --- |
| Group into major collections | Glass 1, Base 1, Snow 4, Tree L/R 15+15, Bunny 15, Gifts 18 |
| Glass transmission tune | Applied |
| Exports | `EXP06G_post.blend`, `.obj` (source sealed G untouched) |
| Before/after / interior | `before/`, `after/` |

This is **organization + material polish**, not a new generation. Origin remains friend-account short-prompt procedural script.

## Re-check vs Step 4 criteria

| Model after Step 5 | Gate (complete / true 3D / export / editable) | Notes |
| --- | --- | --- |
| Meshy post | Pass / Pass / Pass / **Improved Partial** (4 objs) | Still not 9 editable CAD parts |
| GPT-G post | Pass / Pass / Pass / **Pass** (grouped) | Best editability candidate for Step 6 |
| Hunyuan Studio | unchanged | Comparator only |

## Outputs index

| Path | Role |
| --- | --- |
| `scripts/step5_optimize.py` | Main automation |
| `scripts/step5_rerender_gptg.py` | GPT-G framing fix renders |
| `notes/step5_reports.json` | Machine summary |
| `notes/MANUAL_HUNYUAN_MULTIVIEW.md` | Optional 5.1 platform follow-up |

## Next

Step 6 final selection among Meshy (post), Hunyuan Studio, GPT-G (post), with Traditional as reference.
