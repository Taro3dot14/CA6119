# Step 3 — AI Platform Survey (2026-12-14)

Goal: find online image-to-3D tools that can beat or meaningfully compare with **Meshy 6 Lite v01**, using the same `input.png`, without local GPU deployment and without unpaid purchases.

Shared input (do not replace unless running a controlled ablation):

- `03_model_exploration/_shared/input.png`
- Copied into each `EXP*/input/input.png`

## Priority ranking for this project

| Priority | Platform | Why |
| ---: | --- | --- |
| 1 | **Tencent Hunyuan3D** | Online studio + HF demo; advertised free daily gens; GLB/OBJ export possible |
| 2 | **Microsoft TRELLIS.2** | Official HF Space; free GLB export; PBR / transparency claims useful for glass |
| 3 | **Hyper3D Rodin** | Free preview for some tiers; OBJ/GLB export; pay-by-confirm (ask before spending) |
| 4 | **Hi3D (ex-Hitem3D)** | Useful for visual preview only on free plan — **downloads locked** without paid plan |
| 5 | GPT + Blender Python | **Primary:** [EXP06G](EXP06_GPT_Blender/EXP06G_friend_account/notes/run.md) (friend account, short prompt). **Appendix:** [EXP06F](EXP06_GPT_Blender/EXP06F_isolated/notes/run.md) (isolated long task). Earlier: E blind, D image-only, C hybrid. |

A classmate already screened Meshy / Tripo. Do **not** repeat those as new exploration unless needed for unified scoring later.

## Platform details

### 1) Tencent Hunyuan3D

| Item | Finding |
| --- | --- |
| Official studio | https://hy3d.tencent.com/ (also referenced as hy3d.tencent.ai / 3d.hunyuan.tencent.com) |
| HF demo | https://huggingface.co/spaces/tencent/Hunyuan3D-2.1 (**live**, ZeroGPU) |
| Model version to record | Studio version shown in UI; HF demo = **Hunyuan3D-2.1** |
| Input | Single image first; studio also supports multi-view (up to ~4) later |
| Free | Studio: advertised **20 free generations/day** after sign-in (verify in-account). HF: shape-only often works signed-out; textured needs ZeroGPU quota |
| Export | Studio: GLB / OBJ / STL / FBX / USDZ (per public descriptions). HF demo: GLB (and related mesh formats in demo code) |
| Local GPU | Not required for online routes |
| Risk | Sign-in may be required for studio; HF ZeroGPU often needs a Hugging Face token (anonymous quota is commonly exhausted); community licence territorial limits (EU/UK/KR) — Singapore/course use should be fine, but cite licence if publishing weights/output publicly |
| Agent note | HF `agents.md` states anonymous ZeroGPU calls fail with quota errors; provide `HF_TOKEN` from https://huggingface.co/settings/tokens if automating |

**Experiment folder:** `EXP01_Hunyuan3D/`

### 2) Microsoft TRELLIS.2

| Item | Finding |
| --- | --- |
| Official demo | https://huggingface.co/spaces/microsoft/TRELLIS.2 (**live**, ZeroGPU) |
| Model version | **TRELLIS.2** |
| Input | Single image (RGBA preferred); resolution options 512 / 1024 / 1536 |
| Free | Uses HF ZeroGPU. Anonymous often hits quota; Hugging Face account/token recommended |
| Export | Generate → **Extract GLB** → download `.glb` |
| Local GPU | Not required for HF Space |
| Risk | Queue / ZeroGPU limits; generation + extract are separate steps |

Suggested first settings (record exact UI values):

- Resolution: `1024`
- Seed: fixed `42` (uncheck randomize) for reproducibility
- Decimation target: default `300000`
- Texture size: default `2048`

**Experiment folder:** `EXP02_TRELLIS2/`

### 3) Hi3D (formerly Hitem3D)

| Item | Finding |
| --- | --- |
| Site | https://hi3d.ai/ (legacy https://hitem3d.ai/) |
| Model | v3.0 / v2.1 (record exact mode: Flash / Quality / Master) |
| Free | ~100 lifetime credits; **preview only** — multiple sources state **no 3D download on free plan** |
| Export | STL/OBJ/GLB etc. on **paid** plans |
| Decision for Round 1 | Generate preview for qualitative notes if free credits allow; **do not pay** unless user confirms. Without OBJ/GLB, cannot enter quantitative mesh baseline like Meshy |

**Experiment folder:** `EXP03_Hi3D/`

### 4) Hyper3D Rodin (backup)

| Item | Finding |
| --- | --- |
| Site | https://hyper3d.ai/ |
| Input | Single image; multi-view up to 5 later |
| Free | Free account / free previews for some medium-or-below settings; credits charged on confirm for higher tiers |
| Export | OBJ, GLB, FBX, STL, USDZ, etc. |
| Rule | Hover cost before Confirm. **Stop and ask** if any credit charge is shown |

**Experiment folder:** `EXP04_Hyper3D_Rodin/`

### 5) GPT-6.3 Astra + Blender Python

[EXP06F](EXP06_GPT_Blender/EXP06F_isolated/notes/run.md) records a fresh single-image CLI turn and an independent Windows AppContainer check for the Blender execution stage.

This independent hybrid experiment used the existing [Codex session](https://openai.com/codex/) for script authoring and a local [Blender installation](https://www.blender.org/download/) for geometry, rendering and export. The tested environment was Blender 4.5.17 LTS on Windows with bundled Python, NumPy and Segoe Script Bold. Cycles used an RTX 5060 Laptop GPU. The script includes a CPU fallback. No online 3D service or model weights were needed to rerun the script. Local OBJ, MTL and BLEND export succeeded without purchasing credits. Account quota was unmeasured.

The [run log](EXP06_GPT_Blender/notes/run.md) documents the supplied dimensions and the additional information available to this method. Use the following single-image protocol for the online candidates.

## Round-1 experimental protocol

1. Use **only** `_shared/input.png` (single-view).
2. Prefer free exportable GLB/OBJ.
3. Save: raw export, UI screenshots (settings + preview), wall-clock time, exact model/version string.
4. Fill one row in `experiment_log.csv`.
5. Do **not** invent triangle counts, costs, or quality scores before the file exists locally.
6. After at least one successful export, proceed to Step 4 unified evaluation on that mesh.

## Status snapshot (2026-12-14)

| Platform | Page reachable | Local export obtained | Notes |
| --- | :---: | :---: | --- |
| Hunyuan3D HF | Yes | Pending user run | Priority #1 |
| TRELLIS.2 HF | Yes | Pending user run | Needs HF login/token likely |
| Hi3D | Not fully verified in-session | Pending | Free download likely blocked |
| Rodin | Not fully verified in-session | Pending | Ask before credit confirm |
