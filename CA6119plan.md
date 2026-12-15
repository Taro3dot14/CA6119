# CA6119 项目：AI 三维建模探索、优化、选型及对比分析

## 1. 项目背景

我正在完成 NTU CA6119（Artificial Intelligence in Manufacturing）课程的 Project Assignment 2：Product Design and Manufacturability Analysis。

项目要求：

1. 使用传统 CAD 工具完成目标物体的三维建模，并导出 OBJ 文件。
2. 使用基于 AI 的三维建模工具，根据文本或图片生成相同的目标物体。
3. 比较传统建模与 AI 建模的优势、局限性及易用性。
4. 分析模型的几何质量和可制造性，并提出改进方案。
5. 制作不超过 6 分钟的小组演示视频，全员参与并露脸。
6. 每位成员独立完成个人项目总结报告。

项目截止日期为 2026 年 12 月 19 日。

我们的目标物体是一个圣诞水晶球摆件（Christmas Snow Globe Ornament），包含九个主要组件：透明玻璃罩、木质底座、积雪平台、左侧圣诞树、右侧圣诞树、中央兔子及三个礼物盒。这是一个干式装饰摆件，不涉及液体填充和密封系统。

## 2. 项目已有成果及参考资料

请首先仔细阅读仓库 README 和以下两份技术报告，了解已有成果、实验设置、模型缺陷及选型依据。

- GitHub 仓库：https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction
- 传统建模报告：https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/blob/main/traditional_modeling/Traditional_Modeling_Report.en.md
- AI 建模报告：https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/blob/main/ai_reconstruction/AI_Reconstruction_Report.en.md
- 传统模型下载：https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/releases/download/v1.1.1/SnowGlobe_OBJ_v1.1.1.zip
- 已有 AI 模型下载：https://github.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/releases/download/ai-v0.1.0/SnowGlobe_AI_v0.1.0.zip
- 统一实验输入图片：https://raw.githubusercontent.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/main/ai_reconstruction/references/input.png
- 玻璃罩分离参考图片：https://raw.githubusercontent.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/main/ai_reconstruction/references/cover_detached.png
- 传统模型渲染图：https://raw.githubusercontent.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/main/traditional_modeling/references/01_Native_Blender_Render.png
- 四视角参考图：https://raw.githubusercontent.com/Wenqi77Zhang/3d-modeling-and-ai-reconstruction/main/traditional_modeling/references/02_Orthographic_Views.png

请以实际仓库中的最新文件为准，不要仅依赖下面的概述。

### 2.1 已有传统建模成果

A 同学使用 Blender 完成了传统模型，包含九个独立组件。

- Width：237.04 mm
- Depth：237.04 mm
- Height：200.00 mm
- 玻璃罩壁厚：约 2.13 mm
- 玻璃罩底部开口内径：198.28 mm
- 包含底座装配槽及内部零件定位凹槽

### 2.2 已有 AI 建模成果

A 同学已经测试 Meshy 6 Lite、Meshy 6、Meshy 7.5、Tripo H2.5、Tripo H3.5 Preview 和 Tripo H3.5 Ultra。

目前初步选择的是 Meshy 6 Lite，因为它能够生成主要组件和真实的内部三维结构，且在 A 同学的实验中可以免费导出。

Meshy 6 Lite v01 的信息：

- 三角面数量：380,906
- Width：248.88 mm
- Depth：248.93 mm
- Height：200.00 mm
- 整体为单个网格对象
- 已进行初步材质、透明度和贴图优化
- 存在玻璃罩透明度不均匀、局部装饰细节缺失、蝴蝶结结构融合及尺寸比例偏差等问题

A 同学已经采用多视角观察、Solid View、内部视角、局部细节检查、面数统计及导出成本比较完成初步选型，但没有建立正式的加权评分机制。

## 3. 小组分工及我的工作范围

### A 同学

- Blender 传统三维建模
- 初始 AI 三维建模
- Meshy 和 Tripo 的初步实验
- 初始模型选型及初步材质优化

