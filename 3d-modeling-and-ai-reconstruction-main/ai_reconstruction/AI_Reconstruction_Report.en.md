# Christmas Snow Globe Ornament — AI Reconstruction Technical Report

This report describes image-based AI reconstruction of a Christmas snow globe ornament using existing product images. Input sources include photographs, screenshots, and existing rendered images. The [traditional modeling report](../traditional_modeling/Traditional_Modeling_Report.en.md) documents the comparison baseline.

## AI 3D Reconstruction Workflow

The workflow below outlines the reconstruction stages and the feedback loop used to refine the model before export.

```mermaid
flowchart TD
    A[/"Product Reference Images"/]
    B["Define Reconstruction Objectives<br/>and Constraints"]
    C["Render and Preprocess<br/>Reference Images"]
    D["AI-Based 3D Reconstruction<br/>Image-to-Mesh Generation"]
    E["Scale Alignment<br/>and Mesh Refinement"]
    F["Geometry and Manufacturability Assessment<br/>Dimensional Deviation, Mesh Quality,<br/>Assembly Fit and Wall Thickness"]
    G{"Reconstruction<br/>Requirements Met?"}
    H[/"Reconstructed Model<br/>OBJ, Materials and Textures"/]

    A --> B --> C --> D --> E --> F --> G
    A -. Visual Reference .-> F
    G -->|No: Iterative Refinement| E
    G -->|Yes| H
```

## Reconstruction Objectives and Constraints

### Objective

Reconstruct the snow globe's appearance from 2D reference images and assess the reconstructed model's manufacturability.

### Constraints

| Aspect | Requirement |
| --- | --- |
| Input source | Use 2D images, including screenshots captured from a model viewer. Traditional model geometry, topology, and parameters are not accessed during image preparation or AI generation. |
| Appearance | Keep the glass cover, wood base, snow insert, two trees, bunny, and three gifts recognizable, with comparable layout and proportions. Interior objects must have actual 3D geometry. |
| Scale | Uniformly scale the comparison model to a height of 200 mm. |
| Output | Provide an editable mesh exported as OBJ, with its referenced material and texture files where used. |
| Refinement scope | Correct major appearance defects. Minor decoration, lettering, and texture differences are acceptable; cavities, locating recesses, and separable parts need not be fully recovered. |
| Manufacturability | Inspect cavities, openings, thin features, and unintended connections. Document defects, manufacturing implications, improvements, and remaining limitations. |

## Reference Image Rendering and Preprocessing

An existing [product render](../traditional_modeling/references/01_Native_Blender_Render.png) was retouched using OpenAI's built-in image-generation tool to prepare a [single-image input](references/input.png) for Meshy 6 Lite. The prompt requested a light gray background, reduced glass reflections, and more even illumination while preserving the main object layout.

<details>
<summary>Exact image-editing prompt</summary>

```text
Use case: lighting-weather.
Asset type: single-image input for an academic image-to-3D reconstruction project.
Input image 1 is the EDIT TARGET, an existing rendered product image. Perform a conservative image-only retouch of this exact image.

Primary request: replace the dark backdrop with a plain light neutral gray backdrop and reduce the broad bright window-like reflections and distracting glare on the glass, so the existing interior is easier to see. Keep a clear, continuous glass dome silhouette, its rim and subtle edge highlights. Use soft, even illumination. Preserve the source's square composition, viewpoint, perspective, product silhouette, relative proportions and object positions. Keep the full dome and entire wood base within the frame.

Invariants: the same tall green Christmas tree on the left and shorter green Christmas tree on the right, both with gold stars and gold decorations; the same white bunny in the middle with two upright ears, red hat and red scarf; exactly the same three gift boxes in the same places (pink-red gift with pale bow at left, small red gift with gold bow at front right, green gift with red bow behind it); the existing white snow platform and small snowballs; the same brown wooden pedestal and curved engraved words "Merry Christmas". Keep the bunny's face, pose, hat, ears, bow shapes, tree shapes, snow profile and base proportions faithful to the source. Preserve visible material colors and patterns.

Change only the background and lighting/reflection appearance as needed for clarity. This is not a redesign or a new camera view. Do not invent hidden back-side geometry, add or remove parts, rearrange objects, flatten the glass into an opaque shell, remove the glass cover, replace the bunny with a snowman, or add captions, labels, borders or a watermark.
```

