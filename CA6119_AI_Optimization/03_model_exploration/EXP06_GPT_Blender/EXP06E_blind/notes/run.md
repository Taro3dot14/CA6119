# EXP06E · Single-image trial with a blinded model author

15 December 2026 · GPT-6.3 Astra · Blender 4.5.17 LTS

[Input photograph/render](../input/input.png) · [First submission](../model.py) · [Sealed scene](../raw_export/original.blend) · [Raw OBJ](../raw_export/original.obj) · [200 mm studio scene](../comparison/studio.blend) · [200 mm OBJ](../comparison/scaled.obj)

![First submission under studio lighting](../screenshots/preview.png)

## Scope of blinding

The evaluator had seen the project. A separate GPT author started with no inherited conversation (fork_turns = none). Its only product evidence was the unmodified shared PNG in a neutral directory. The generic task specified the modeling environment, approximate arbitrary scene scale, axes and output format. The message contained no product name, list of components, physical dimensions, reference meshes, earlier runs or model-specific hints. The author reported seeing only the supplied image and making no other file or network accesses. The author had no rendered preview or feedback. Its first submitted script executed successfully without edits.

The author and evaluator shared a host with filesystem permissions. The restriction on author access was instruction-based. The [dispatch](../protocol/dispatch.txt) and [author statement](../protocol/author_statement.txt) document this boundary. There was no independent operating-system trace of the author. The [trial design](../protocol/design.md) and [task](../protocol/task.txt) were written before dispatch.

The evaluator copied the submitted script byte-for-byte to a second neutral directory containing the runner and the PNG. Blender started with factory settings and an empty scene. During execution the runner restricted Python-level file access to the image and Blender runtime. The 112 captured Python file and directory events were all inside the Blender installation. Blender's native image loader is outside that hook. The submitted source calls it with INPUT_PNG, the sole linked file image. Python auditing cannot establish the absence of every native or author-side read. The [seal](../raw_export/seal.json) contains the paths, hashes and timestamps. All sealed hashes matched before evaluation.

## What the image contributed

The author estimated proportions, the viewing angle and landmark positions from the front image. It made scene-specific choices for contours, colors and depths, and traced the inscription from a local luminance mask in the PNG to displace the wood surface. The script includes these visual estimates directly. Running it on a different photo would require new modeling decisions.

The [oblique view](../screenshots/oblique.png) and [interior clay view](../screenshots/interior_solid.png) show modeled branches, stars, spiral wires, ears, scarf, bows and lettering. The [back](../screenshots/back.png) and [top](../screenshots/top.png) document inferred geometry. The assumed glass profile, inner wall, concealed faces and placement along the viewing direction remain unverified. The green parcel has a denser dot pattern than the input, the script lettering has uneven strokes, and parts of the garlands stand away from the foliage. The original export retains these features.

The BLEND contains 232 mesh objects in nine collections. The pedestal, snow bed and dome each have one mesh. The rabbit uses 17, each tree 91 and each gift 10. A collection can include touching, overlapping or disconnected components. Physical fit and printability were outside this run.

## Measurements after sealing

| Measure | Result |
| --- | ---: |
| Original dimensions, arbitrary units | 1.001779 × 1.001782 × 0.839285 |
| Uniform factor to metres | 0.2382981214 |
| Scaled dimensions, mm | 238.7220 × 238.7229 × 200.0000 |
| Signed width deviation vs 237.04 mm | +0.7096% |
| Signed depth deviation vs 237.04 mm | +0.7099% |
| Vertices / polygon faces / triangles | 638,360 / 627,596 / 1,275,800 |

The comparison copy was centered, grounded and scaled by a single factor. Every evaluated object retained its triangle count and transformed bounds. Both OBJ reimports retained 232 objects and 1,275,800 triangles. The maximum change in overall bounds after the scaled OBJ round trip was below 0.0005 mm. [Full measurements](metrics.json)

The 200 mm height was imposed after generation. Width and depth reflect the assumed circular pedestal, so their deviations are correlated. The result describes envelope proportions for one subject. It gives no independent evidence of absolute scale or hidden dimensions. The MTL carries basic colors and glass opacity. Use BLEND for procedural materials and object collections.

## Timing and cost

| Interval | Measured time |
| --- | ---: |
| Independent author dispatch to submitted file, approximate | 297–315 s |
| Blender execution, including mesh generation | 2.814 s |
| Original OBJ, MTL and BLEND export | 0.1479 s |
| Nine studio views | 34.074 s |

The authoring interval is bounded by local timestamps before and after dispatch and the neutral script's write time. The execution timer excludes startup, authoring, export, measurement and rendering. Human effort and account usage were unmetered. The local run incurred no additional generation or export purchase. This single trial cannot establish comparative speed or repeatability across platforms.

[Settings](settings.json) · [Settings screenshot](../screenshots/settings.png) · [View parameters](renders.json)

## Replay

To replay the submitted script, copy model.py, generate.py, evaluate.py, render.py and input/input.png to a new directory with empty raw_export, comparison, notes and screenshots folders. From that directory run the following commands in PowerShell. The original generator requires the registered image hash and refuses to overwrite an existing raw export.

```powershell
& 'D:/software/blender.exe' -b --factory-startup --disable-autoexec --python-exit-code 1 -P ./generate.py
& 'D:/software/blender.exe' -b --factory-startup --disable-autoexec --python-exit-code 1 -P ./evaluate.py
& 'D:/software/blender.exe' -b --factory-startup --disable-autoexec --python-exit-code 1 -P ./render.py -- 'Clear dome  |  double wall'
```

The named dome is hidden for the two interior renders. The studio copy opens with the dome displayed as wire in Solid mode. F12 renders the complete covered model. For OBJ import keep its MTL beside it and use forward −Z, up Y, scale 1. The comparison OBJ is in metres. Hashes identify the archived files. Replaying the script reproduces the construction process, while a fresh GPT submission may differ.
