# AI Optimization Report — Christmas Snow Globe

**Course:** NTU CA6119 · Project Assignment 2  
**Author role:** AI exploration, unified evaluation, optimization, selection, Traditional vs AI comparison  
**Object:** Dry Christmas snow-globe ornament (nine main components)  
**Date:** 2026-12-15  
**Working folder:** `CA6119_AI_Optimization/`

This report summarizes **executed experiments only**. Metrics and screenshots are linked to files under `05_evaluation/` and `06_final_model/`. Manufacturability (wall thickness, fit, print readiness) is deferred to classmate C.

---

## 1. Scope and constraints

- Shared visual input: `01_reference/images/ai/input.png` (same image used across Meshy / Hunyuan / GPT trials).
- No unpaid paid credits; free export paths only.
- GPT + Blender results are labeled **procedural / hybrid**, not pure neural image-to-3D.
- Course submission geometry format: **OBJ** (+ MTL). **BLEND** and **GLB** retained for shading and review.

Primary comparison set (plan): **Meshy 6 Lite v01**, **Hunyuan3D Studio V3.6**, **GPT + Blender EXP06G**.  
Appendix: EXP06F (long-task AppContainer), Hi3D / HF Shape (qualitative).

---

## 2. Pipeline overview

| Step | Outcome |
| --- | --- |
| 1–2 | Local environment; traditional + Meshy baselines staged under `01_reference/`, `02_baseline/` |
| 3 | Additional tools: Hunyuan Studio V3.6; GPT Blender D/E/F/G (G = own short prompt) |
| 4 | Unified 200 mm eval → `05_evaluation/metrics/step4_*.csv` |
| 5 | OPT01–04; GPT-G post-process as OPT04 |
| 6 | Final pick: **GPT-G + OPT04** |
| 7 | Traditional vs Meshy vs Final → `05_evaluation/comparison/step7_traditional_vs_ai.md` |
| 8 | Packaged `06_final_model/SnowGlobe_AI_Final.*` + this report |

---

## 3. Tools explored (Step 3)

| Experiment | Type | Free export used | Role |
| --- | --- | --- | --- |
| Meshy 6 Lite v01 (A) | Pure image-to-3D | Yes | Baseline / “Original AI” in Step 7 |
| Hunyuan Studio V3.6 | Pure image-to-3D | Yes | Voting comparator |
| GPT + Blender EXP06G | Short prompt → Python → Blender | Local Blender | **Final AI model** |
| GPT EXP06F | Long task / AppContainer | Local | Protocol appendix |
| Hi3D / HF Shape | Previews | Limited | Negative / qualitative controls |

**EXP06G protocol (summary):** author used a short English prompt plus `input.png` in their own GPT session; returned `WinterGlobe.py` (stored as `model.py`). Geometry is authored in script; runtime build does not re-read the PNG. Sealed raw + 200 mm scaled assets live under `03_model_exploration/EXP06_GPT_Blender/EXP06G_short_prompt/`.

---

## 4. Unified evaluation (Step 4)

All candidates normalized to **200 mm height** for envelope comparison against traditional **237.04 × 237.04 × 200 mm**.

Evidence: `05_evaluation/metrics/step4_metrics.csv`, qualitative checklist, orthographic screenshots.

Headline (voting set):

| Candidate | Size @ 200 mm H (mm) | Width vs trad. | Notes |
| --- | ---: | ---: | --- |
| Meshy 6 Lite v01 | 248.88 × 248.94 × 200 | +5.0% | Complete volumes; fused mesh |
| Hunyuan Studio V3.6 | 252.81 × 253.04 × 200 | +6.7% | Interiors OK; glass often incomplete |
| GPT EXP06G | **237.96 × 237.96 × 200** | **+0.39%** | 69 objects; separable parts |

---

## 5. Optimization (Step 5)

