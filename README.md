# CA6119 — Christmas Snow Globe · AI Modeling

NTU **CA6119** (*Artificial Intelligence in Manufacturing*) · Project Assignment 2: **Product Design and Manufacturability Analysis**.

| | |
| --- | --- |
| **Object** | Dry Christmas snow-globe ornament (no liquid / seal system) |
| **Main parts** | Glass cover · wood base · snow insert · left tree · right tree · bunny · three gift boxes |
| **Deadline** | 2026-12-19 |
| **This GitHub** | https://github.com/Taro3dot14/CA6119 |
| **A’s upstream repo** | https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction |

This repository is the **AI exploration / evaluation / optimization / selection / Traditional-vs-AI** track. It builds on classmate A’s traditional Blender model and Meshy baseline; manufacturability QA is classmate C’s scope.

---

## 1. Team division

| Member | Responsibility |
| --- | --- |
| **A** | Traditional Blender CAD (nine named parts); Meshy / Tripo screening; Meshy 6 Lite free-export baseline; early material polish |
| **B (this repo)** | Extra AI platforms beyond A’s Meshy/Tripo set; unified 200 mm evaluation; optimization; **final AI model selection**; Traditional vs AI comparison; English technical report; package for C |
| **C** | Manifold / watertight / self-intersection checks; wall thickness; assembly fit; manufacturability recommendations; project summary inputs |

**Out of scope for B:** re-implementing a full engineering validation pipeline, unpaid paid AI credits, inventing metrics or renders.

---

## 2. Quick navigation

| What you need | Where |
| --- | --- |
| Experimental workspace README | [`CA6119_AI_Optimization/README.md`](CA6119_AI_Optimization/README.md) |
| Step-by-step plan (Chinese) | [`CA6119plan.md`](CA6119plan.md) |
| **Final AI package** | [`CA6119_AI_Optimization/06_final_model/`](CA6119_AI_Optimization/06_final_model/) |
| English technical report | [`CA6119_AI_Optimization/07_report/AI_Optimization_Report.en.md`](CA6119_AI_Optimization/07_report/AI_Optimization_Report.en.md) |
| Handoff checklist for C | [`CA6119_AI_Optimization/07_report/HANDOFF_classmate_C.md`](CA6119_AI_Optimization/07_report/HANDOFF_classmate_C.md) |
| Step 6 selection rationale | [`CA6119_AI_Optimization/05_evaluation/comparison/step6_final_selection.md`](CA6119_AI_Optimization/05_evaluation/comparison/step6_final_selection.md) |
| Step 7 Trad vs AI | [`CA6119_AI_Optimization/05_evaluation/comparison/step7_traditional_vs_ai.md`](CA6119_AI_Optimization/05_evaluation/comparison/step7_traditional_vs_ai.md) |
| Shared input image | [`CA6119_AI_Optimization/01_reference/images/ai/input.png`](CA6119_AI_Optimization/01_reference/images/ai/input.png) |
| Automation scripts | [`CA6119_AI_Optimization/scripts/`](CA6119_AI_Optimization/scripts/) |

---

## 3. Course requirements (mapped)

| Assignment goal | How this repo addresses it |
| --- | --- |
| Traditional CAD → OBJ | Uses A’s traditional model as reference (`01_reference/traditional_model/`) |
| AI text/image → same object | Meshy baseline + Hunyuan + GPT→Blender experiments under `03_model_exploration/` |
| Compare traditional vs AI | Step 7 tables, metrics, strip screenshots |
| Geometry quality & manufacturability ideas | Observed defects recorded; **quantitative manufacturing QA deferred to C** |
| Personal / group write-ups | English report in `07_report/`; plan and notes elsewhere |

---

## 4. Pipeline status (Steps 1–8)

All steps below are **done** as of 2026-12-15.

