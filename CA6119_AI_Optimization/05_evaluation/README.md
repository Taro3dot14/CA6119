# Step 4 evaluation package

Unified assessment for the three primary AI candidates plus reference / appendix cases.

## Primary comparison set

1. **Meshy 6 Lite v01** — A’s baseline  
2. **Hunyuan3D Studio V3.6** — Step 3 export  
3. **GPT + Blender EXP06G** — friend-account short-prompt primary GPT control  

**Appendix:** EXP06F (long task + AppContainer isolation), Hunyuan HF Gen Shape, Hi3D previews.  
Traditional Blender model is the geometric reference.

## Outputs

| Path | Content |
| --- | --- |
| `comparison/Step4_Unified_Compare.blend` | Models at 200 mm height, slotted side-by-side |
| `screenshots/step4/<model>/` | front, oblique, back, right, top, solid (+ interior when glass can be hidden) |
| `screenshots/step4/compare_strip_*.png` | Traditional + Meshy + Hunyuan Studio + **EXP06G** |
| `metrics/step4_metrics.csv` | Size vs traditional, mesh counts (G primary; F labeled appendix) |
| `metrics/step4_metrics.json` | Full machine-readable dump |
| `comparison/step4_qualitative_checklist.csv` | Pass / Partial / Fail / Unknown matrix |
| `comparison/step4_qualitative_notes.md` | Evidence and gate check |
| `comparison/hi3d_qualitative_appendix.md` | Preview-only Hi3D note |

## Reproduce

```powershell
& "D:\software\blender.exe" --background --factory-startup --python-exit-code 1 -P "D:\CA6119\CA6119_AI_Optimization\scripts\step4_unified_eval.py"
```

Normalization: uniform scale to **200 mm** height; bottoms at Z = 0; no per-axis stretch. Renderer for this batch: EEVEE Next, 1024² (strip 2048×768).

## Headline metrics @ 200 mm

| Model | Role | W×D×H (mm) | Width vs trad | Triangles | Mesh objects |
| --- | --- | --- | ---: | ---: | ---: |
| Traditional | Reference | 237.04 × 237.04 × 200 | ~0% | 3,811,340 | 9 |
| Meshy 6 Lite v01 | Primary | 248.88 × 248.94 × 200 | +5.0% | 380,906 | 1 |
| Hunyuan Studio V3.6 | Primary | 252.81 × 253.04 × 200 | +6.7% | 488,080 | 1 |
| GPT EXP06G | **Primary GPT** | 237.96 × 237.96 × 200 | +0.4% | 404,392 | 69 |
| GPT EXP06F | Protocol appendix | 241.34 × 241.34 × 200 | +1.8% | 1,516,508 | 428 |
| Hunyuan HF Shape | Appendix | 243.66 × 243.42 × 200 | +2.8% | 553,052 | 1 |

Triangle count is descriptive only. Editable object counts for GPT runs count Blender meshes, not manufacturing BOM lines.
