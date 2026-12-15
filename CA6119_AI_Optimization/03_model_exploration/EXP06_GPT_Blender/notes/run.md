# EXP06 · GPT and Blender Python

## EXP06E · Independent single-image trial · 15 December 2026

[Blind protocol and findings](../EXP06E_blind/notes/run.md) · [Sealed original](../EXP06E_blind/raw_export/original.blend) · [Studio scene](../EXP06E_blind/comparison/studio.blend) · [Render](../EXP06E_blind/screenshots/preview.png)

A fresh GPT author received only the common PNG as product evidence. The first script executed unchanged. Uniform height normalization after sealing gave a width and depth of approximately 238.72 mm. The report documents the shared-host limitation. The [earlier single-image study](../EXP06D_image_only/notes/run.md) involved prior exposure to the reference.

## EXP06C · GPT-6.3 Astra · 14 December 2026

[Editable scene](../raw_export/EXP06C_GPT63/EXP06C_GPT63.blend) · [OBJ](../raw_export/EXP06C_GPT63/EXP06C_GPT63.obj) · [MTL](../raw_export/EXP06C_GPT63/EXP06C_GPT63.mtl) · [Render gallery](../screenshots/EXP06C_GPT63/) · [Measurements](EXP06C_GPT63/metrics.json)

![Assembled snow globe](../screenshots/EXP06C_GPT63/hero.png)

### Inputs and interpretation

GPT-6.3 Astra used the shared [front image](../input/input.png) as a visual reference to write a [Blender Python generator](../scripts/build_exp06_gpt63.py). The [traditional report](../../../01_reference/reports/Traditional_Modeling_Report.en.md) supplied the envelope, rim, seat dimensions and decoration targets. The script constructs all geometry locally. It reads the image bytes for provenance only. No source mesh was imported into the build.

Classify this as **Hybrid Modeling**. The dimensions were supplied to the generator. Agreement with the reference envelope demonstrates parameter control and gives no independent estimate of single-image reconstruction accuracy. Rear geometry, locating pins, ornament arrangement and decoration profiles are design choices.

### Measured output

| Measurement | BLEND | Reimported OBJ |
| --- | ---: | ---: |
| Assembly W × D × H (mm) | 237.04 × 237.04 × 200.00 | 237.04 × 237.04 × 200.00 |
| Cover W × D × H (mm) | 212.39 × 212.39 × 170.54 | 212.39 × 212.39 × 170.54 |
| Inner rim diameter (mm) | 198.280 | 198.279 |
| Radial rim thickness (mm) | 2.130 | 2.131 |
| Product meshes | 9 | 9 |
| Vertices | 160,071 | 160,071 |
| Faces | 165,746 | 165,746 |
| Triangles | 319,098 | 319,098 |

The clean-scene import preserved each object's name, material list and triangle count. Per-axis bounds differ by less than 0.001 mm. The rim measurement samples the bottom ring only. The shell profile uses a nominal 2.13 mm offset.

The [cover-off view](../screenshots/EXP06C_GPT63/interior.png) shows two tiered trees, a bunny and three gifts on the snow. The [detail view](../screenshots/EXP06C_GPT63/detail.png) shows open bow loops, a scarf, hat, beads and curved garlands. The base has a cut inscription and a continuous annular seat. Six circular recesses correspond to the ornament pins. Each major component moves independently. Smaller features within a component can overlap or form separate shells.

The inscription has a different typeface and cut profile from the reference V-groove. The left tree is 78.28 mm wide versus 82.27 mm in the report. The three snowballs belong to the snow mesh, increasing its measured height to 38.75 mm. The model has yet to undergo engineering checks for intersections, fit, strength or printability.

### Reproduction

From the EXP06_GPT_Blender directory, use Blender 4.5.17 LTS with its bundled Python and NumPy. The script loads Windows Segoe Script Bold from C:/Windows/Fonts/segoescb.ttf during generation. The saved scene contains the lettering as geometry.

```powershell
& "D:\software\blender.exe" -b --factory-startup --python-exit-code 1 -P .\scripts\build_exp06_gpt63.py
```

The command rebuilds the EXP06C outputs in place. Seed 6119 controls bead placement and Cycles sampling. The [settings](EXP06C_GPT63/settings.json) include the image and script hashes. The [parameter screenshot](../screenshots/EXP06C_GPT63/settings.png) captures this run's JSON. Tree rows give X, Y, scale and bead count. Gift rows give X, Y, box side in mm and rotation in degrees.

| Timed operation | Seconds |
| --- | ---: |
| Blender material and geometry construction | 9.176 |
| OBJ/MTL export and compressed BLEND save | 0.066 |
| Eight Cycles views at 1280 × 1280, 40 samples, RTX 5060 Laptop GPU | 36.714 |

Times cover the successful local run. Script authoring, iterations, human effort, application startup and validation were outside these timers. Local generation and export incurred zero additional platform charges. Account usage and electricity were unmetered.

Open the BLEND and render with F12 for the procedural walnut grain, gift patterns and angle-dependent glass reflections. Solid view uses a wire cover for editing. Keep OBJ and MTL together. Use metres, scale 1, forward −Z and up Y. The MTL stores basic colours and 0.12 glass opacity. Display transparency varies by viewer.

## Earlier local runs

| ID | Output | Observed result |
| --- | --- | --- |
| EXP06 | [Shell and pedestal](metrics_parametric.json) | 14,716 triangles, 237.04 × 237.04 × 203.52 mm. Two objects for possible interior assembly. |
| EXP06B | [Earlier full build](metrics_complete.json) | 102,510 triangles, 237.04 × 237.04 × 175.31 mm. The saved cover measured about 0.17 mm tall. The script converted the target height to metres while dividing by a height already expressed in mm. |

EXP06B identifies the existing complete build retrospectively. Its authoring model and runtime were unrecorded. EXP06C constructs both cover surfaces in mm and converts the assembled geometry to metres once. The earlier scripts write their own run.md when executed, so use the EXP06C command above for this experiment.