| Step | Name | Outcome |
| --- | --- | --- |
| 1–2 | Environment + baselines | Blender 4.5.17 LTS CLI verified; traditional + Meshy 6 Lite staged |
| 3 | AI tool exploration | Hunyuan Studio V3.6; GPT+Blender EXP06D–G (G = friend short-prompt primary) |
| 4 | Unified evaluation | All candidates normalized to **200 mm height**; CSV/JSON + screenshots |
| 5 | Optimization | OPT01–04; **OPT04** = GPT-G collections / glass / orientation polish |
| 6 | Final selection | **GPT-G + OPT04** chosen among Meshy / Hunyuan / GPT-G |
| 7 | Traditional vs AI | Traditional · Meshy (Original AI) · Final GPT-G compared |
| 8 | Delivery package | OBJ/MTL/BLEND/GLB + textures + report + C handoff |

---

## 5. Constraints used throughout

1. **Same input image** for fair visual comparison (`input.png`).
2. **Free export paths only** — no unpaid paid credits.
3. **Do not fabricate** metrics, screenshots, or selection stories.
4. GPT + Blender results are always labeled **procedural / hybrid**, not pure neural image-to-3D.
5. Course geometry format is **OBJ**; BLEND/GLB kept because OBJ cannot express modern glass/PBR well.
6. Do not overwrite A’s upstream clone or root ZIP originals casually.

---

## 6. Tools and experiments (Step 3)

### 6.1 Voting set (used for final pick)

| Candidate | Type | Free path | Role after Step 6 |
| --- | --- | --- | --- |
| **Meshy 6 Lite v01** (A) | Pure image-to-3D | Yes | Strong pure I2-3D baseline; Step 7 “Original AI” |
| **Hunyuan3D Studio V3.6** | Pure image-to-3D | Yes | Comparator; not selected (glass weaker) |
| **GPT + Blender EXP06G** | Short prompt + PNG → Python script → local Blender | Local Blender | **Final AI model** (+ OPT04) |

### 6.2 Appendix / qualitative only

| Experiment | Note |
| --- | --- |
| GPT EXP06F | Longer task + AppContainer isolation protocol; method appendix, not voting |
| GPT EXP06D / E | Earlier image-only / blind protocol trials |
| Hi3D / HF Shape | Previews / negative controls |

### 6.3 EXP06G protocol (why it is hybrid)

- Friend account received a **short English prompt** + the shared `input.png`.
- Returned a Blender Python script (`WinterGlobe.py` → stored as `model.py`).
- Geometry is **authored in the script**; runtime build does **not** re-read the PNG.
- Sealed run: [`CA6119_AI_Optimization/03_model_exploration/EXP06_GPT_Blender/EXP06G_friend_account/`](CA6119_AI_Optimization/03_model_exploration/EXP06_GPT_Blender/EXP06G_friend_account/)

---

## 7. Evaluation method (Step 4)

- Normalize every candidate so **height = 200 mm**, then compare width/depth to traditional **237.04 × 237.04 × 200 mm**.
- Record mesh object count, triangles, qualitative checklist (glass, interior true-3D, detail, editability).
- Prefer evidence files over narrative:

| Artifact | Path |
| --- | --- |
| Metrics CSV/JSON | `CA6119_AI_Optimization/05_evaluation/metrics/step4_metrics.*` |
| Qualitative checklist | `CA6119_AI_Optimization/05_evaluation/comparison/step4_qualitative_checklist.csv` |
| Orthographic / strip shots | `CA6119_AI_Optimization/05_evaluation/screenshots/step4/` |

### Voting-set snapshot @ 200 mm height

| Candidate | W × D × H (mm) | Width vs traditional | Triangles | Mesh objects | Glass (summary) |
| --- | ---: | ---: | ---: | ---: | --- |
| Meshy 6 Lite v01 | 248.88 × 248.94 × 200 | +5.0% | 380,906 | 1 (→ ~4 after loose split) | Silhouette OK; transparency Partial |
| Hunyuan Studio V3.6 | 252.81 × 253.04 × 200 | +6.7% | 488,080 | 1 | Often incomplete / open shell |
| GPT EXP06G | **237.96 × 237.96 × 200** | **+0.39%** | 404,392 | **69** | Pass (scripted dome) |

