# Smart Manufacturing: AI Reconstruction of a Christmas Snow Globe Ornament for 3D Printing

*Technical Reconstruction Report*

A 200 mm tabletop ornament comprising a glass cover, an engraved wood base, and seven interior parts for separate resin printing and assembly. The design is a dry display; it has no liquid-filling or sealing system.

## Appearance

![Christmas snow globe ornament](references/01_Native_Blender_Render.png)

*Product visualization rendered directly in Blender.*

## Geometry

Dimensions are in millimeters, listed as width × depth × height. The assembled model measures approximately **237.04 × 237.04 × 200.00 mm**.

Part names match the figure labels. OBJ object names are the exact identifiers used on import.

| Part | OBJ object | Dimensions |
| --- | --- | --- |
| Glass cover | `Glass_Cover` | 212.39 × 212.39 × 170.54 |
| Wood base | `Wood_Base` | 237.04 × 237.04 × 44.70 |
| Snow insert | `Snow_Insert` | 197.24 × 197.25 × 31.47 |
| Left tree | `Tree_Left` | 82.27 × 79.95 × 109.14 |
| Right tree | `Tree_Right` | 68.65 × 69.61 × 91.53 |
| Bunny | `Bunny` | 43.01 × 34.94 × 64.97 |
| Left gift | `Gift_Left` | 30.95 × 30.96 × 25.51 |
| Right gift | `Gift_Right` | 26.03 × 26.04 × 21.47 |
| Front gift | `Gift_Front` | 23.20 × 23.19 × 20.67 |

![Front, right, rear and top orthographic views](references/02_Orthographic_Views.png)

The four views share a 20 mm reference grid and use Blender's Z-up axes. In the vertical views, Z = 0 is the wood base underside. The dashed outline represents the hidden glass cover. Use model coordinates and written dimensions for reconstruction, rather than measuring image pixels.

## Assembly and Interfaces

![Nine-part exploded assembly](references/03_Exploded_Assembly.png)

Print and finish the seven interior parts separately. Bond the two trees, bunny, and three gifts into the snow insert's six locating recesses; place the snow insert on the wood base and lower the glass cover vertically into the glass seat. Preserve the OBJ's assembly positions. The exploded offsets and partial glass cover cutaway are drawing conventions only.

| Feature | Requirement |
| --- | --- |
| Glass cover | Approximate wall thickness 2.13 mm; bottom opening ID 198.28 mm; maximum internal width 208.12 mm |
| Glass seat | Continuous annular groove in the wood base; inner lip diameter 197.30 mm, outer crest diameter 208.04 mm; nominal rim-support level 29.46 mm above the wood base underside |
| Glass opening clearance | Calculated radial clearance approximately 0.458 mm around the widest interior part; the glass cover rim nominally rests on the glass seat |
| Snow insert perimeter | Lower edge radius 98.35 mm; maximum radius 98.65 mm. Preserve the clearance to the glass cover and the six locating recesses |
| Locating recesses | Six recesses in the snow insert; original allowance approximately 0.20 mm per side. The smaller left tree foot has a slightly larger, unquantified gap |
| Engraving | Preserve the V-shaped *Merry Christmas* cut, maximum depth approximately 1.58 mm |

![Central section and locating interfaces](references/04_Sections_and_Interfaces.png)

Preserve the glass cover's internal cavity, the glass seat bearing surface, bow-loop openings, and integrated ornament connections. Retain the 171 spherical ornaments and 33 permanent supports. Each spiral garland has approximately 3.5 turns; nominal wire diameters are approximately 1.18 mm on the left tree and 1.20 mm on the right tree. The interior parts are solid; temporary printing supports are not included.

## Import and Material Settings

Keep `SnowGlobe_Complete.obj`, its matching MTL, and the `textures` folder together. Import with scale **1**, forward **-Z**, and up **Y**. Set Blender to Metric with Unit Scale **0.001** and length in millimeters; verify the 200 mm assembled height without rescaling individual parts.

| Setting | Value |
| --- | --- |
| `BaseColor.png` | sRGB |
| `Roughness.exr`, `Normal.exr` | Linear Rec.709 or appropriate non-color data; connect the tangent-space normal map through a Normal Map node |
| Glass cover material — Principled BSDF | Transmission 1.0; IOR 1.45; roughness 0.035 |
| Environment | `interior.exr`; rotation approximately 133°; strength 1.0 |
| Color management | AgX; Look None; exposure 0; gamma 1 |
