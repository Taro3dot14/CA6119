# SnowGlobe_AI_Final — model information

## Selection

- **Decision date:** 2026-12-15  
- **Selected pipeline:** GPT + Blender Python · **EXP06G** (friend-account short prompt) + Step 5 OPT04 post-process  
- **Not pure image-to-3D:** procedural script authored from a single attached PNG; see Step 6 note.

## Provenance

| Stage | Location |
| --- | --- |
| Input image | `03_model_exploration/EXP06_GPT_Blender/EXP06G_friend_account/input/input.png` |
| Prompt | `Generate a 3D model from the attached image using Blender Python.` |
| First script | `.../WinterGlobe.py` (= `model.py`) |
| Sealed raw | `.../raw_export/original.*` |
| 200 mm compare | `.../comparison/scaled.*` |
| Post-process | `04_optimization/OPT04_gptg_postprocess/EXP06G_post.*` |
| Step 6 decision | `05_evaluation/comparison/step6_final_selection.md` |

## Package contents (Step 8)

| File | Status |
| --- | --- |
| `SnowGlobe_AI_Final.blend` | Preferred shading / edit source |
| `SnowGlobe_AI_Final.obj` + `.mtl` | Course format |
| `SnowGlobe_AI_Final.glb` | Portable review |
| `textures/` | `Argyle.png`, `Candy_stripe.png`, `Carving.png`, `Holly_dots.png`, `Walnut.png` |
| `final_render.png` | EEVEE package render |
| `reimport_check.json` | Automated reimport metrics |

## Measured envelope (reimport-verified)

- **237.96 × 237.96 × 200.00 mm** (width × depth × height)  
- Width/depth vs traditional 237.04 mm: about **+0.39%**  
- Mesh objects: **69** · Triangles: **404,392** · Δ tris vs source BLEND: **0**

## Structure

Major collections after OPT04: Glass_Cover, Wood_Base, Snow_Insert, Tree_Left, Tree_Right, Bunny, Gift_Group (69 mesh objects).

## Known limitations

- Authored estimates for hidden surfaces, bows, branch tips  
- OBJ material/texture support is limited vs BLEND/GLB; prefer BLEND for glass  
- Manufacturability (wall thickness, fit) deferred to classmate C  
- `_ref_scaled_from_seal.*` are internal backups only — not the deliverable

## Alternatives not chosen

- Meshy 6 Lite v01: best free pure I2-3D baseline; weaker editability  
- Hunyuan Studio V3.6: usable interiors; weaker/incomplete glass  
