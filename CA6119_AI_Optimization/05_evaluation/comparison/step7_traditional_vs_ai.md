# Step 7 · Traditional vs AI modeling comparison

Date: 2026-12-15  

Compared versions (as required by plan):

| Version | Definition used here |
| --- | --- |
| Traditional Blender Model | A’s nine-part CAD OBJ |
| Original AI Model | **Meshy 6 Lite v01** (A’s selected free image-to-3D baseline) |
| Final Optimized AI Model | **GPT + Blender EXP06G** after Step 5 OPT04 (Step 6 selection) |

Evidence: `screenshots/step7/`, `metrics/step7_metrics.csv`, Step 4/5/6 notes.  
Manufacturability: deferred to classmate C (not scored here).

## Quantitative snapshot @ 200 mm height

| | Traditional | Original AI (Meshy) | Final AI (GPT-G) |
| --- | ---: | ---: | ---: |
| W × D × H (mm) | 237.04 × 237.04 × 200 | 248.88 × 248.94 × 200 | 237.96 × 237.96 × 200 |
| Width vs traditional | — | **+5.0%** | **+0.39%** |
| Triangles | 3,811,340 | 380,906 | 404,392 |
| Mesh objects | 9 named parts | 1 fused (4 after loose split) | 69 (grouped) |

Strip views: `screenshots/step7/compare_strip_front.png`, `compare_strip_oblique.png`.

## Dimension-by-dimension comparison

| Dimension | Traditional | Original AI (Meshy) | Final AI (GPT-G) | Evidence-based note |
| --- | --- | --- | --- | --- |
| Modeling Workflow | Manual Blender CAD: parts, seats, engraving | Single-image → Meshy Lite → light material/scale polish | Short prompt + PNG → GPT script → Blender exec → OPT04 group/polish | Final is **procedural/hybrid**, not pure I2-3D |
| Modeling Efficiency | Long full CAD effort (A’s report; not re-timed here) | Fast generation + free export; human polish | Authoring chat + ~2 s local build; post group ~minutes | Do **not** equate Meshy/G seconds to full traditional hours |
| Ease of Use | Needs Blender skill | Web UI; easy first mesh | Needs GPT account + Blender run of script | Meshy easiest “click generate”; G needs script execution |
| Geometric Accuracy | Reference envelope | +5% W/D at 200 mm H | **+0.39% W/D** | Step7 metrics |
| Visual Fidelity | Designed look; controlled materials | Strong photo-like bake from `input.png` | Stylized match; authored materials | Meshy closer to photo texture; G closer to editable toy CAD |
| Structural Completeness | Full 9-part intent | Cover/base/interior volumes present | Cover/base/interior present & separable | Both AI clear gate; Hunyuan excluded earlier for glass |
| Editability | Native 9 objects | Poor (fused) | **Strong** multi-object | Decisive for selecting G in Step 6 |
| Controllability | Full parametric/CAD control | Limited (regen or sculpt fused mesh) | High via script parameters / object groups | Traditional still highest absolute control |
| Reproducibility | Deterministic with file | Seed/platform drift; v01 is post-processed | Script + input hash + seal; GPT text may vary if re-asked | G run sealed; fresh GPT reply may differ |
| Cost | Software time (human) | Free Lite export path | Local Blender free; GPT account usage unmetered | No paid upgrades in this study |
| Post-processing Effort | Assembly-ready by design | Glass/alpha + hard segmentation | Light: collections + glass tune | Meshy needs more repair for edit use |
| Manufacturability | Designed interfaces (A) | Wall/fit **Unknown here** | Wall/fit **Unknown here** | **Classmate C** |

## Time accounting (separated; not summed naively)

| Stage | Traditional | Meshy original AI | Final GPT-G |
| --- | --- | --- | --- |
| Input preparation | Reference design / modeling brief | Retouch → `input.png` (A) | Same shared `input.png` |
| AI / authoring generation | N/A (manual CAD) | Meshy generate (A; not re-timed) | Friend GPT first script (unmetered) |
| Human operation | Full modeling session | Upload, review, pick Lite | Dispatch prompt; receive `.py` |
| Post-processing | Materials/assembly in CAD | Material/glass/scale → v01 | OPT04 grouping + glass tune |
| Export | OBJ package | OBJ/GLB package | BLEND + OBJ |
| Local Blender replay (this repo) | Import | Import | `generate.py` ~2.0 s build |

Rule applied: **AI generate seconds ≠ traditional total modeling time.**

## Main conclusions

1. **Traditional** remains the gold standard for controllability, named manufacturing-oriented parts, and intended interfaces.  
2. **Meshy** is the best **pure image-to-3D** free result in this project: fast, complete silhouette/interior volumes, but fused and ~5% wide.  
3. **Final GPT-G** is the selected AI deliverable because it keeps completeness, improves envelope accuracy, and stays editable—at the cost of being a **GPT+Blender procedural** pathway, not Meshy-class neural reconstruction.  
4. For the course narrative: AI helps exploration and draft geometry; traditional (or editable procedural like G) still carries manufacturing-oriented structure.

## Outputs

| Path | Content |
| --- | --- |
| `comparison/Step7_Trad_vs_AI.blend` | Side-by-side scene |
| `screenshots/step7/` | Per-model + strip renders |
| `metrics/step7_metrics.csv` | Size / mesh stats |
| This file | Qualitative + quantitative comparison |
