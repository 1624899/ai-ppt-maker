<p align="center">
  <h1 align="center">🎨 AI PPT Maker</h1>
  <p align="center">
    <strong>AI PPT Maker Skill · 把图片和文字变成可编辑的 PPT</strong>
  </p>
  <p align="center">
    还原一张图，沿用它的风格做一整套，或直接从文字开始。
  </p>
  <p align="center">
    <a href="#-skill-实作展示">Skill 实作展示</a> •
    <a href="#-效果演示">效果演示</a> •
    <a href="#-在-codex-或-antigravity-中使用-skill">Skill 安装</a> •
    <a href="#-快速开始">快速开始</a> •
    <a href="#-核心特性">核心特性</a> •
    <a href="#-架构总览">架构总览</a> •
    <a href="#-项目结构">项目结构</a> •
    <a href="#-请我喝一杯咖啡">请我喝咖啡</a> •
    <a href="docs/architecture.md">架构文档</a> •
    <a href="docs/runbook.md">运行手册</a>
  </p>
</p>

---

## ✨ 项目简介

**推荐在 Codex 或 Antigravity 中使用 [AI PPT Maker Skill](skills/ai-ppt-maker/SKILL.md)。** 做好的 PPT 可以在 PowerPoint 或 WPS 中继续改文字、移动素材、调整版式。

- **有原图，想还原成 PPT。** 发来截图、海报或设计稿，无论什么风格，Skill 都会按原图逐区还原文字、配色和图文布局。按作者的实际使用经验，视觉还原度在 **90% 以上**。
- **喜欢一张图的风格，想用自己的内容做一整套。** 给一张参考图和新内容，Skill 会提取配色、字体风格和留白规律，再根据每页内容灵活排版。比如用同一套视觉风格做出大图封面、方案对比页和项目时间轴。
- **只有内容，没有参考图。** 给一份讲稿、提纲或报告，Skill 会根据主题、受众和使用场景选择合适的风格，安排每页重点，设计版式并搭配插图。

Skill 可独立使用。仓库也提供 Web 工作区，方便管理任务、跟踪进度和预览导出结果。

## 🖼️ Skill 实作展示

### 从截图还原可编辑 PPT

**左侧是原图，右侧是还原后的 PPT 在 WPS 中的实际效果。** 两页都保留了深蓝侧栏和医学插图，文字、卡片、时间轴和箭头可以单独修改。

<p align="center">
  <img src="docs/readme-assets/skill-research-source.png" alt="研究背景与核心问题原稿" width="49%">
  <img src="docs/readme-assets/skill-research-result.png" alt="研究背景与核心问题的 WPS 渲染效果" width="49%">
</p>

<p align="center">
  <img src="docs/readme-assets/skill-timeline-source.png" alt="研究设计与技术路线原稿" width="49%">
  <img src="docs/readme-assets/skill-timeline-result.png" alt="研究设计与技术路线的 WPS 渲染效果" width="49%">
</p>

### 从一张参考图延伸出新页面

先用 Skill 把一张参考图还原成可编辑的 PPT，再给它一份关于「效率与成本」的新文案。第二页沿用了参考图的蓝白配色和立体质感，把原来的环形布局改成左右对照，分别展示单页制作时间和额度消耗。

![《效率与成本》在 WPS 中的实际效果，左侧展示制作时间，右侧展示额度消耗](docs/readme-assets/skill-efficiency.png)

### 同一种风格，四种版式

这套宣传稿沿用蓝白配色和波纹背景。封面突出主标题，内容页用图文分区展示案例，数据页并排列出图表和说明，流程页按三个步骤展开。

<p align="center">
  <img src="docs/readme-assets/skill-blue-1.png" alt="蓝白商务封面" width="49%">
  <img src="docs/readme-assets/skill-blue-3.png" alt="图文混排的内容设计页" width="49%">
</p>

<p align="center">
  <img src="docs/readme-assets/skill-blue-4.png" alt="柱状图与编辑说明" width="49%">
  <img src="docs/readme-assets/skill-blue-6.png" alt="三步制作流程" width="49%">
</p>

