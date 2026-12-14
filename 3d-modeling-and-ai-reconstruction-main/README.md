# Smart Manufacturing: AI Reconstruction of a Christmas Snow Globe Ornament for 3D Printing

We modeled a dry snow globe in Blender and reconstructed it in Meshy from [a single image](ai_reconstruction/references/input.png). The comparison examines how well the AI model preserves the ornament's proportions, surface detail and features needed for printing and assembly.

## Models and downloads

| Traditional modeling · Blender | AI reconstruction · Meshy 6 Lite |
| :---: | :---: |
| [<img src="traditional_modeling/references/01_Native_Blender_Render.png" width="400" alt="Blender render of the assembled snow globe">](traditional_modeling/references/01_Native_Blender_Render.png) | [<img src="ai_reconstruction/references/meshy6lite_reuploaded_preview.png" width="346" alt="Meshy preview of the selected 6 Lite model after material adjustments">](ai_reconstruction/references/meshy6lite_reuploaded_preview.png) |
| [Download OBJ · v1.1.1](https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/releases/download/v1.1.1/SnowGlobe_OBJ_v1.1.1.zip) | [Download OBJ · v0.1.0 preview](https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/releases/download/ai-v0.1.0/SnowGlobe_AI_v0.1.0.zip) |
| [Traditional modeling report](traditional_modeling/Traditional_Modeling_Report.en.md) | [AI reconstruction report](ai_reconstruction/AI_Reconstruction_Report.en.md) |

## Model comparison

Both models are **200 mm tall**. At that height, the AI reconstruction is about **12 mm wider** than the Blender reference.

The **Blender model** keeps nine objects in their assembled positions. The snow insert, two trees, bunny and three gifts are designed for separate resin printing. The [assembly drawings](traditional_modeling/Traditional_Modeling_Report.en.md#assembly-and-interfaces) show how the six ornaments fit into the snow insert and how the glass cover seats in the engraved wooden base.

The **Meshy 6 Lite v01** mesh captures the cover, base and interior ornaments in a single object. We selected it because it preserved the main forms and could be exported at no extra cost. We kept all 380,906 triangles, adjusted the glass material to reveal the interior and applied the base lettering as a texture. The [rear-view inspection](ai_reconstruction/AI_Reconstruction_Report.en.md#rear-view-inspection) shows uneven glass transparency and dark seams along the snow rim. Wall thickness, fit and printability still need assessment.

## Import into Blender

The traditional OBJ uses millimeters. The AI OBJ uses meters.

1. Extract each ZIP into its own folder. Keep the OBJ, its matching MTL file and the `textures/` folder together.
2. To open each model in a separate scene, go to **Scene Properties → Units**. Choose **Metric** and **Millimeters**, then set **Unit Scale** as shown below.
3. Choose **File → Import → Wavefront (.obj)**. Set **Scale** to **1**, **Forward** to **−Z** and **Up** to **Y**. Check the overall dimensions before moving any parts.

| OBJ file | Unit Scale | Width × depth × height (mm) |
| --- | ---: | ---: |
| `SnowGlobe_Complete.obj` | 0.001 | 237.04 × 237.04 × 200.00 |
| `SnowGlobe_AI.obj` | 1 | 248.88 × 248.93 × 200.00 |

**To compare both models in one scene**, keep **Unit Scale** at **1**. Set the import scale to **0.001** for the traditional OBJ and **1** for the AI OBJ. Move the AI model 300 mm along the X axis to view them side by side.

Switch to **Material Preview** or **Rendered** to inspect the glass. For the traditional model, see the [material settings](traditional_modeling/Traditional_Modeling_Report.en.md#import-and-material-settings). For the AI model, check that the alpha channel of `basecolor_alpha.png` controls opacity and that `normal.png` supplies surface detail.

## Project files

The `traditional_modeling/` and `ai_reconstruction/` folders each contain a technical report and its figures in `references/`. Use the [model downloads](#models-and-downloads) for the OBJ packages. GitHub's source archives contain the documentation and figures only.

<details>
<summary>Local editing files</summary>

For the traditional model, place the extracted OBJ, MTL and `textures/` in `traditional_modeling/`. For the selected AI model, continue editing from a copy of `ai_reconstruction/final_export/meshy6lite_refined_v01/SnowGlobe_AI_Editable.blend`. The Blender scene, original AI generations and intermediate files stay in the local workspace.

</details>