---

## 8. Optimization (Step 5)

| ID | Target | What was tried | Result |
| --- | --- | --- | --- |
| OPT01–02 | Meshy / Hunyuan | Multi-view prep / light cleanup | Limited upside for final pick |
| OPT03 | Meshy | Separate by loose parts | ~4 parts; still not CAD-editable |
| **OPT04** | GPT-G | Collections, glass tune, orientation | **Adopted for Final** |

Notes and before/after: [`CA6119_AI_Optimization/04_optimization/`](CA6119_AI_Optimization/04_optimization/)

---

## 9. Final selection rationale (Step 6)

**Selected:** GPT + Blender **EXP06G** after **OPT04**.

Priority order (from plan; not a blind weighted score):

1. Completeness / true 3D structure  
2. Geometric accuracy / overall look  
3. Local detail  
4. **Editability** / post-process difficulty  
5. Time / cost  

**How the three compared under that order**

1. **Completeness** — Meshy and GPT-G clear the gate; Hunyuan interiors exist but glass completeness is weaker → out of final pick.  
2. **Accuracy** — GPT-G envelope closest to traditional (+0.39% width/depth).  
3. **Detail** — Meshy stronger on baked photo-like surfaces; GPT-G stronger on separable ornaments / engraved-style features. For later edit / manufacturing handoff, editable geometry outweighed baked look.  
4. **Editability** — Decisive: GPT-G stays multi-object; Meshy remains largely fused.  
5. **Cost** — All three free; not decisive.

**Important:** Meshy was **not** assumed inferior a priori. It remains the best **pure image-to-3D** free export in this study. It lost the final pick mainly on **editability** and **proportion error**.

Full write-up: [`step6_final_selection.md`](CA6119_AI_Optimization/05_evaluation/comparison/step6_final_selection.md)

---

## 10. Traditional vs AI (Step 7)

Compared versions required by the plan:

| Version | Definition used here |
| --- | --- |
| Traditional Blender | A’s nine-part CAD OBJ |
| Original AI | **Meshy 6 Lite v01** |
| Final Optimized AI | **GPT-G + OPT04** |

| | Traditional | Original AI (Meshy) | Final AI (GPT-G) |
| --- | ---: | ---: | ---: |
| W × D × H (mm) | 237.04 × 237.04 × 200 | 248.88 × 248.94 × 200 | 237.96 × 237.96 × 200 |
| Width vs traditional | — | +5.0% | +0.39% |
| Triangles | 3,811,340 | 380,906 | 404,392 |
| Mesh objects | 9 named | 1 fused | 69 grouped |

**Takeaways**

1. Traditional remains best for absolute CAD control and manufacturing-oriented part intent.  
2. Meshy is the strongest free pure I2-3D draft (speed + silhouette/interior), but fused and ~5% wide.  
3. Final GPT-G wins the AI deliverable on editability and envelope accuracy, with mandatory hybrid labeling.  
4. Do **not** equate AI generate seconds with full traditional modeling hours.

Evidence: [`step7_traditional_vs_ai.md`](CA6119_AI_Optimization/05_evaluation/comparison/step7_traditional_vs_ai.md) · screenshots under `05_evaluation/screenshots/step7/`.

---

## 11. Final deliverable package (Step 8)

Location: [`CA6119_AI_Optimization/06_final_model/`](CA6119_AI_Optimization/06_final_model/)

```text
06_final_model/
├── SnowGlobe_AI_Final.obj      # course submission format
├── SnowGlobe_AI_Final.mtl      # map_Kd → textures/
├── SnowGlobe_AI_Final.blend    # preferred for glass / materials
├── SnowGlobe_AI_Final.glb      # portable shaded review
├── textures/                   # Argyle, Candy_stripe, Carving, Holly_dots, Walnut
├── final_render.png
├── reimport_check.json         # automated reimport metrics
└── model_information.md        # provenance + known limits
```

