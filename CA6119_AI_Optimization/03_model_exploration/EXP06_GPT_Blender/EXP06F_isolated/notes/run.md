# EXP06F · Single-image reconstruction with isolated Blender execution

**Role (updated):** protocol appendix. Step 3/4 primary GPT control is **EXP06G**.

15 December 2026 · GPT-6.3 Astra · Blender 4.5.17 LTS

[Input](../input/input.png) · [Unedited answer](../model.py) · [Sealed BLEND](../raw_export/original.blend) · [Raw OBJ](../raw_export/original.obj) · [Studio BLEND](../comparison/studio.blend) · [200 mm OBJ](../comparison/scaled.obj)

![First submission under studio lighting](../screenshots/preview.png)

## What the author received

The sole product reference was the same 1254 × 1254 PNG used in EXP01. Its SHA-256 is 988cb5937a4af1640bb9c0a6a47d272e96b7a8bad624c3a3549a9a5910edd4a0. The [generic task](../protocol/task.txt) requested a complete editable reconstruction with inferred hidden surfaces, arbitrary scale, standard axes and a script-only response. The prompt omitted the subject name, dimensions, assembly instructions, prior models and evaluation targets.

The [launcher](../protocol/launch.py) created a fresh ephemeral Codex CLI run outside the repository. It removed inherited CODEX_* process variables, ignored user configuration, disabled project document loading, memory, search, shell, file viewing, plugins and other tool features, and attached one image. The initial working directory contained only input.png. The [invocation record](../protocol/dispatch.json) contains the argument list and timing. The [event log](../protocol/events.jsonl) records a new thread, a CLI feature warning, one turn, one answer and zero tool calls. The warning concerns experimental skill discovery suppression. The answer matches model.py byte for byte. The generator succeeded on its first execution without visual feedback or edits.

The controlled condition is **one product image in a fresh authoring session**. Standard service and runtime instructions still apply. The hosted model required network connectivity. CLI events document the interaction, with no separate audit of the service's internal context. The evaluator knew the prior experiments and supplied only the generic brief and registered image. The OS-enforced sandbox covered Blender execution. [Pre-run design](../protocol/design.md)

## Execution boundary

The original answer encodes GPT's visual estimates directly in Python. It constructs geometry, procedural materials and a hand-drawn inscription. It uses no external assets and performs no second PNG read. Geometry generation therefore has two stages, visual interpretation by GPT followed by local mesh construction. Running this script on its own reproduces the authored scene. Supplying a different PNG would require a new inference.

The Windows runner used a separate copy of Blender, a minimal environment and a temporary AppContainer profile with zero network capabilities. A [preflight](../protocol/probe_result.json) confirmed an AppContainer token and permission denials for the plan, EXP06E source and a file outside the test directory. The actual [generation process](../protocol/generator_process.json) used another fresh profile with the same capability policy. Its [seal](../raw_export/seal.json) records the AppContainer token, a second denied read of the outside file, Python access events, zero linked images, times and SHA-256 values. A Python audit hook supplements Windows permissions. Native Blender file reads need not appear in Python events.

The evaluator checked the sealed output hashes before loading the original. Evaluation and studio rendering ran separately after sealing. No geometry or appearance revisions were made. The comparison copy was centered, grounded and scaled by a single factor of 0.02151000171 metres per original unit.

## Evidence and measurements

| Metric | Result |
| --- | ---: |
| Raw extents in arbitrary units | 11.219992 × 11.219999 × 9.298000 |
| Comparison dimensions in mm | 241.3420 × 241.3422 × 200.0000 |
| Signed width and depth errors vs 237.04 mm | +1.8149% / +1.8150% |
| Mesh objects / Blender collections | 428 / 7 |
| Vertices / polygon faces / triangles | 759,106 / 762,116 / 1,516,508 |
| Raw and scaled OBJ triangle differences after reimport | 0 / 0 |
| Largest scaled OBJ bound change | 0.000104 mm |

Both OBJ imports retained 428 meshes. The equal horizontal extents follow from the circular base assumption. Normalizing height measures relative proportions only. EXP06E measured 238.72 mm across at the same height. The new run is about 2.62 mm wider. Prompt, inference and execution conditions differed, so these two observations cannot isolate the effect of sandboxing. [Full measurements](metrics.json)

The [interior material view](../screenshots/interior.png) and [interior clay view](../screenshots/interior_solid.png) show the rabbit, two trees, three gifts and snow separately from the wooden base and dome. The three gifts share one collection. The trees contain individual foliage, decorations and wires. The modeled letters remain visible in clay. The glass shows strong studio reflections and a gray band that masks parts of the outer branches. The [back view](../screenshots/back.png) and [top view](../screenshots/top.png) document inferred surfaces. Glass thickness, concealed interfaces, fit and printability remain unverified.

## Resource use and reproduction

| Phase | Seconds |
| --- | ---: |
| CLI request through complete answer | 540.348 |
| Blender script execution | 1.3089 |
| Original OBJ, MTL and BLEND save | 0.2142 |
| Nine Cycles views | 38.157 |

The CLI interval includes service and transport time. Separate timing excludes environment setup, human time and the evaluator's review. No additional purchase was made. Account usage and electricity cost were unpriced. The global script seed is 241225, with per-tree seeds 319 and 762. A fresh model response may differ. [Settings](settings.json) · [Settings screenshot](../screenshots/settings.png) · [View settings](renders.json)

Run `python verify.py` from the experiment directory to cross-check local records and digests. The archive supports consistency checks. Its hashes are stored locally without an external timestamping service.

For a geometry replay on Windows, use a new empty temporary directory. Place [prepare_runtime.py](../protocol/prepare_runtime.py) and [isolate.py](../protocol/isolate.py) there. Create runtime, audit, check and execution/input folders. Copy [probe.py](../protocol/probe.py) into check, [task.txt](../protocol/task.txt) into audit, and [generate.py](../generate.py), model.py and input/input.png into the corresponding execution paths. The runtime copier expects this machine's D:/software Blender layout. Run `python prepare_runtime.py`, `python isolate.py probe.py` and review check/results.json before running `python isolate.py generate.py`. Use the original archive for verification. A replay produces a new seal.

For postprocessing in a separate copy containing the sealed files, use [evaluate.py](../evaluate.py) and [render.py](../render.py). Both use the EXP06E evaluation pipeline. The studio scene uses wire display for the glass in Solid mode. F12 renders the complete model. Keep MTL beside OBJ, with import scale 1, forward −Z and up Y. The MTL approximates dome opacity at 0.13. Use the BLEND for procedural materials.

```powershell
& 'D:/software/blender.exe' -b --factory-startup --disable-autoexec --python-exit-code 1 -P ./evaluate.py
& 'D:/software/blender.exe' -b --factory-startup --disable-autoexec --python-exit-code 1 -P ./render.py -- 'Glass cloche | continuous hollow shell'
```
