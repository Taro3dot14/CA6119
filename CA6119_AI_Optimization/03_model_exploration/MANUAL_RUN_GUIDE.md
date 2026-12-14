# Step 3 人工操作指南（第一轮单图实验）

统一输入图（已复制到各实验目录）：

`D:\CA6119\CA6119_AI_Optimization\03_model_exploration\_shared\input.png`

规则：

- 先做 **单图**，不做多视角
- **不要付费**；若页面要求付费/扣积分，先停下来告诉我
- 生成完成后按下面「回传位置」放文件，我继续做导入统计与评估

---

## EXP01 — Hunyuan3D（优先）

### 路线 A：Hugging Face Demo（更快上手）

1. 打开：https://huggingface.co/spaces/tencent/Hunyuan3D-2.1
2. 上传：`_shared\input.png`
3. 先点 **仅几何 / Shape / 不带纹理**（页面按钮以实际英文/中文为准）  
   - 若可免费下载 GLB，先保存这一版  
   - 若有纹理生成且需要排队/登录，再试；失败就记录原因
4. 下载模型到：

```text
03_model_exploration/EXP01_Hunyuan3D/raw_export/
```

建议文件名：`EXP01_hunyuan3d21_shape.glb` 或 `.obj`

5. 截图保存到 `EXP01_Hunyuan3D/screenshots/`：
   - 上传后的输入图
   - 参数面板
   - 3D 预览（正面 + 能看内部/背面尽量多拍）
6. 在 `EXP01_Hunyuan3D/notes/run.md` 记下：开始/结束时间、是否登录、按钮名称、报错原文

### 路线 B：腾讯官方 Studio（额度更多时）

注意：`https://hy3d.tencent.com/` 在本机探测中 **连不上**。请改用：

1. 全球版：https://hy3d.tencent.ai/ （邮箱登录）
2. 中国版：https://3d.hunyuan.tencent.com/ （微信/QQ/手机号）
3. 登录后 Image-to-3D，上传同一张 `input.png`
4. 记录页面显示的模型版本与剩余免费次数
5. 导出 **GLB + OBJ（能下哪个下哪个）**
   - 若这是补充纹理/官方版结果，可另存为 `EXP01_Hunyuan3D/raw_export/EXP01_hunyuan_studio_*.glb`
   - 或新建备注说明与 HF Gen Shape 的差异
6. 截图参数与预览

### TRELLIS.2 现状（2026-12-14）

HF Space 报错：`requested GPU duration (360s) is larger than the maximum allowed`。  
Resolution 1024 与 512 均失败。**不要购买 HF PRO**（除非你明确同意）。EXP02 记为 Blocked。

---

## EXP02 — TRELLIS.2（优先）

1. 打开：https://huggingface.co/spaces/microsoft/TRELLIS.2
2. 若提示 ZeroGPU / 额度：登录 Hugging Face，并在 https://huggingface.co/settings/tokens 创建 token（只读即可）
3. 上传 `input.png`
4. 建议参数（可改，但请截图）：
   - Resolution = **1024**
   - Randomize Seed = **关闭**
   - Seed = **42**
   - Decimation Target = **300000**
   - Texture Size = **2048**
5. 点 **Generate**，等预览完成
6. 再点 **Extract GLB**，下载到：

```text
03_model_exploration/EXP02_TRELLIS2/raw_export/EXP02_trellis2_seed42.glb
```

7. 截图：参数、预览、下载成功页 → `EXP02_TRELLIS2/screenshots/`
8. 记录耗时到 `EXP02_TRELLIS2/notes/run.md`

---

## EXP03 — Hi3D（次优先，免费可能无法导出）

1. 打开：https://hi3d.ai/
2. 注册/登录，上传 `input.png`
3. 选较便宜的模式（如 Flash / Quality），生成预览
4. **检查是否允许 Download OBJ/GLB**
   - 若免费不能下载：只保存预览截图 + 写明限制，**不要付费**
   - 若能下载：放到 `EXP03_Hi3D/raw_export/`

---

## EXP04 — Hyper3D Rodin（备选）

1. 打开：https://hyper3d.ai/
2. 注册免费账号，Image to 3D，上传 `input.png`
3. 选可 **免费预览** 的档位（Medium 及以下通常可先看结果）
4. 鼠标悬停 **Confirm / Download**：
   - 显示 **0 credit / Free** → 可以确认并导出
   - 显示需要扣费 → **先问我**，不要点
5. 导出 OBJ 或 GLB 到 `EXP04_Hyper3D_Rodin/raw_export/`

---

## 你回传后我会做什么

1. 把导出模型导入 Blender，统一高度 200 mm  
2. 统计三角面/尺寸，更新 `experiment_log.csv`  
3. 做与 Baseline 同视角截图  
4. 进入 Step 4 统一评估（Pass / Partial / Fail）

## 建议执行顺序

1. EXP01 Hunyuan（HF shape）  
2. EXP02 TRELLIS.2  
3. EXP04 Rodin（仅免费可导出时）  
4. EXP03 Hi3D（仅作预览对比，除非你同意付费导出）