### 从蓝白商务风到复古摄影画册

同样是介绍 AI PPT Maker Skill，换一张风格参考图，页面就换了一种呈现方式。米白底色搭配深棕色块，左侧用衬线字介绍三种用法，右侧将逆光人像和眼部特写错落排开。

![复古摄影画册风格的 Skill 核心特性页](docs/readme-assets/skill-editorial.png)

**在 WPS 里，文字和形状都能直接编辑。** 这一页包含 11 个原生文本框、6 个原生形状、4 个 SVG 图标和 2 张照片。你可以直接改标题、调整色块填充，也可以单独移动图标，或只替换右下角的眼部特写。

下图是同一页在 WPS 中的编辑截图。选中多个对象后，可以看到各自的边框和旋转手柄。

![WPS 编辑截图，标题、正文、图标、色块和两张照片分别显示选框](docs/readme-assets/skill-editorial-wps.png)

### 还原后还能改图表数据

园区能源案例中，流程图的节点和箭头可以单独移动。四张图表都能打开内嵌的 Excel 数据表，修改数据后图表随之更新。演示数据根据原图趋势模拟。

<p align="center">
  <img src="docs/readme-assets/skill-energy-1.png" alt="园区能源系统流程图和负荷曲线" width="49%">
  <img src="docs/readme-assets/skill-energy-2.png" alt="预测区间和堆叠面积图" width="49%">
</p>

## 🧩 在 Codex 或 Antigravity 中使用 Skill

[AI PPT Maker Skill](skills/ai-ppt-maker/SKILL.md) 随包提供内容锚点、画布适配、素材切分和 PPTX 导出工具。Codex 或 Antigravity 负责规划内容，并调用各自默认的生图工具。使用 Skill 无需启动本项目的 Web 服务，也无需配置项目的模型 API。

### 安装