### 我负责

1. 在 A 同学 Meshy / Tripo 工作之外，探索其他 AI 三维建模工具；当前正式对照收敛为 **Hunyuan3D** 与 **GPT + Blender（主对照 EXP06G）**；EXP06F 保留为协议附录。
2. 对 **Meshy 6 Lite、Hunyuan3D、GPT + Blender（G）** 三种结果进行统一评估与比较（Hi3D 等仅作定性补充；F 作方法附录）。
3. 优化 AI 模型的生成策略及生成结果。
4. 完成最终 AI 模型选型。
5. 比较传统 Blender 建模与 AI 三维建模的优势、局限性及易用性。

### C 同学

- 工程验证
- 流形性、水密性、自相交等网格质量检测
- 壁厚、装配及可制造性分析
- 面向制造的改进建议
- 项目总结

注意区分我的工作与 C 同学的工作。我的重点是提升 AI 建模质量、进行模型选择及比较建模方法，不需要重复实现完整的工程验证体系。

## 4. 当前环境

我的电脑使用 Windows 系统，计划使用 Blender 4.5.17 LTS。

请首先检测当前环境中是否已经安装 Blender、Python、Git、pip，以及 numpy、trimesh、pandas、Pillow、OpenCV 等依赖。

不要假设软件已经安装成功。优先使用现有环境，缺少必要依赖时再安装或告知我具体操作。不要为了可选功能安装不必要的依赖。

Blender 支持通过命令行及 Python 脚本执行操作，因此请尽可能使用 Blender Python API 自动化完成模型导入、尺寸统一、渲染、模型统计、材质调整和导出，减少需要我手动操作 Blender 的步骤。

我对 Python 和 AI Agent 开发比较熟悉，但是对 Blender 的 GUI 操作不太熟悉。

## 5. 具体执行流程

请按照以下顺序推进项目，每完成一个阶段后，说明实际完成的工作、输出文件、发现的问题及下一阶段计划。

### Step 1：初始化项目及下载资料

建立清晰的项目目录，例如：

```text
CA6119_AI_Optimization/
├── 01_reference/
│   ├── traditional_model/
│   ├── images/
│   └── reports/
├── 02_baseline/
│   └── Meshy_6_Lite/
├── 03_model_exploration/
├── 04_optimization/
├── 05_evaluation/
│   ├── screenshots/
│   ├── metrics/
│   └── comparison/
├── 06_final_model/
├── 07_report/
├── scripts/
└── README.md
```

下载 GitHub 仓库中的相关资料、模型和参考图片。不要修改或覆盖 A 同学的原始模型及已有成果。所有生成结果、优化模型和实验数据分别保存。

如果需要，请提醒我向 A 同学获取传统模型原始 `.blend` 文件、`SnowGlobe_AI_Editable.blend` 文件以及未经后处理的原始 AI 模型。

### Step 2：建立传统模型和 AI Baseline

将传统 OBJ 和 Meshy 6 Lite OBJ 导入 Blender。

特别注意模型单位：

- Traditional OBJ 使用毫米作为坐标单位。
- AI OBJ 使用米作为坐标单位。
- OBJ 导入方向：Forward = -Z，Up = Y。
- 如果放入同一个 Blender 场景，统一使用 Metric、Unit Scale = 1，传统模型导入缩放系数为 0.001，AI 模型为 1。

实际导入后核对报告中的尺寸，避免单位或坐标轴错误。OBJ、MTL 和 textures 文件夹应保留正确的相对路径。

尽可能编写自动化脚本完成：

1. 导入两个模型。
2. 统一坐标及朝向。
3. 检查整体尺寸。
4. 统计顶点数、面数、三角面数量及对象数量。
5. 保存 Blender 工程。
6. 生成统一视角的对比图片。
7. 输出 Baseline 的基本指标及已知问题。