### Reimport verification (OBJ)

| Metric | Value |
| --- | --- |
| Size | **237.96 × 237.96 × 200.00 mm** |
| Triangles | **404,392** (Δ vs source BLEND = 0) |
| Mesh objects | **69** |

### Known limits for reviewers / C

- Hidden surfaces, bows, branch tips are **authored estimates**, not scanned.  
- OBJ glass/PBR is incomplete vs BLEND — prefer BLEND/GLB for transparency.  
- Wall thickness / assembly fit **not** thickness-checked here → see C handoff.  
- `_ref_scaled_from_seal.*` in the same folder are internal backups only.

---

## 12. Repository layout

```text
CA6119/
├── README.md                                 # this file
├── CA6119plan.md                             # full execution plan (Chinese)
├── .gitignore / .gitattributes               # large ZIPs ignored; LFS where used
├── CA6119_AI_Optimization/                   # ★ main workspace
│   ├── 01_reference/                         # traditional OBJ, reports, shared input.png
│   ├── 02_baseline/                          # Meshy 6 Lite v01 package
│   ├── 03_model_exploration/                 # Hunyuan, GPT Blender D–G, Hi3D, Seed3D notes
│   ├── 04_optimization/                      # OPT01–04 + notes
│   ├── 05_evaluation/                        # metrics, screenshots, Step 4/6/7 docs
│   ├── 06_final_model/                       # selected AI deliverables
│   ├── 07_report/                            # English report + HANDOFF_classmate_C.md
│   ├── scripts/                              # step4_unified_eval … step8_package_final
│   └── README.md                             # environment + progress table
├── 3d-modeling-and-ai-reconstruction-main/   # local reference clone of A’s repo
├── SnowGlobe_OBJ_v1.1.1.zip                  # local archive (often gitignored)
└── SnowGlobe_AI_v0.1.0.zip                   # local archive (often gitignored)
```

---

## 13. Blender, units, and how to open

| Item | Detail |
| --- | --- |
| Blender | **4.5.17 LTS** (scripts assume CLI; path on author machine: `D:\software\blender.exe`) |
| Traditional OBJ | Coordinates in **millimeters** → in a Metric scene (unit scale 1), import scale **0.001** |
| AI / Final OBJ | Exported in Blender’s **meter** path → import scale **1** |
| Axes | Forward = `-Z`, Up = `Y` |
| Example CLI | `& "D:\software\blender.exe" -b -P .\CA6119_AI_Optimization\scripts\step8_package_final.py` |

Python stack used for tooling (author machine, 2026-12-14): Python 3.13, numpy, Pillow, OpenCV, trimesh, pandas — see [`CA6119_AI_Optimization/README.md`](CA6119_AI_Optimization/README.md).

---

## 14. What classmate C should open first

1. [`07_report/HANDOFF_classmate_C.md`](CA6119_AI_Optimization/07_report/HANDOFF_classmate_C.md) — units, defects, checklist  
2. `06_final_model/SnowGlobe_AI_Final.blend` (or OBJ)  
3. Traditional reference: `01_reference/traditional_model/SnowGlobe_Complete.obj`  
4. Optional Meshy baseline: `02_baseline/Meshy_6_Lite/SnowGlobe_AI_v0.1.0/`

---

## 15. Status summary

| Area | Status |
| --- | --- |
| AI exploration & selection | Complete |
| Final model package | Complete (reimport-checked) |
| English report | Complete |
| C engineering validation | **Pending classmate C** |
| Group demo video / personal essays | Outside this repo’s Step 1–8 automation |

Questions about procedure or file locations: start from [`CA6119plan.md`](CA6119plan.md) and [`CA6119_AI_Optimization/README.md`](CA6119_AI_Optimization/README.md).
