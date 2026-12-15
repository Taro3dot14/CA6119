# Step 6 · Final AI model selection

Date: 2026-12-15  
Candidates (voting set only): **Meshy 6 Lite v01**, **Hunyuan3D Studio V3.6**, **GPT + Blender EXP06G**  
Appendix (not voting): EXP06F, Hunyuan HF Shape, Hi3D preview  

Priority order (from `CA6119plan.md`): completeness/true 3D → geometric accuracy → local detail → editability → cost/time.

## Decision

**Selected final AI model: GPT + Blender EXP06G (Step 5 post-processed OPT04).**

Designated files:

| File | Path |
| --- | --- |
| BLEND | `06_final_model/SnowGlobe_AI_Final.blend` |
| OBJ | `06_final_model/SnowGlobe_AI_Final.obj` |
| Source experiment | `03_model_exploration/EXP06_GPT_Blender/EXP06G_short_prompt/` (sealed) |
| Post-process | `04_optimization/OPT04_gptg_postprocess/` |

### Mandatory labeling

This selection is **GPT + Blender Python (procedural / hybrid)**, driven by a short single-image prompt in the author's own GPT session. It is **not** a pure neural image-to-3D mesh like Meshy/Hunyuan. Runtime geometry did not re-read `input.png`; visual estimates were encoded in the submitted script.

## Comparison snapshot @ 200 mm

| | Meshy 6 Lite v01 | Hunyuan Studio V3.6 | GPT EXP06G |
| --- | ---: | ---: | ---: |
| Width × depth × height (mm) | 248.88 × 248.94 × 200 | 252.81 × 253.04 × 200 | **237.96 × 237.96 × 200** |
| Width vs traditional | +5.0% | +6.7% | **+0.39%** |
| Triangles | 380,906 | 488,080 | 404,392 |
| Mesh objects (as evaluated) | 1 (→ 4 after loose split) | 1 | **69 (grouped)** |
| Glass cover | Pass silhouette; Partial transparency | **Partial** (often open/arch shell) | **Pass** |
| True 3D interior | Pass | Pass | Pass |
| Editability after Step 5 | Partial | Poor | **Strong** |
| Export cost (chosen path) | 0 | 0 | 0 |

Full machine table: `step6_candidate_comparison.csv` · Step 4 metrics: `../metrics/step4_metrics.csv` · Checklist: `step4_qualitative_checklist.csv`.

## Judgment by priority

1. **Completeness / true 3D** — Meshy and GPT-G both clear the gate. Hunyuan interiors exist but glass completeness is weaker → Hunyuan out of final pick.
2. **Geometric accuracy** — GPT-G envelope is closest to the traditional 237.04 mm width/depth after uniform 200 mm height normalization.
3. **Local detail** — Meshy wins on baked, photo-like surface appearance; GPT-G wins on separable geometric ornaments and engraved-style lettering. For this project’s later editing / manufacturing handoff, editable geometry outweighs baked look.
4. **Editability** — Decisive: GPT-G remains multi-object; Meshy stays largely fused (only 4 loose parts).
5. **Cost / time** — All three used free paths; not decisive.

Plan rule honored: Meshy was **not** assumed inferior a priori. It remains the strongest **pure image-to-3D** free export in this study and the A-classmate baseline. It loses the final pick mainly on **editability** and **proportion error**, not because GPT was presumed better.

## Rejected / retained roles

| Model | Role after Step 6 |
| --- | --- |
| GPT EXP06G (+ OPT04) | **Final AI model** |
| Meshy 6 Lite v01 (+ OPT03) | Strong pure I2-3D baseline; Step 7 “original AI” reference |
| Hunyuan Studio V3.6 | Step 3/4 comparator; not final |
| EXP06F | Protocol appendix (long task / AppContainer) |
| Hi3D / HF Shape | Qualitative / negative controls |

## Optimization potential (brief)

| Model | Remaining upside |
| --- | --- |
| GPT-G | Bow/branch fidelity; print fit; optional Cycles beauty pack |
| Meshy | Needs non-trivial remesh/segment for true part edit; glass alpha still viewer-sensitive |
| Hunyuan | Needs better closed dome; multi-view attempt prepared but not run |

## Next

Step 7: Traditional vs Original AI (Meshy v01) vs Final Optimized AI (GPT-G OPT04).