区分 Meshy 6 Lite 原始生成版本和 A 同学优化后的 v01 版本。如果无法获得原始生成文件，应明确记录这一限制，不能将优化后的模型当成未经优化的生成结果。

### Step 3：探索其他 AI 三维建模工具

#### 3.1 当前范围（已收敛）

Step 3 **暂时不再扩展** TRELLIS.2、Rodin、Seed3D 等付费/受阻平台。当前可进入正式对比的新增路线为：

1. **Tencent Hunyuan3D**（已导出：HF Shape + Official Studio V3.6）
2. **GPT + Blender Python**（**主对照：EXP06G** 朋友账号 + 短 prompt；**附录：EXP06F** 隔离执行 + 长 `task.txt`）

**Hi3D / Hitem3D** 仅有网页预览截图、免费档无法下载 mesh，**不进入定量 mesh 对比**，可保留截图作定性补充说明。

后续评估与选型的 **主比较对象固定为三种**：

| 角色 | 模型 | 说明 |
|---|---|---|
| A 同学基线 | **Meshy 6 Lite v01** | `02_baseline/Meshy_6_Lite/` |
| Step 3 新增 | **Hunyuan3D** | `03_model_exploration/EXP01_Hunyuan3D/` |
| Step 3 新增 | **GPT + Blender（主对照 G）** | `EXP06_GPT_Blender/EXP06G_friend_account/`；F 见 `EXP06F_isolated/` 协议附录 |

三者均使用同一张 `input.png`（或等价副本）作为产品图像输入；GPT 路线另有任务文本约束，报告中需与图生 3D 平台区分说明。主对照采用 G 的原因：外账号、一句短 prompt，与 Meshy/Hunyuan 的“单图输入”更可比；F 证明加严隔离与长任务仍可出结果，但不作为主槽位。

#### 3.2 调研与实验记录要求

首先调研候选平台当时可用的官方网站、在线 Demo、实际模型版本、免费额度、导出权限、输入方式及硬件要求。

优先使用能够在线运行和免费导出模型的方案，不要直接部署需要大量 GPU 资源的模型。

第一轮实验尽量使用 A 同学已经处理好的同一张 `input.png`，以保证输入条件一致。

如果平台支持多视角输入，暂时先进行单图实验，之后再单独测试多视角优化。

每次实验记录：

| 字段 | 说明 |
|---|---|
| Experiment ID | 实验编号 |
| Platform | 平台名称 |
| Model Version | 实际使用版本 |
| Input Image | 输入图片及文件路径 |
| Input Mode | Single Image / Multi-view 等 |
| Generation Settings | 实际生成参数 |
| Seed | 随机种子，如可获得 |
| Generation Time | 实际生成耗时 |
| Export Format | OBJ / GLB 等 |
| Triangle Count | 三角面数量 |
| Generation Cost | 生成费用 |
| Export Cost | 导出费用 |
| Main Findings | 主要优缺点 |

保存原始生成模型、生成参数截图、渲染图片及实验记录。Hi3D 等无法导出者至少保存预览截图与阻塞原因。

如果某个平台需要登录、人工上传图片、验证码、购买额度或人工确认，请给出准确的网址、操作步骤和需要我提供的文件。

未经我确认，不要购买订阅或产生费用。不要虚构任何 AI 模型生成结果、耗时、价格或评估数据。

### Step 4：建立统一的模型评估流程

不采用复杂的主观百分制加权评分。延续 A 同学的定性评估方法，并增加标准化检查规则及客观量化指标。

**定量与标准化视图对比**优先覆盖三套可导出结果：**Meshy 6 Lite v01、Hunyuan3D、GPT + Blender EXP06G**。EXP06F 与 Hi3D 等仅作附录/定性，不占主对比槽位。

#### 4.1 基础条件检查

判断模型是否满足：

