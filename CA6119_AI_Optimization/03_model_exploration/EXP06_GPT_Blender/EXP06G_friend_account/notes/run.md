# EXP06G · Friend-account GPT re-run (short prompt)

15 December 2026 · classmate GPT account · Blender 4.5.17 LTS

[Received script](../WinterGlobe.py) · [Protocol copy](../model.py) · [Task](../protocol/task.txt) · [Sealed BLEND](../raw_export/original.blend) · [200 mm OBJ](../comparison/scaled.obj)

![Studio preview](../screenshots/preview.png)

## Protocol

- Prompt (only): `Generate a 3D model from the attached image using Blender Python.`
- Shared `input/input.png` (registered SHA-256 matches EXP01).
- First returned script kept unmodified. Original filename `WinterGlobe.py`; byte-identical `model.py` used by the runner.
- Local run: factory-empty Blender via [generate.py](../generate.py). Temp procedural texture writes allowed; project files other than the registered PNG blocked. **No AppContainer** (unlike EXP06F).
- The executed script **did not open** `input.png`. Artwork textures (`Walnut`, gift papers, carving) are generated in-process and packed. Product evidence for the author was the attached PNG in chat; runtime geometry does not re-read the file.

## Result after sealing

| Measure | Value |
| --- | ---: |
| Scaled size (mm) | 237.96 × 237.96 × 200.00 |
| Width / depth vs traditional 237.04 mm | +0.39% |
| Mesh objects / triangles | 69 / 404,392 |
| Blender execution | 2.02 s |
| Export | 0.08 s |

Screenshots: `../screenshots/` (front, oblique, back, right, top, solid, interior, preview). Glass object hidden for interior views: `Blown glass | double wall`.

## Relation to F

EXP06G is the **primary GPT + Blender control** for Step 3/4 (short prompt, friend account). EXP06F remains a **protocol appendix** (long task + AppContainer). Do not overwrite F archives.
