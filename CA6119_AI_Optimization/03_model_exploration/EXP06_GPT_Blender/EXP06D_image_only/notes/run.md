# EXP06D · Single-image reconstruction with GPT-6.3 Astra and Blender

[Source](../input/input.png) · [Raw scene](../raw_export/EXP06D_raw.blend) · [Raw OBJ](../raw_export/EXP06D_raw.obj) · [Comparison scene](../comparison/EXP06D_200mm.blend) · [Comparison OBJ](../comparison/EXP06D_200mm.obj)

![Blender render from the fitted camera](../screenshots/matched.png)

## Input protocol

The only product data file read during generation was the 1254 × 1254 front view, input/input.png. The input hash matches the shared experiment image. The generator starts with an empty Blender scene. It reads pixel values, constructs geometry in image-relative units and exports the result before any metric scaling. It imports no geometry, dimensions, extra views or earlier generator.

This is a single-image, GPT-authored procedural reconstruction. The authoring conversation had already covered the reference dimensions and EXP06C. The run demonstrates a one-file execution path. Previous exposure limits claims of a blinded comparison. The script contains image-specific search boxes, pixel landmarks and shape assumptions selected by GPT while inspecting this picture. It is tailored to this composition.

## Construction and evidence

- The visible lower contour of the wood gives a 1121 px span. A circular-foot assumption yields an estimated camera elevation of 15.96°. The upper glass edge fits a circle of radius 498.11 px. The front snow lip is estimated at row 909.
- Colour masks locate the stars, eyes, nose, ears, hat and parcels. The branch profiles, hidden surfaces, object depths and bow paths are estimates. Seed 73 controls the left tree's bead placement and 74 controls the right tree's.
- The dome, pedestal, snowfield, two trees, rabbit and three parcels are separate meshes. The [interior](../screenshots/interior.png), [clay render](../screenshots/solid.png) and [rear view](../screenshots/back.png) show the volume and inferred layout. The glass is hidden for the first two views. Its viewport display is wireframe for editing.
- The front wood and lettering use image projection. The rear repeats side grain. The lettering is flat. The glass is an open, single-surface shell. Wall thickness, seats, underside details and physical assembly fit are unresolved. Small decorations may overlap or have gaps. The shape and number of branch tips differ from the photograph.

## Measurement after generation

| Quantity | Value |
| --- | ---: |
| Raw width × depth × height in image widths | 0.893939 × 0.893939 × 0.743720 |
| Vertices / faces / triangles | 118,567 / 122,870 / 234,108 |
| Uniform multiplier to metres | 0.268918369 |
| Scaled width × depth × height in mm | 240.3967 × 240.3967 × 200.0000 |
| Width and depth deviation from 237.04 mm | +1.42% each |

The separate comparison script reads the saved raw scene and scales the entire assembly equally along all axes. The 200 mm height is a comparison convention. The equal width and depth follow from rotational symmetry. A clean-scene reimport of each OBJ verified per-part bounds, triangle counts, material names and the shared image path. [Measurements](measurements.json)

## Reproduction

From this directory, run the following commands with Blender 4.5.17 LTS. The first command generates the unscaled model and renders. The second creates the 200 mm copy and verifies both exports. Both commands rewrite their respective outputs.

```powershell
& "D:\software\blender.exe" --background --factory-startup --python-exit-code 1 -P .\from_image.py
& "D:\software\blender.exe" --background --factory-startup --python-exit-code 1 -P .\compare_scale.py
```

The Blender files embed the source image. Keep the input folder alongside raw_export and comparison for OBJ use. Import with scale 1, forward −Z and up Y. OBJ uses basic colours for procedural wrapping papers and approximate glass opacity. Open the BLEND and render with F12 to see the full materials.

The measured successful run took 0.650 s for image processing and mesh construction, 0.061 s for raw export and save, and 39.121 s for eight Cycles GPU renders at 32 samples. These intervals exclude Blender startup, GPT authoring, previews, validation and user time. Additional local generation and export fees were zero. Account usage and electricity were unmetered. [Timings](timings.json) · [Settings](settings.json) · [Settings screenshot](../screenshots/settings.png)