- 玻璃罩、底座及内部主要组件基本完整。
- 兔子、圣诞树及礼物盒具有真实三维几何，而不是简单贴图或浅浮雕。
- 不存在难以修复的重大结构缺陷。
- 可以导出 OBJ 或通过 Blender 转换为 OBJ。
- 可以进行后续编辑和优化。

存在严重结构缺失的模型不直接进入最终选型，但保留为对比案例或后续优化对象。

#### 4.2 标准化定性评估

统一参考模型和 AI 模型的朝向、整体高度（200 mm）、地面位置、摄像机位置及投影方式、光照、背景及渲染分辨率（建议 1024 × 1024）。

使用等比例缩放，不得通过分别调整 XYZ 三个方向掩盖原始比例偏差。

尽可能使用 Blender Python 自动生成：

- 正面带材质视图
- 背面带材质视图
- 侧面带材质视图
- 顶部视图
- 无材质 Solid View
- 内部结构视图
- 兔子局部细节
- 圣诞树及礼物盒局部细节

对于内部结构视图，如果无法直接隐藏玻璃罩，可以在副本场景中进行截面观察或其他不影响原始模型的检查。

使用统一的检查表：

| Criterion | 检查内容 |
|---|---|
| Glass Cover Completeness | 玻璃罩外部轮廓及完整性 |
| Glass Transparency | 玻璃罩透明效果 |
| Wooden Base | 木质底座 |
| Snow Insert | 积雪平台 |
| Left Christmas Tree | 左侧圣诞树 |
| Right Christmas Tree | 右侧圣诞树 |
| Bunny | 中央兔子 |
| Left Gift | 左侧礼物盒 |
| Right Gift | 右侧礼物盒 |
| Front Gift | 前方礼物盒 |
| Tree Decorations | 树顶星星及金色装饰 |
| Bunny Details | 兔子耳朵、帽子和围巾 |
| Gift Bow Details | 礼物盒蝴蝶结 |
| Merry Christmas Lettering | 底座文字 |
| True 3D Geometry | 内部真实三维结构 |
| Spatial Layout | 组件相对位置 |

每个检查项只允许以下四种判断：

- Pass：特征完整存在，与参考基本一致。
- Partial：特征存在，但有明显变形、融合或细节缺失。
- Fail：特征完全缺失或存在严重错误。
- Unknown：当前证据不足，无法可靠判断。

每项判断都应附带证据和具体缺陷描述。

可以使用 GPT 等多模态大模型辅助评估可见外观，统一使用相同的 Prompt 和匿名模型编号。

人工与 AI 使用相同的评估标准和图片材料，独立判断。存在分歧时，进一步检查局部图片或原始网格，不简单取平均分。

不得通过二维图片推断无法验证的内部结构、壁厚、流形性和可制造性。

如果某个模型无法导出，只能使用平台预览，则明确记录评估条件不同，并将无法检查的指标标记为 Unknown 或 N/A。

#### 4.3 客观量化指标

优先通过 Python 或 Blender API 自动统计：

- Width、Depth、Height
- Width Deviation、Depth Deviation
- Vertex Count、Face Count、Triangle Count
- Major Component Completeness
- True 3D Component Count
- Independently Editable Component Count
- Generation Time、Human Operation Time、Post-processing Time
- Generation and Export Cost

其中，组件完整性、真实三维组件数量和可独立编辑组件数量需要实际检查，不能仅凭对象数量或连通域数量自动推断。

尺寸偏差以传统模型为参考：

```text
Relative Deviation = abs(AI Dimension - Reference Dimension) / Reference Dimension × 100%
```

三角面数量仅作为描述性指标，不能直接认为面数越多，模型质量越高。

如果实现难度合理，可以额外增加：

- Silhouette IoU：多视角轮廓重合程度。
- Chamfer Distance：统一尺度、坐标及采样条件下的几何表面距离。

高级指标属于可选实验，不要影响核心任务进度。应明确其局限性，例如外部玻璃罩可能掩盖内部结构差异。

### Step 5：AI 模型优化

根据第一轮实验结果，选择表现较好的 1～2 个模型进行优化。