</details>

| Original image · 1400 × 1400 | Processed image · 1254 × 1254 |
| :---: | :---: |
| [![Original snow globe render](../traditional_modeling/references/01_Native_Blender_Render.png)](../traditional_modeling/references/01_Native_Blender_Render.png) | [![AI-retouched reconstruction input](references/input.png)](references/input.png) |

*Figure 1. Reference image before and after 2D retouching.*

The processed image has a lighter background, less glass glare, and clearer interior objects. The main object count and arrangement remain recognizable, with the following detail changes:

| Area | Observed change |
| --- | --- |
| Bunny and snow | The bunny and three snowballs appear smoother and rounder; the snow insert's faceted front edge becomes a smoother, wavy outline. |
| Tree decorations | Leaf edges and gold garland on the left tree are redrawn in the former reflection band; stars and beads appear sharper. Details previously obscured by glare include AI estimates. |
| Gift details | The left gift's bow has rounder loops and reshaped ribbon ends. Diamond, stripe, and spot patterns on the three gifts are locally redrawn. |
| Wooden base | Wood grain and engraved strokes gain definition and contrast; the wording “Merry Christmas” is retained. |

## Model Generation and Reconstruction Adjustments

The [same cover-on image](references/input.png) was used to compare how each model represented the scene behind the glass. A convincing front view can come from a painted image, a raised pattern on the dome or a group of objects inside it. To distinguish these results, we turned off the textures, rotated each Meshy model and moved the camera inside the cover.

### Meshy — cover-on input

#### Meshy 6 Lite and Meshy 6

Meshy 6 Lite generated a **380,906-triangle** mesh. We applied **Meshy 7** to this existing mesh to generate 2K textures and physically based rendering (PBR) maps. The triangle count remained unchanged. Meshy 6 generated **957,086 triangles** from the same image, with automatic 2K texturing by Meshy 7.

| Meshy 6 Lite | Meshy 6 |
| :---: | :---: |
| [![Solid view of the Meshy 6 Lite dome and base](references/meshy6lite_solid.png)](references/meshy6lite_solid.png) | [![Solid view of the Meshy 6 dome and base](references/meshy6_solid.png)](references/meshy6_solid.png) |
| [![Meshy 7 textures on the existing 6 Lite geometry](references/meshy6lite_texture.png)](references/meshy6lite_texture.png) | [![Automatic textures on Meshy 6 with lettering on the base](references/meshy6_texture.png)](references/meshy6_texture.png) |

*Figure 2. The upper row shows the meshes with textures hidden. The lower row shows each model with Meshy 7 textures enabled.*

Both domes appeared opaque in solid view. Automatic texturing repeated the bunny and tree images across the glass. Meshy 6 reproduced the wood grain and “Merry Christmas” lettering more clearly, but the dome still obscured the interior.

#### Interior geometry

With textures hidden and the camera inside each dome, we could see the bunny, two trees, gifts and snowballs as three-dimensional forms. The 6 Lite mesh had retained these shapes even though the textured exterior concealed them.