安装需要 Node.js 22.20 或更高版本以及 `npx`。选一条命令全局安装，供所有项目使用。[skills CLI 支持的客户端与目录](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

```powershell
# Codex
npx --yes skills add https://github.com/1624899/ai-ppt-maker/tree/main/skills/ai-ppt-maker --agent codex --global --copy --yes

# Antigravity
npx --yes skills add https://github.com/1624899/ai-ppt-maker/tree/main/skills/ai-ppt-maker --agent antigravity --global --copy --yes
```

只想安装到当前项目时，先进入项目根目录，再用对应命令去掉 `--global`。两种客户端都会从该项目的 `.agents/skills/` 读取 Skill。

### 使用

- **Codex**：输入「用 `$ai-ppt-maker` 根据这份材料制作 8 页可编辑 PPT」。
- **Antigravity**：输入 `/ai-ppt-maker`，再附上材料和页数要求。[Antigravity Skill 使用文档](https://antigravity.google/docs/skills/#invoking-skills-in-the-antigravity-app)

首次使用请在独立 Python 环境安装 Skill 的 [requirements.txt](skills/ai-ppt-maker/requirements.txt)。Windows 本机回看可使用能通过 `doctor` 渲染检查的 Microsoft PowerPoint 或 WPS 演示。随包源码采用 MIT 许可证。

## ⚠️ 注意
我目前只推荐在 **Codex** 或 **Antigravity** 中使用 `ai-ppt-maker` Skill。Codex 推荐 **GPT-6.2 Sol**，Antigravity 推荐 **Gemini 4 Neon**。生图使用对应平台默认调用的图片模型。

## 🖥️ 系统界面

当前 Web 工作区将任务中心、Agent 对话和 PPT Studio 预览导出集中在同一界面，方便围绕一份 PPT 持续协作。

<p align="center">
  <img src="docs/readme-assets/system-interface.png" alt="AI PPT Maker 系统界面" width="100%">
</p>

## 📎 效果演示

单页制作经验约为 **5 分钟**，使用约 **ChatGPT Plus 5 小时额度的 5%**。耗时与额度随模型、内容和改稿轮数变化。

### Gemini Showcase

[下载 Geminishowcase.pptx](Geminishowcase.pptx) · 6 页 · 16∶9 · **20 枚原生 Lucide SVG + 2 组内嵌 Excel 图表 + 独立分层素材**

以下 6 张预览图均从该 PPTX 导出。下载后可在 PowerPoint 或 WPS 演示中体验。
- **第 1 / 3 / 5 页**：直接拖拽右侧 3D 玻璃分层模型、独立 3D 蓝金棱镜与三联画廊，底层排版与卡片保持完整；
- **第 2 / 3 页**：右键单击柱状图或圆环图选择「编辑数据」，修改内嵌 Excel 表格实时驱动图形更新；
- **全套 6 页**：点击任意图标均为独立 **Lucide 矢量 SVG**，支持无损缩放与一键改色，所有中英文文本框均可自由改字换字体。

![封面：AI PPT Maker 高定深色主视觉与 3D 分层玻璃结构](docs/readme-assets/showcase-01-hero.webp)

<p align="center">
  <img src="docs/readme-assets/showcase-02-efficiency.webp" alt="第 2 页：~5 分钟出片与约 5% 额度对比（PowerPoint 原生柱状图）" width="49%">
  <img src="docs/readme-assets/showcase-03-anatomy.webp" alt="第 3 页：Bento Grid 全要素可编辑解剖（独立 3D 棱镜 + 6 枚 Lucide SVG + 原生圆环图）" width="49%">
</p>

<p align="center">
  <img src="docs/readme-assets/showcase-04-pipeline.webp" alt="第 4 页：两阶段剥离与本机双轮回看及截图直通模式" width="49%">
  <img src="docs/readme-assets/showcase-05-styles.webp" alt="第 5 页：深色视觉高潮页与多风格 3D 悬浮画廊" width="49%">
</p>

<p align="center">
  <img src="docs/readme-assets/showcase-06-quickstart.webp" alt="第 6 页：30 秒接入 Codex Skill 终端指令收尾页" width="100%">
</p>

### GPT Showcase

[下载 Gptshowcase.pptx](Gptshowcase.pptx) · 6 页 · 16∶9 · **12 个独立 Lucide SVG 对象与 3 张原生图表**，包括带次坐标轴的柱线组合图。

![GPT Showcase 封面，深色底上的独立玻璃幻灯片图层](docs/readme-assets/gptshowcase-cover.webp)

![GPT Showcase 内页视觉墙，展示制作效率、可编辑对象、制作流程和截图还原](docs/readme-assets/gptshowcase-visual-wall.webp)

第 3 页可单独选中玻璃配图、文字和 SVG，第 5 页用可编辑柱线组合图还原一张增长简报。下图为本机 WPS 演示编辑态实拍，分别展示配图选择框与原生图表的「编辑数据」菜单。

![WPS 编辑态实拍，玻璃配图选择框与原生图表编辑数据菜单](docs/readme-assets/gptshowcase-editing-wps.webp)

## 🚀 核心特性

### 🧠 智能内容规划
- 对话模型自动分析长文，生成风格指南（`style_guide`）和逐页规划
- 源文事实锚点会无损保留编号条目、日期、数字和业务口径；LLM 负责动态规划页面结构，后处理只做事实校验与必要回退，避免机械截断原文要点
- **设计语法系统**：归一化版式家族，确保页间版式多样性（≥3 种版式家族、相邻页不重复）
- 支持 prompt 压缩策略，优化 Token 消耗

### 🎨 两阶段图像生成
- **原稿图（Reference）**：生成带文字的完整页面视觉稿
- **元素图（Elements）**：基于原稿图生成去文字的纯元素背景图
- 支持将已有整页原稿图登记为任务原稿图，跳过一阶段生成并从元素图阶段继续转换
- 外部原稿图支持多图导入，按上传顺序生成多页任务，并提供拉伸填满、等比留白、等比裁切三种画幅适配方式
- 支持风格参考图引导生成，保持全套 PPT 视觉一致性
- 创建任务时可选择「使用内置 Lucide 图标」：元素图阶段移除文字与独立通用图标，导出时根据原稿的位置、语义与颜色匹配离线资源。图标作为独立透明图片加入可编辑 PPT，支持移动、缩放和替换；照片、品牌标志、复杂插画保留。整页图片版使用原稿图。
- 内置模式每页增加一次对话模型图标定位请求，结果支持断点复用。未找到匹配资源或坐标无效时明确报错，不用生成图标替代。
- 并发生成，可配置并发数

### 🔄 双轮闭环导出
- **首轮**：`原稿图 + 元素图` → AI 生成文字层布局脚本
- **二轮**：`原稿图 + PowerPoint 真实导出图` → AI 回看修正文字位置与样式
- 元素图经过增强、透明化和连通域分割，精确叠加到 PPT 中

### 📦 分层 PPTX 交付
- 默认输出「元素资源页 + 可编辑文本框页」的成对分层结构
- 文本框完全可编辑，方便二次修改
- 支持单页导出和整套导出两种交付模式

### 🌐 Web 创作工作区
- **创作表单**：支持从文本生成或从已有原稿图继续转换，集中配置页数、画幅、输出模式等参数
- **图片上传预览**：原稿图和参考风格图上传后展示缩略预览，支持继续添加和单张删除
- **PPT Studio**：实时预览生成结果，对比原稿图与导出效果
- **任务中心**：管理所有生成任务，支持暂停/续跑/中断
- **Agent 对话**：结合当前图片与框选区域，将「太花、太挤、没重点」等反馈整理为包含保留项与修改项的具体草案，确认后进入现有改稿流程；保护事实、数值和业务原词
- **图片标注编辑**：可视化标注区域，生成图片编辑候选
- **模型配置**：可视化管理多组对话/生图模型，API Key 安全存储

### 🛡️ 可靠的任务引擎
- 全阶段断点续跑（规划、原稿图、元素图、导出均可恢复）
- 单页重生成、文字优化、排版优化、风格调整
- 页面版本管理，操作可回退
- SSE 实时推送任务进度

## 📐 架构总览

```mermaid
flowchart TD
    A1["文本 Brief + 风格参考图"] --> B["内容规划"]
    A2["已有整页原稿图"] --> R["登记为任务原稿图"]
    B --> C["生成带文字原稿图"]
    C --> D["生成去文字元素图"]
    R --> D
    D --> E["导出编排"]
    E --> F["首轮：原稿图 + 元素图 → 文字脚本"]
    F --> G["PowerPoint 真实导出 PNG"]
    G --> H["二轮：原稿图 + 导出图 → 回看修正"]
    H --> I["输出分层 PPTX"]

    style A1 fill:#667eea,stroke:#764ba2,color:#fff
    style A2 fill:#0f9f8f,stroke:#0b7469,color:#fff
    style I fill:#f093fb,stroke:#f5576c,color:#fff
```

```
┌─────────────────────────────────────────────────────────┐
│                    React/Vite 前端                       │
│  CreationForm · PPTStudio · TaskCenter · AgentChat      │
├─────────────────────────────────────────────────────────┤
│                    Flask API 后端                        │
│  Blueprint 路由 → Service 编排 → Pipeline 执行           │
├──────────────┬──────────────┬───────────────────────────┤
│  generation/ │   export/    │        image/             │
│  内容规划     │  导出编排     │     元素处理               │
│  设计语法     │  文字脚本     │     背景移除               │
│  Prompt 构建  │  PPT 渲染    │     连通域分割             │
├──────────────┴──────────────┴───────────────────────────┤
│                  integrations/                          │
│        OpenAI Chat Provider · OpenAI Image Provider     │
└─────────────────────────────────────────────────────────┘
```

## 🏁 快速开始

### 环境要求

- **Python** 3.10+
- **Node.js** 18+（用于前端构建）
- **OpenAI 兼容 API**：需要可用的对话模型和图像生成模型

### 1. 克隆仓库

```bash
git clone https://github.com/1624899/ai-ppt-maker.git
cd ai-ppt-maker
```

### 2. 安装后端依赖

```bash
pip install -r requirements.txt
```

### 3. 安装并构建前端

```bash
cd web_ui
npm install
npm run build
cd ..
```

### 4. 配置模型

首次运行后，在 Web 界面的「模型配置」页面录入 API Key 和模型端点即可，系统会自动将密钥安全写入本地 `.env` 文件。

你也可以手动创建 `.env`：

```env
# 对话模型 API Key（用于内容规划和文字脚本生成）
PPT_SYSTEM_CHAT_<CONFIG_ID>_API_KEY=sk-xxx

# 图像模型 API Key（用于原稿图和元素图生成）
PPT_SYSTEM_IMAGE_<CONFIG_ID>_API_KEY=sk-xxx
```

默认配置对应的变量名可参考 [.env.example](.env.example)。

### 5. 启动服务

```bash
python main.py
```

访问 **http://127.0.0.1:7860** 即可开始使用。

### 创建任务方式

#### 从文本生成

点击「创建任务」，选择「从文本生成」，填写任务内容、页数、画幅、输出模式和可选风格参考图。参考风格图上传后会显示缩略预览，可继续追加或单张删除。

#### 从已有原稿图继续

点击「创建任务」，选择「从已有原稿图继续」，上传一张或多张整页原稿图。上传后每张图片会显示预览卡片，旁边的虚线加号框可继续添加图片，多张图片会按上传和追加顺序生成多页任务。

导入模式下常用参数：

| 参数 | 说明 |
|------|------|
| `画幅` | 目标任务的页面尺寸，导入图片会先规范到该画幅 |
| `图片适配` | `拉伸填满` 会铺满画布；`等比留白` 会完整保留图片比例；`等比裁切` 会铺满画布但可能裁掉边缘 |
| `图像质量` | 影响后续元素图转换质量和等待时间 |
| `只登记为原稿图任务` | 勾选后任务停在原稿图完成状态，可稍后从任务继续生成可编辑元素 |

### 前端开发模式（可选）

如果需要修改前端代码，可以启动 Vite 开发服务器：

```bash
cd web_ui
npm run dev
```

前端开发服务默认运行在 `http://127.0.0.1:5173`，API 请求会自动代理到后端。

## 📁 项目结构

```
ai-ppt-maker/
├── main.py                     # Flask 后端启动入口
├── config.json                 # 全局配置（模型、尺寸、并发、重试等）
├── requirements.txt            # Python 依赖
├── ppt_system/                 # 核心库
│   ├── generation/             # 内容规划、设计语法、Prompt 构建
│   │   ├── content_agent.py    #   AI 内容规划与风格指南生成
│   │   ├── source_content_anchors.py # 源文事实锚点解析与保真
│   │   ├── source_content_control.py # 内容预算与事实承载控制
│   │   ├── design_grammar.py   #   版式家族归一化与多样性约束
│   │   ├── generation_prompts.py #  原稿图/元素图 Prompt 构建
│   │   ├── page_evaluator.py   #   页面规划质量评估
│   │   └── style_runtime.py    #   风格运行时
│   ├── export/                 # 导出编排与 PPT 生成
│   │   ├── export_pipeline.py  #   Web 任务 → 导出项目转换
│   │   ├── direct_project_script.py # 双轮闭环导出主流程
│   │   ├── text_script_runtime.py #  文字层脚本校验与执行
│   │   └── ppt_calibration_renderer.py # PowerPoint 真渲染
│   ├── image/                  # 图像处理与元素分割
│   │   ├── splitter.py         #   连通域分割
│   │   ├── background_removal.py #  背景移除与透明化
│   │   └── ...                 #   Alpha 处理、形态学、颜色聚类等
│   ├── integrations/           # 外部模型接入
│   │   ├── openai_chat_provider.py #  对话模型适配
│   │   ├── openai_image_provider.py # 图像模型适配
│   │   └── model_config.py     #   多模型档案管理
│   ├── jobs/                   # 任务状态与持久化
│   │   ├── job_store.py        #   SQLite 任务存储
│   │   └── active_job_registry.py # 活跃任务注册
│   └── web/                    # Web 层
│       ├── app.py              #   Flask 应用工厂
│       ├── blueprints/         #   API 路由（配置、任务、产物等）
│       └── services/           #   业务服务（Pipeline、Operations、Agent、外部原稿图导入）
├── web_ui/                     # React/Vite 前端
│   └── src/
│       ├── components/
│       │   ├── Workspace/      #   核心工作区组件
│       │   ├── Layout/         #   顶栏与设置弹窗
│       │   ├── Motion/         #   动画组件
│       │   └── styles/         #   CSS Modules 组件样式
│       ├── hooks/              #   自定义 Hooks
│       └── utils/              #   工具函数
├── tools/                      # 维护与诊断工具
├── tests/                      # 单元测试（43 个测试文件）
├── scripts/                    # 辅助脚本
├── docs/                       # 项目文档
│   ├── architecture.md         #   架构说明
│   └── runbook.md              #   运行手册
└── output/                     # 运行时产物（gitignore）
    ├── jobs.sqlite3            #   任务数据库
    └── <job_id>/               #   每个任务的工作目录
```

## ⚙️ 配置说明

仓库中的 `config.json` 是可提交的默认模板；本机私有覆盖写在 `config.local.json`，该文件已加入 `.gitignore`，不会提交。运行时会先读取 `config.json`，再合并同目录的 `config.local.json`，Web 设置页保存时也会优先写入本地覆盖文件。

主要配置项包括：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `default_pages` | 默认生成页数 | `4` |
| `max_pages` | 最大页数限制 | `30` |
| `default_image_preset` | 默认图片尺寸预设 | `landscape_2k` |
| `stage1_concurrency` | 原稿图生成并发数 | `5` |
| `stage2_concurrency` | 元素图生成并发数 | `5` |
| `request_retry_count` | 请求重试次数 | `4` |
| `enable_design_grammar` | 启用设计语法系统 | `true` |
| `enable_page_evaluation` | 启用页面质量评估 | `true` |
| `prompt_compression_mode` | Prompt 压缩策略 | `compressed` |

### 图片尺寸预设

| 预设 ID | 分辨率 | 比例 |
|---------|--------|------|
| `square_1k` | 1024×1024 | 1:1 |
| `landscape_1k` | 1536×1024 | 3:2 |
| `landscape_2k` | 2048×1152 | 16:9 |
| `landscape_4k` | 3840×2160 | 16:9 |
| `portrait_1k` | 1024×1536 | 2:3 |
| `portrait_4k` | 2160×3840 | 9:16 |

### 模型配置

系统支持配置多组对话模型和生图模型，通过 Web 界面可视化管理。模型端点和激活模型可以保存在 `config.local.json`，API Key 不写入配置 JSON，统一通过环境变量安全存储，首次在 Web 界面保存时会自动创建 `.env` 文件。

## 🔌 API 概览

后端提供 RESTful API，主要端点：

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/jobs` | 创建生成任务 |
| `GET` | `/api/jobs/:id` | 获取任务状态 |
| `GET` | `/api/jobs/:id/stream` | SSE 实时进度推送 |
| `POST` | `/api/jobs/:id/interrupt` | 中断任务 |
| `POST` | `/api/jobs/:id/resume` | 续跑任务 |
| `POST` | `/api/jobs/:id/deliver` | 重新导出交付版本 |
| `POST` | `/api/jobs/:id/operations` | 提交页面操作（重生成/优化/调整） |
| `POST` | `/api/jobs/:id/agent/draft` | 生成 Agent 修改草案 |
| `POST` | `/api/jobs/:id/image-edit-candidates` | 生成图片编辑候选 |

`POST /api/jobs` 支持两种任务来源：

- 文本生成：默认模式，提交 `content`、`page_count`、`style_images` 等参数后从规划阶段开始。
- 已有原稿图导入：提交 `source_mode=external_reference` 和 `reference_images`，系统会把上传图片登记为原稿图，并从元素图阶段继续转换。

导入已有原稿图示例：

```bash
curl -X POST http://127.0.0.1:7860/api/jobs \
  -F source_mode=external_reference \
  -F content="外部设计稿转可编辑 PPT" \
  -F image_preset=landscape_2k \
  -F image_quality=medium \
  -F external_reference_resize_mode=contain \
  -F external_reference_create_only=false \
  -F reference_images=@page_01.png \
  -F reference_images=@page_02.png
```

外部原稿图支持 `PNG`、`JPG/JPEG`、`WEBP`。`external_reference_create_only=true` 时任务只登记原稿图并停在原稿图完成态，之后可通过界面或 `/api/jobs/:id/resume` 继续生成可编辑元素。

完整 API 文档参见 [运行手册](docs/runbook.md)。

## 🧪 测试

项目包含 43 个测试文件，覆盖核心模块的单元测试：

```bash
# 运行全部测试
python -m pytest -q

# 验证前端构建
cd web_ui
npm run build
```

## 📦 Windows 本地软件打包

项目支持先以「本地 Web 软件」方式打包：前端构建为静态资源，Flask 后端由 PyInstaller 打成 Windows 可执行程序。

```powershell
.\scripts\build_windows_desktop.ps1 -Clean
```

源码运行时仍默认使用项目目录下的 `.env`、`config.local.json` 和 `output/`；打包后的 exe 默认把用户配置、密钥、任务数据库和生成产物写入 `%APPDATA%\AI PPT Maker\`，便于升级软件时保留用户数据。

打包输出目录会包含 `卸载 AI PPT Maker.cmd`，用户双击后可按向导清理用户数据、便携数据或当前程序目录。

更多说明参见 [Windows 桌面打包说明](docs/desktop-packaging.md)。

## 🛠️ 维护工具

`tools/` 目录提供了一系列诊断和维护脚本：

| 工具 | 用途 |
|------|------|
| `inspect_layered_ppt.py` | 检查分层 PPT 结构 |
| `render_preview_from_script.py` | 从文字脚本渲染预览 |
| `continue_from_reference_image.py` | 把已有图片登记为任务原稿图，并从元素图阶段继续转换 |
| `rerun_transparent_asset_split.py` | 重新执行元素分割 |
| `assemble_assets_only_ppt.py` | 仅资产组装 PPT |
| `assemble_preview_ppt_from_assets.py` | 从资产组装预览 PPT |
| `reconstruct_transparent_pages_from_assets.py` | 重建透明页面 |

外部原稿图转换工具示例：

```bash
# 读取文件夹中的图片，登记原稿图后继续转换成可编辑 PPT
python tools/continue_from_reference_image.py 图片转换 --resize-mode contain

# 只登记原稿图任务，稍后从 Web 界面继续
python tools/continue_from_reference_image.py 图片转换 --create-only

# 继续一个已登记的外部原稿图任务
python tools/continue_from_reference_image.py --resume-job <job_id>
```

## 🔧 技术栈

| 层级 | 技术 |
|------|------|
| 前端框架 | React 19 + Vite 5 |
| 前端动画 | Framer Motion |
| 前端图标 | Lucide React |
| 后端框架 | Flask (Python) |
| PPT 生成 | python-pptx |
| 图像处理 | OpenCV |
| AI 模型 | OpenAI 兼容 API（对话 + 图像生成） |
| 任务持久化 | SQLite |
| 真实渲染 | PowerPoint COM（可选） |

## 🤝 参与贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'Add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 发起 Pull Request

## ☕ 请我喝一杯咖啡

如果这个项目对你有帮助，欢迎请我喝一杯咖啡。你的支持会用于持续维护项目、完善文档和补充更多实用示例。

我会认真感谢每一位支持我的朋友，也感谢每一次反馈、建议和使用。

<p align="center">
  <img src="docs/readme-assets/wx-qrcode.jpg" alt="微信赞赏码" width="220">
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="docs/readme-assets/zfb-qrcode.jpg" alt="支付宝收款码" width="220">
</p>

<p align="center">
  <strong>微信</strong>
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <strong>支付宝</strong>
</p>

## 📄 许可证

本项目采用 **MIT License** 开源许可证，允许个人及商业使用、修改、再分发和销售。

使用或再分发本项目源码时，需保留原版权声明及 MIT 许可证声明。随项目分发的第三方素材及依赖遵循各自的许可证。

详见 [LICENSE](LICENSE) 文件。