#### 5.1 多视角输入优化（Multi-view Generation）

利用传统 Blender 模型生成一致的正面、背面、左侧、右侧及其他视角图片。尽可能编写 Blender Python 脚本自动渲染。

将多视角图片输入支持 Multi-view Generation 的 AI 模型。

在尽量保持模型版本和其他生成参数一致的情况下，对比 Single-view Generation 和 Multi-view Generation，观察是否改善背面、侧面、内部结构及局部细节的还原效果。

#### 5.2 分组件生成优化（Component-wise Generation）

透明玻璃罩可能干扰 AI 对内部摆件的重建。尝试将生成任务拆分成两个独立任务：

- 任务 A：单独生成玻璃罩。
- 任务 B：单独生成木质底座、积雪平台、两棵圣诞树、兔子及三个礼物盒。

注意不是把两个组件放在同一张图片中一次性生成，而是分别执行独立的 AI 生成任务。

玻璃罩可以分别尝试透明材质参考图片及不透明灰色几何参考图片。

将生成结果导入 Blender，统一比例和相对位置，并组合为完整水晶球模型。

如果专业 AI 模型无法正确生成玻璃罩，可以尝试 GPT + Blender Python 进行程序化玻璃罩建模，再与 AI 生成的内部场景组合。

这种方案必须明确记录为 Hybrid Modeling，而不能将传统程序化重建部分归为专业图生 3D 模型的直接生成成果。

#### 5.3 Blender 后处理优化（Post-processing）

针对真实发现的问题，选择必要的优化操作：

- 玻璃罩独立材质设置及透明度修复
- 木材及积雪材质分离
- 局部异常几何修复
- 可分离组件的拆分
- 法线方向修复
- 必要的局部网格简化
- 模型朝向及尺寸比例调整
- 玻璃罩与内部场景组合

优先通过 Blender Python API 自动化实现。

注意：

- Separate by Loose Parts 只能分离原本不连通的网格，无法直接解决已经融合的组件。
- 不要盲目对整个模型进行平滑、减面或网格合并。
- 不要因为降低面数而破坏兔子耳朵、树顶星星、蝴蝶结等细节。
- 不要直接修改原始文件。
- 所有优化操作应保存脚本、参数及前后对比图。
- 如果某项优化没有实际改善效果，应如实记录。

每次优化后使用 Step 4 的相同评估流程重新检查模型。

### Step 6：最终模型选型

综合 A 同学已有实验和本次 Step 3 新增实验，在 **Meshy 6 Lite v01、Hunyuan3D、GPT + Blender EXP06G** 三者中完成最终选型。不强制使用加权总分。EXP06F、Hi3D 预览等不参与最终选型票决，仅可在报告中作方法/定性附录。

优先按照以下顺序进行判断：

1. 主要组件完整性与真实三维结构。
2. 几何准确性及整体外观。
3. 局部细节还原能力。
4. 可编辑性及后处理难度。
5. 生成耗时及实际成本。

生成统一的模型对比表，记录每个候选模型的优点、缺陷、量化指标、优化潜力和最终决定。

不能预先假定其他模型一定比 Meshy 6 Lite 更好。如果实验结果显示 Meshy 6 Lite 仍然是最佳方案，也可以继续选择它。最终选择必须由实际实验结果支持。报告须注明 GPT 主对照为 EXP06G，EXP06F 为协议附录及二者差异。

### Step 7：传统建模与 AI 建模的比较

至少比较以下三个版本：

- Traditional Blender Model
- Original AI Model
- Final Optimized AI Model

比较维度：

| Evaluation Dimension | 比较内容 |
|---|---|
| Modeling Workflow | 建模流程 |
| Modeling Efficiency | 建模效率 |
| Ease of Use | 易用性 |
| Geometric Accuracy | 几何精度 |
| Visual Fidelity | 外观还原度 |
| Structural Completeness | 结构完整性 |
| Editability | 可编辑性 |
| Controllability | 可控性 |
| Reproducibility | 可复现性 |
| Cost | 使用成本 |
| Post-processing Effort | 后处理工作量 |
| Manufacturability | 可制造性 |