| Meshy 6 Lite | Meshy 6 |
| :---: | :---: |
| [![6 Lite bunny with a shallow hat brim](references/meshy6lite_bunny.png)](references/meshy6lite_bunny.png) | [![Meshy 6 bunny with a rounded brim and distinct pompom](references/meshy6_bunny.png)](references/meshy6_bunny.png) |
| [![6 Lite star with rounded points](references/meshy6lite_star.png)](references/meshy6lite_star.png) | [![Meshy 6 star, garland and distinct beads](references/meshy6_star.png)](references/meshy6_star.png) |
| [![6 Lite gift with the left bow loop filled in](references/meshy6lite_bow.png)](references/meshy6lite_bow.png) | [![Meshy 6 gift with open loops and a distinct ribbon tail](references/meshy6_bow.png)](references/meshy6_bow.png) |

*Figure 3. Solid views inside the covers. The rows show the bunny, the right treetop and the front-right gift.*

Meshy 6 reproduced finer details. The hat brim was rounder, the star points were sharper and the tree decorations were more distinct. The difference was most visible on the gift bow. Meshy 6 preserved both openings, while the left loop merged into the ribbon on 6 Lite.

#### Meshy 7.5

Meshy 7.5 generated **1,814,272 triangles** in High Detail mode at Standard resolution, with automatic 2K Meshy 7 textures. The textured front view looked more convincing than the 6 Lite preview, particularly around the gifts and the base lettering.

| Textured front view | Oblique view with textures hidden |
| :---: | :---: |
| [![Meshy 7.5 with an apparently complete scene](references/meshy75_repeat_texture.png)](references/meshy75_repeat_texture.png) | [![Bunny and partial branches raised on the dome surface](references/meshy75_repeat_solid.png)](references/meshy75_repeat_solid.png) |

*Figure 4. With textures hidden, the bunny and lower branches appear as shallow relief on the front of the dome.*

[![Recessed impressions on the reverse of the front surface](references/meshy75_repeat_inside.png)](references/meshy75_repeat_inside.png)

*Figure 5. Looking back at the front of the dome from inside. The bunny and branches leave recessed outlines above the reversed base lettering.*

Some gifts projected from the snow, but the bunny and trees were part of the dome surface. The ears and star-topped branches visible in the texture lacked complete three-dimensional shapes.

### Tripo — cover-on input

#### Tripo H2.5 — cover-on input

The cover-on input used triangular topology, a 2,000,000-face limit, and 4K textures, with image enhancement, PBR, and part generation disabled. The result contained **502,094 faces**.

[![Tripo H2.5 result](references/tripo_h25_preview.png)](references/tripo_h25_preview.png)

*Figure 6. Tripo H2.5 reconstructs the interior group but lacks the complete cover and wood base.*

Trees, the bunny, and gifts have volumetric shapes. The snow insert is distorted, with extra rings and sheet-like structures. The incomplete product and geometry artifacts make this result unsuitable.

#### Tripo H3.5 Preview — cover-on input

H3.5 Preview used the same cover-on image and shared settings as H2.5, with Ultra geometry disabled. The result contained **1,986,326 faces**.

[![Tripo H3.5 with an opaque open-front cover](references/tripo_h35_preview.png)](references/tripo_h35_preview.png)

*Figure 7. Tripo H3.5 preserves the base and interior more fully, but the cover is opaque and open at the front.*

The wood base, circular snow insert, and interior group are more complete than in the H2.5 result. The opaque, open-front shell still fails to reproduce the complete transparent cover.

### Revising the input to expose the ornaments

Neither platform produced a transparent cover with a clearly visible interior. We therefore placed the dome beside the assembly in a [revised reference image](references/cover_detached.png) so the ornaments could be seen directly. The appendix gives the image-editing prompt.

#### Tripo H3.5 Ultra — detached-cover input

[![Revised reference showing the detached cover beside the assembly](references/cover_detached.png)](references/cover_detached.png)

*Figure 8. The revised input places the glass cover beside the assembly.*

The detached-cover reference produced an **Ultra** result with **5,375,070 faces**. Star-shaped tree tops, detailed decorations, and “Merry Christmas” lettering are visible in the white-shaded preview, but the assembly has no surrounding glass cover.