| ID | Target | Action | Result |
| --- | --- | --- | --- |
| OPT01–02 | Meshy / Hunyuan | Explore multi-view / light cleanup | Limited; Hunyuan multi-view prepared, not required for final |
| OPT03 | Meshy | Loose-part split attempt | ~4 parts; still not CAD-editable |
| OPT04 | GPT-G | Collections, glass tune, orientation | Selected post-process for Final |

Scripts: `scripts/step5_*.py`; notes: `04_optimization/`.

---

## 6. Final selection (Step 6)

**Selected:** GPT + Blender **EXP06G** after **OPT04** → `06_final_model/SnowGlobe_AI_Final.*`

Priority order used: completeness → geometric accuracy → local detail → editability → cost/time.

- Completeness: Meshy and GPT-G both pass; Hunyuan glass weaker → out of final pick.
- Accuracy: GPT-G closest envelope (+0.39% width/depth).
- Detail: Meshy stronger baked look; GPT-G stronger separable ornaments.
- Editability: **decisive** — GPT-G multi-object vs Meshy fused.
- Cost: all free paths; not decisive.

Meshy remains the best **pure I2-3D** free export in this study and the Step 7 “Original AI” reference. It was **not** discarded a priori.

Full rationale: `05_evaluation/comparison/step6_final_selection.md`.

---

## 7. Traditional vs AI (Step 7)

| | Traditional | Original AI (Meshy) | Final AI (GPT-G) |
| --- | ---: | ---: | ---: |
| W×D×H (mm) | 237.04 × 237.04 × 200 | 248.88 × 248.94 × 200 | 237.96 × 237.96 × 200 |
| Triangles | 3,811,340 | 380,906 | 404,392 |
| Mesh objects | 9 | 1 (4 after loose split) | 69 |

Conclusions (evidence-backed):

1. Traditional remains best for absolute CAD control and manufacturing-oriented part intent.
2. Meshy is the strongest free pure image-to-3D draft (speed + silhouette/interior), but fused and ~5% wide.
3. Final GPT-G wins the AI deliverable on **editability** and **envelope accuracy**, with mandatory hybrid labeling.
4. Do not compare AI generate seconds to full traditional modeling hours.

Detail: `05_evaluation/comparison/step7_traditional_vs_ai.md` · strips: `05_evaluation/screenshots/step7/`.

---

## 8. Final package (Step 8)

| File | Role |
| --- | --- |
| `SnowGlobe_AI_Final.obj` + `.mtl` | Course format; reimport **237.96 × 237.96 × 200 mm**, **404,392** tris, **69** meshes |
| `SnowGlobe_AI_Final.blend` | Preferred for glass / materials |
| `SnowGlobe_AI_Final.glb` | Portable shaded review |
| `textures/` | Exported maps used by MTL (`Argyle`, `Candy_stripe`, `Carving`, `Holly_dots`, `Walnut`) |
| `final_render.png` | EEVEE package render |
| `reimport_check.json` | Automated reimport metrics |
| `model_information.md` | Provenance + limits |

**Known OBJ limits:** Wavefront materials cannot fully express Blender glass/PBR. Prefer BLEND/GLB for transparency review. Some procedural maps were packed images; relative `textures/` paths are set in the MTL.

---

## 9. Handoff to classmate C

See `07_report/HANDOFF_classmate_C.md` for units, known defects, and files to validate.

---

## 10. Index of key artifacts

| Artifact | Path |
| --- | --- |
| Plan | `CA6119plan.md` (repo root) |
| Step 4 metrics | `05_evaluation/metrics/` |
| Step 5 notes | `04_optimization/` |
| Step 6 decision | `05_evaluation/comparison/step6_final_selection.md` |
| Step 7 comparison | `05_evaluation/comparison/step7_traditional_vs_ai.md` |
| Final model | `06_final_model/` |
| Automation | `scripts/step4_*.py` … `step8_*.py` |
| EXP06G sealed run | `03_model_exploration/EXP06_GPT_Blender/EXP06G_short_prompt/` |