其中，可制造性结论主要引用 C 同学的工程验证结果。

建模时间需要区分输入准备时间、AI 生成时间、人工操作时间、后处理时间及导出时间。人工操作时间可能包含在其他阶段中，应单独记录，避免重复相加。

不能仅使用 AI 初始生成时间与传统建模完整耗时比较。

每项重要结论应尽量对应真实的实验现象、截图或量化数据，避免使用没有实验依据的泛泛描述。

### Step 8：整理最终成果及交付文件

**状态（2026-12-15）：已完成。** 最终包在 `CA6119_AI_Optimization/06_final_model/`；英文报告 `07_report/AI_Optimization_Report.en.md`；C 交接 `07_report/HANDOFF_classmate_C.md`。OBJ 重导入验证约 **237.96×237.96×200 mm**、**404392** 三角面、**69** 网格。

最终生成：

```text
06_final_model/
├── SnowGlobe_AI_Final.obj
├── SnowGlobe_AI_Final.mtl
├── SnowGlobe_AI_Final.blend
├── SnowGlobe_AI_Final.glb
├── textures/
├── final_render.png
└── model_information.md
```

其中 OBJ 是课程要求的提交格式。

导出后重新导入检查模型几何、尺寸、材质及贴图路径是否完整。

由于 OBJ 对现代 PBR 材质的支持有限，需要保留 GLB 和 BLEND 版本作为补充，并记录玻璃透明材质的兼容性问题。

另外整理：

- AI 模型探索实验记录
- 标准化评估检查表
- 各模型对比表（CSV / XLSX）
- 优化前后对比图片
- 客观指标统计结果
- 最终模型选型依据
- Traditional vs. AI Modeling 比较结果
- 自动化脚本
- README.md
- AI_Optimization_Report.en.md

技术报告使用英文撰写，保持专业、自然、简洁，以实际实验和发现为核心，避免过于模板化的 AI 表达。

将最终 AI 模型、原始 AI 模型、材质文件、单位说明、已知缺陷及优化记录整理好，交给 C 同学进行工程验证。

## 6. 实施要求

1. 请作为实际执行项目的编程 Agent，而不是仅提供理论方案。
2. 优先检查当前工作目录、已有文件及本地环境。
3. 能够通过脚本自动完成的工作尽可能自动完成，例如模型导入、数据统计、标准化渲染、模型对比及报告整理。
4. 涉及第三方 AI 平台且无法自动操作时，为我提供明确的网页链接、参数设置及操作步骤，并告诉我生成完成后需要将什么文件放在哪个目录。
5. 不要重复 A 同学已经完成的实验，除非需要补充统一评估数据。
6. 不要过度开发复杂的 Agent 框架或评测系统。本项目的核心是实际建模实验、优化、选型及对比分析。
7. 所有实验结论必须来源于真实模型、实际运行结果或明确引用的已有报告。
8. 禁止编造数据、截图、评分、生成结果或优化成果。
9. 保留原始文件和每个实验版本，确保实验可追溯、可复现。
10. 不要未经确认修改远程 GitHub 仓库、提交代码或产生付费操作。
11. 遇到必须人工完成的步骤时，明确说明具体阻塞原因，并继续完成其他能够独立进行的任务。
12. 日常沟通和操作指导使用中文，最终技术报告及实验图表主要使用英文。

## 7. 立即开始执行

现在请从 Step 1 开始：

首先检查本地环境，阅读 GitHub 仓库的已有成果，初始化项目目录，下载已有模型及参考资料，并确认 Blender 是否能够通过命令行和 Python 脚本调用。

完成这些工作后，开始建立 Traditional Model 和 Meshy 6 Lite Baseline，不要一开始就编写最终报告或虚构实验结论。