[![Tripo H3.5 Ultra uncovered assembly](references/tripo_h35_ultra_solid.png)](references/tripo_h35_ultra_solid.png)

*Figure 9. Tripo H3.5 Ultra retains detailed ornaments and visible lettering but lacks the glass cover.*

The missing cover would require a separate reconstruction. The modest visual improvement over the first 6 Lite result did not justify the additional cost of H3.5 export.

## Comparison and Final Model Selection

| Candidate | Main finding | Decision |
| --- | --- | --- |
| **Meshy 6 Lite** | The dome, base and main interior forms were present. Some small details merged. | **Selected for refinement** |
| Meshy 6 | More distinct ornaments and lettering. Export required a Pro subscription. | Higher-detail comparison |
| Meshy 7.5 | Convincing front view, but the bunny and trees formed a relief on the dome. | Excluded |
| Tripo H2.5 | Incomplete cover and base, distorted snow insert. | Excluded |
| Tripo H3.5 Preview | Opaque shell with an open front. | Excluded |
| Tripo H3.5 Ultra | Missing cover and limited visual gain for the export cost. | Excluded |

### Selected model — Meshy 6 Lite v01

Meshy 6 captured finer detail, but **Meshy 6 Lite** already reproduced the overall shape and layout needed for a first prototype. Its cover, base and three-dimensional ornaments provided a usable starting point for further editing. The improvement in small decorative features did not justify paying for a Meshy 6 export, so we selected the available 6 Lite mesh.

For **SnowGlobe_6Lite_MinimalRefinement_v01**, we followed a **minimum-change principle**. We retained all **380,906 source triangles**, the shapes and relative positions of the ornaments, and their existing connections. We adjusted material assignments and glass shading to reveal the interior, projected the wood grain and lettering from the [original 2D render](../traditional_modeling/references/01_Native_Blender_Render.png), and uniformly scaled the assembly to **200 mm** in height.

We kept the editable scene for further structural refinement and uploaded v01 to Meshy for visual inspection.

| Front view | Oblique view |
| :---: | :---: |
| [![Front of the locally refined 6 Lite v01 model in Meshy](references/meshy6lite_reuploaded_preview.png)](references/meshy6lite_reuploaded_preview.png) | [![Oblique view of 6 Lite v01 showing visibility problems near the base](references/meshy6lite_selected_oblique.png)](references/meshy6lite_selected_oblique.png) |

*Figure 10. Selected 6 Lite v01 in Meshy. The front view shows the ornaments and lettering. The oblique view reveals uneven visibility where the snow insert meets the base.*

### Rear-view inspection

In Meshy, the far side of the wooden base showed through the snow insert when viewed from behind. The size and position of the apparent gap changed as the model rotated.

| Meshy with textures | Meshy in solid view |
| :---: | :---: |
| [![Rear view with the far side of the wooden base showing through](references/meshy6lite_v01_rear_textured.png)](references/meshy6lite_v01_rear_textured.png) | [![Same rear view with a continuous base in solid shading](references/meshy6lite_v01_rear_solid.png)](references/meshy6lite_v01_rear_solid.png) |

*Figure 11. The apparent opening disappears when textures are hidden at the same camera angle.*

The base appeared intact when Blender rendered the same GLB. The positions of all **380,906 triangles** matched the editable mesh, which had **no open boundary edges**. The GLB uses one material with transparency enabled for the glass, snow and wood. These findings suggest a problem with how the viewer displays overlapping surfaces.

| Blender with the embedded texture | Blender with the separate opacity map |
| :---: | :---: |
| [![Hazy glass in the uploaded GLB rendered in Blender](references/meshy6lite_v01_rear_glb.png)](references/meshy6lite_v01_rear_glb.png) | [![Clearer interior with dark slivers still visible at the snow rim](references/meshy6lite_v01_rear_alpha_test.png)](references/meshy6lite_v01_rear_alpha_test.png) |

*Figure 12. Rear views in Blender with the same camera and lighting. Only the opacity input changed for the test on the right.*

