# Smart Manufacturing: AI Reconstruction of a Christmas Snow Globe Ornament for 3D Printing

![Christmas snow globe ornament](references/01_Native_Blender_Render.png)

*Product visualization rendered directly in Blender.*

A Christmas tabletop ornament model for smart manufacturing studies in AI-assisted reconstruction, material evaluation, and 3D printing preparation. The nine parts comprise a glass cover, an engraved wood base, a snow insert, two trees, a bunny, and three gifts. The assembly measures approximately **237.04 × 237.04 × 200.00 mm**. It is a dry display, with no liquid-filling or sealing system.

**[Download the complete OBJ project — v1.1.1](https://github.com/Wenqi77Zhang/christmas-snow-globe/releases/download/v1.1.1/SnowGlobe_OBJ_v1.1.1.zip)**

Read the [technical reconstruction report](Modeling_Report.en.md) for part dimensions, assembly interfaces, and material settings. It includes a direct Blender product render, orthographic views, an exploded assembly, and mesh sections. Part names are consistent across the report and figures, with exact OBJ object names listed in the report.

## Package Contents

| File or folder | Purpose |
| --- | --- |
| `SnowGlobe_Complete.obj` | Nine named objects in their assembled positions |
| `SnowGlobe_Complete.mtl` | Material definitions referenced by the OBJ |
| `textures/` | Base color, roughness, and tangent-space normal maps |
| `Modeling_Report.en.md` | Technical reconstruction report |
| `references/` | Four images embedded in the report |
| `README.md` | Project overview, import steps, and assembly guidance |

The GitHub repository and its automatic source-code archives contain documentation and reference images. Download the named OBJ project ZIP for the model and texture assets.

## Import into Blender

1. Extract the entire ZIP and keep the OBJ, MTL, and `textures` folder together.
2. Choose **File → Import → Wavefront (.obj)** and select `SnowGlobe_Complete.obj`. Use scale **1**, forward **-Z**, and up **Y**.
3. In **Scene Properties → Units**, choose **Metric**, set **Unit Scale** to **0.001**, and select **Millimeters**. Confirm the assembled height is **200 mm** without scaling individual parts.
4. Switch to **Material Preview** or **Rendered** mode. Use the report's material settings if the glass cover or texture maps display incorrectly.

## Fabrication and Assembly

The seven interior parts are intended for separate resin printing and assembly. The glass cover and wood base require separate fabrication. Preserve the glass seat, glass cover opening and cavity, six locating recesses, engraving, bow-loop openings, and permanent supports identified in the report.
