# Manual runs: Hi3D / Seed3D / GPT+Blender

Shared input:

`D:\CA6119\CA6119_AI_Optimization\03_model_exploration\_shared\input.png`

Rule: **do not pay** unless you explicitly confirm.

---

## EXP03 — Hi3D

1. Open https://hi3d.ai/ and sign in / register free.
2. Upload `EXP03_Hi3D\input\input.png`.
3. Prefer cheaper mode first (Flash / Fast if available).
4. Generate preview; screenshot settings + 3D view → `EXP03_Hi3D\screenshots\`.
5. Check Download:
   - Free download OK → save GLB/OBJ to `EXP03_Hi3D\raw_export\`
   - Download locked → stop; keep screenshots only (expected on free plan)

---

## EXP05 — Seed3D 3.0（即梦）

Official entry notes: [Seed3D 3.0](https://seed.bytedance.com/en/seed3d_3_0) · Jimeng path: 创作 → 生成 → 3D 生成 → Seed 3D

1. Open https://jimeng.jianying.com/ai-tool/home and log in.
2. Go: **生成** → **3D 生成** → **Seed 3D**.
3. Upload the same `input.png` as **front / single image** only (Round-1).
4. Geometry: start **Medium** (not Ultra).
5. Before submit: read on-screen credit / quota cost.
   - Free quota → run
   - Paid-only → stop and ask
6. If exportable: download **GLB** (or OBJ) to `EXP05_Seed3D\raw_export\EXP05_seed3d30.glb`
7. Screenshots → `EXP05_Seed3D\screenshots\`

---

## EXP06 — GPT + Blender（本地）

Goal: glass cover + precise size + separable components (not pure image-to-3D).

1. Keep ChatGPT / Cursor for script design help.
2. Implement in Blender 4.5 via `EXP06_GPT_Blender\scripts\`.
3. Target traditional envelope: height 200 mm; glass opening ~198 mm ID class.
4. Optional later: boolean/combine with AI interior from Hunyuan/Meshy.
5. Exports → `EXP06_GPT_Blender\raw_export\`

Tell me when Hi3D/Seed3D files or screenshots are ready; I will ingest and update metrics.
