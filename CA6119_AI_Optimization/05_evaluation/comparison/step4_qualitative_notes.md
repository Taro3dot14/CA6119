# Step 4 · Qualitative checklist notes

Date: 2026-12-15 (updated: GPT primary = EXP06G)  
Judgment set: Pass / Partial / Fail / Unknown  
Evidence: unified EEVEE studio renders under `05_evaluation/screenshots/step4/`, prior experiment screenshots, and mesh/object inspection in `Step4_Unified_Compare.blend`.  
Reference height: 200 mm (uniform scale). Traditional Blender model is the structural reference, not an AI candidate.

Primary AI candidates: **Meshy 6 Lite v01**, **Hunyuan Studio V3.6**, **GPT + Blender EXP06G**.  
Protocol appendix: **EXP06F** (long task + isolated execution).  
Other appendix: Hunyuan HF Gen Shape; Hi3D preview screenshots only.

## Why G is primary (not F)

- G uses a **one-line** prompt and a **separate GPT account**, closer to Meshy/Hunyuan “image-only” product input.
- F keeps value as a **method appendix**: ephemeral CLI, long `task.txt`, AppContainer Blender seal.
- Both share the registered `input.png`; neither should be treated as Meshy-style neural image-to-3D.

## 4.1 Gate check (basic conditions)

| Model | Cover+base+interior | True 3D ornaments | Severe irreparable defect | OBJ usable | Editable enough |
| --- | --- | --- | --- | --- | --- |
| Meshy 6 Lite v01 | Yes | Yes | No | Yes | Limited (1 fused mesh) |
| Hunyuan Studio V3.6 | Mostly (dome often incomplete) | Yes | No for screening | Yes | Limited (1 fused mesh) |
| GPT EXP06G (**primary**) | Yes | Yes (interior hide works) | No | Yes | Strong (69 meshes / groups) |
| GPT EXP06F (appendix) | Yes | Yes | No | Yes | Strong (428 meshes) |
| Hunyuan HF Shape | Outer shell only | No | Yes for final use | Yes | N/A as final |
| Hi3D preview | Appears yes in UI | Unknown | N/A | No | N/A |

## Criterion evidence (primary three)

### Meshy 6 Lite v01
- **Pass:** cover silhouette, wood base, snow, two trees, bunny, three gifts, layout, true 3D interiors.
- **Partial:** uneven glass alpha; fused bows/details; lettering textured; single object.

### Hunyuan Studio V3.6
- **Pass:** base, snow, trees, bunny, gifts as volumes; lettering readable.
- **Partial:** glass often open/arched shell; weaker transparency continuity; single fused mesh.

### GPT + Blender EXP06G (primary)
- **Pass:** separable glass/base/snow/trees/bunny/gifts; interior clay confirms volumetric ornaments; lettering geometric; glass hide works (`Blown glass | double wall`).
- **Partial:** bows/branch tips are authored estimates; absolute scale imposed after generation (200 mm).
- **Notes:** Short prompt; friend account; runtime did not re-open `input.png` (procedural textures).

### GPT + Blender EXP06F (protocol appendix)
Same structural family as G (editable procedural snow globe). Differences are protocol (long task, AppContainer) and denser mesh (428 objects / 1.52M tris; width +1.8% vs trad). Not used as the main GPT slot in strip comparisons.

### Hunyuan HF Gen Shape / Hi3D
Unchanged: HF = outer shell only; Hi3D = preview Unknown for mesh criteria.

## Timing / cost (descriptive)

| Model | Generation / authoring (recorded) | Export cost |
| --- | --- | --- |
| Meshy 6 Lite v01 | From A’s report; free Lite export | 0 |
| Hunyuan Studio V3.6 | ~400+ s class (UI); free daily quota | 0 |
| GPT EXP06G | Friend-account authoring unmetered; Blender ~2.0 s | 0 local |
| GPT EXP06F | Authoring ~540 s CLI; Blender ~1.3 s | 0 local |