Across 9,976 sample points on the rear dome, median opacity was **0.16** in the GLB and **0.06** in the separate texture. Lower opacity made the ornaments clearer. Dark slivers along the snow rim, a jagged white edge above the wood and breaks in the gold garlands remained visible.

### Remaining limitations and next steps

| Area | Proposed refinement |
| --- | --- |
| Glass and base | Give the dome its own transparent material and keep the snow and wood opaque. Check the exported opacity map and rotate the model through 360° in both viewers. |
| Snow rim and decoration | Inspect the snow-to-dome junction in cross-section. Align the material boundaries with the rim and correct the patchy colors on the garlands, hat and ribbons. The base lettering is a texture effect. |
| Geometry and assembly | Check the connected interfaces, cover cavity, base seat and locating recesses against the [traditional interface drawings](../traditional_modeling/references/04_Sections_and_Interfaces.png). |
| Scale and manufacture | At the current size of approximately 248.88 × 248.93 × 200.00 mm, wall thickness, tolerances and physical fit still require assessment. |

## Appendix: Reference and Texturing Prompts

The prompts below correspond to the detached-cover reference and texturing the original Meshy 6 Lite geometry.

<details>
<summary>Exact detached-cover image-editing prompt</summary>

```text
Use case: precise-object-edit.
Asset type: disassembled reference illustration for a two-part image-to-3D reconstruction workflow.
Input image 1 is the EDIT TARGET: the existing preprocessed snow-globe product image.

Create one wide landscape image showing the same product with its glass cover removed and placed separately to the right. On the left, preserve the wooden base, snow platform, two Christmas trees, central white bunny, three gifts and three small snowballs together as one intact assembly, in exactly the same relative layout and front-facing viewpoint as the source. Remove the glass cover from around that assembly so every interior subject is clearly visible. On the right, show ONLY the detached, empty clear glass cover standing upright on its lower circular rim. Show both groups completely, with a generous visible gap between them, on one plain light-gray background with soft even lighting.

The detached glass cover should keep the source's rounded dome and short straight lower sides, at the same relative scale as the left assembly: its opening corresponds to the snow platform. Depict it as a thin, hollow, open-bottom transparent cover, with subtle edge highlights and a visible elliptical lower rim. Do not place another wooden base, snow platform, objects or lettering beneath or inside it.

Preserve these source features on the left: taller green tree on the left and shorter green tree on the right, both with gold stars and gold decorations; one white bunny in the middle with two upright ears, red hat and red scarf; exactly three gifts in their original locations (pink-red diamond-pattern gift with pale bow on the left, small red striped gift with gold bow at front right, green spotted gift with red bow behind it); the same snow contour, three snowballs and brown wooden pedestal. Preserve the engraved wording "Merry Christmas". Keep the bunny's shape, ears, face, hat and pose, tree silhouettes, gift shapes, colors and proportions faithful to the source.

Change the cover's position and extend the canvas to fit the separated presentation. Do not redesign or scatter the interior objects. Do not duplicate the base or add any parts. Keep the cover transparent rather than opaque white. No arrows, labels, dimension lines, captions, borders or watermark.
```

</details>

<details>
<summary>Exact texturing prompt</summary>

```text
Texture this existing Christmas snow globe without changing its geometry. Outer dome: clear colorless transparent glass, very low roughness, nonmetallic, subtle edge reflections; keep it undecorated with no painted trees, rabbits or snow. Interior: two green Christmas trees with gold stars and ornaments; white bunny with black eyes, pink nose, red Santa hat and scarf; white snow platform and snowballs; red and green gift boxes with gold or cream ribbons. Pedestal: warm brown wood grain, dark engraved-looking cursive words "Merry Christmas" centered on the front. Keep each material on its corresponding part. Preserve all existing shapes and positions. No extra objects or repeated scene imagery on the dome.
```

</details>
