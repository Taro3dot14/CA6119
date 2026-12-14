# Christmas Snow Globe — AI reconstruction v0.1.0

Meshy 6 Lite v01 is the selected prototype for visual comparison and further editing. The project team used a single image to generate the base mesh with [Meshy](https://www.meshy.ai/), then adjusted the materials, glass shading and scale. The source generation was labeled [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [technical report](https://github.com/Wenqi77Zhang/christmas-snow-globe/blob/ai-v0.1.0/ai_reconstruction/AI_Reconstruction_Report.en.md) documents the reference, changes and remaining defects.

## Import

1. Extract the full ZIP. Keep `SnowGlobe_AI.obj`, `SnowGlobe_AI.mtl` and the `textures/` directory together.
2. In Blender, choose **File → Import → Wavefront (.obj)**. Select `SnowGlobe_AI.obj` and use scale **1**, forward **−Z** and up **Y**.
3. Interpret one file unit as one metre. The assembly is about **248.88 × 248.93 × 200.00 mm** in width, depth and height. For importers that interpret OBJ coordinates as millimetres, scale by 1,000 and check for a 200 mm height.

## Appearance and limitations

The model contains 380,906 triangles in one mesh object. The MTL uses `textures/basecolor_alpha.png` for colour and opacity and `textures/normal.png` for surface detail. If the dome looks opaque, check the material's alpha connection and transparency settings. Viewer support varies.

The original connections remain. The snow rim, rear decorations and glass visibility still need refinement. The lettering is textured. Wall thickness, assembly fit and printability remain to be evaluated.
