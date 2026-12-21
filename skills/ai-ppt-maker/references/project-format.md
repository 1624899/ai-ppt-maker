# 项目格式与命令

在最终交付目录外创建工作目录，所有路径均可自行指定。`project.json`、`brief.txt` 与图像可放在同一工作区；相对图片路径以 `project.json` 所在目录为基准。所有文本文件使用 UTF-8。

## 规划输入

先建项目，暂不填页面。按需设置 `generation_options` 中的 `include_cover_page`、`theme_color`、`page_richness_default`、按页码覆盖的 `page_richness_map` 和参考图约束 `reference_style_adherence`（loose、balanced、strict）。单页自动关闭封面。

```json
{
  "source_file": "brief.txt",
  "page_count": 1,
  "style_notes": "蓝色主调，白色背景，避免机械重复的卡片。",
  "style_reference_images": [],
  "generation_options": {"page_richness_default": "high"}
}
```

1. 有风格参考时运行 `style-analysis`，按返回的 system 和 prompt 分析 images 中最多三张图，将结果存入项目的 `style_guide`。无图跳过。
2. 运行 `planning`，读取完整提示和版式目录。按其 JSON 要求生成规划，将结果与返回的 `style_guide` 合并进项目，保留原始输入。按需填写 `visual_suggestion`。规划中的 `image_prompt` 仅为草稿。必须逐字保留的术语写入正文和 `required_terms`。超过八条时系统只展开前七条及其余标题，重要数字和事实应提前归并到可见要点内。
3. 运行 `validate` 和 `prompts`。无图走 compact，有图走 slot_brief，分别使用前四、前五个语义分区。核对每页最终版式和候选依据。若评估未通过，按 `revision_prompt` 只调整可操作的问题页版式，不改事实和已通过页面，重新校验并生成提示词。
4. 截图直接还原跳过上述步骤。非宽屏新做时将系统提示里的固定 16:9 改为用户画布比例。

## 项目 JSON

以下是一页项目的示例。多页时按顺序增加 `pages`，`page_no` 从 1 连续编号。文本框按规范化原稿填写。

```json
{
  "source_mode": "text",
  "page_count": 1,
  "style_notes": "浅色背景，深蓝标题，线性图标。",
  "source_file": "brief.txt",
  "canvas": {"width": 2048, "height": 1152},
  "design_mode": "professional",
  "slide_width_inch": 13.333333,
  "background_color": "#FFFFFF",
  "parallel_pages": 2,
  "style_reference_images": [],
  "required_terms": [],
  "style_guide": {
    "style_name": "简洁科技简报",
    "style_core": {
      "background_tone": "浅色背景",
      "palette": ["#163B6C", "#2C80D3", "#FFFFFF"],
      "title_style": "清楚的深蓝标题",
      "card_style": "仅在语义分组需要时使用容器",
      "icon_style": "简洁线性图标",
      "line_style": "细线连接"
    },
    "layout_families": ["hero_with_supporting_cards", "split_left_right", "timeline_horizontal"]
  },
  "pages": [{
    "page_no": 1,
    "title": "项目概览",
    "summary": "一句话说明本页主旨",
    "bullets": ["第一条有依据的事实"],
    "source_anchor_ids": ["S01"],
    "layout_family": "hero_with_supporting_cards",
    "layout_intent": {"intent": "key_message", "content_role": "context", "density": "medium", "item_count": 1, "has_metrics": false, "has_process": false, "visual_priority": "high"},
    "layout_reason": "以主视觉突出项目结论，辅助区呈现证据。",
    "layout_slots": ["项目结论区", "主视觉区", "事实依据区"],
    "element_plan": {"primitives": ["重点标记"], "icon_topics": ["项目"], "diagram_type": "无"},
    "page_richness": "medium",
    "visual_suggestion": "主视觉居左，右侧留出结论与证据区",
    "difference_from_previous": "",
    "reference_image": "images/page_01_reference.png",
    "resize_mode": "contain",
    "background_color": "#FFFFFF",
    "scene": [{"kind":"text","idx":0,"group":"项目概览","name":"页标题","step":100}],
    "text_boxes": [{
      "text": "项目概览", "left": 90, "top": 70, "width": 1100, "height": 100,
      "font_size": 38, "color": "#163B6C", "bold": true,
      "font_name": "Microsoft YaHei", "align": "LEFT", "valign": "TOP"
    }]
  }]
}
```

新建文本项目省略 `canvas` 时默认 2048×1152。截图还原显式指定画布。Codex 在规划时根据用途填写 `design_mode`，专业汇报用 `professional`，创意展示用 `creative`。页级同名字段优先。修改后重新执行 `prompts`。

可编辑项目使用[逐区建模](rebuild.md)。用 `Layout` 生成每页的 `scene`、`text_boxes`、`native_shapes` 和 `charts`。规划和规范化阶段允许尚未建模，试装、文字校验和导出时要求对象清单完整。坐标、行距、路径、阴影和描边宽度用画布像素。清单的 form、text、chart 各自通过从零开始的 idx 引用对应数组，每个引用必须恰好一次。path、picture 直接携带绘制参数。每一项必须有连续的业务组名和具体名称。

文本框的 `left/top/width/height` 使用 `canvas` 像素坐标。`text` 可包含换行。`font_size` 用 pt，颜色是六位十六进制值。可选字段有 `italic`、`align`、`valign`、`font_name`。`required_terms` 填写必须逐字保留的业务口径，校验器还会核对原文中的数字与日期。

导入已有整页原稿图时，设 `source_mode` 为 `external_reference`，按用户给定顺序设置各页 `reference_image`。此模式下 `source_file` 和 `layout_family` 可省略，相邻页面也可以使用同一版式。`resize_mode` 可选拉伸填满（`stretch`）、等比留白（`contain`）或等比裁切（`cover`）。

截图中的数据清晰可辨时，可在该页填写 `charts`。一个图表对象如下。坐标与尺寸使用画布像素，数据按分类顺序录入。

```json
{
  "type": "doughnut",
  "categories": ["本科", "硕士"],
  "series": [{"name": "人数", "values": [31, 1]}],
  "left": 960, "top": 220, "width": 480, "height": 420,
  "show_legend": true,
  "show_percentage": true
}
```

支持 `bar`（横向条形）、`column`、`line`、`pie`、`doughnut` 和 `area`。原生数据标签默认开启。饼图和环图可用 `show_percentage: true` 显示随数据更新的占比。条形图若原始值本身就是比率，录入小数（如 `0.25`），使用 `number_format: "0%"`。需要独立排版时，显式设置 `show_data_labels: false`，再录入独立文本框并在交付时告知用户。用 Layout.chart 在实际层序中加入图表。纯图表页可省略 `text_boxes`。

`charts` 是随包 Python 导出器的输入。需要柱线组合、次坐标轴，或交付由 `@oai/artifact-tool` 构建的图表时，使用[复杂图表与可编辑数据](advanced-charts.md)中的独立制作流程。

## 命令

以下命令在 Skill 根目录执行；若使用 PowerShell 读取中文内容，先运行 `chcp 65001` 并将控制台输出编码设为 UTF-8。

```text
python scripts/deck_cli.py doctor
python scripts/deck_cli.py style-analysis --project project.json --output style-request.json
python scripts/deck_cli.py planning --project project.json --output planning.json
python scripts/deck_cli.py anchors --source brief.txt --pages 1 --output anchors.json
python scripts/deck_cli.py validate --project project.json
python scripts/deck_cli.py prompts --project project.json --output prompts.json
python scripts/deck_cli.py normalize --project project.json --work-dir work
python scripts/deck_cli.py prepare --project project.json --work-dir work --pages 1
python scripts/deck_cli.py validate --project project.json --require-text-boxes --work-dir work
python scripts/deck_cli.py validate --project project.json --require-text-boxes --mode separate_slides --pages 2
python scripts/deck_cli.py export --project project.json --work-dir work --output result.pptx
python scripts/deck_cli.py export --project project.json --work-dir work --output one-page.pptx --mode overlay --pages 2
python scripts/deck_cli.py preview --pptx result.pptx --output-dir previews
python scripts/deck_cli.py preview --pptx result.pptx --output-dir previews --pages 3
```

`doctor` 输出 Python 依赖的导入状态、PowerPoint COM 的实测渲染状态，以及支持英语、简体中文和繁体中文的本机字体族。Windows 按代表性字符检测覆盖范围。PowerPoint 或字体探测不可用会单独报告，命令仅在必需的 Python 依赖缺失或加载失败时返回退出码 1。

`normalize` 把原稿写入工作目录 `page_XX/reference.png`。完成各页建模后，`validate --require-text-boxes` 核对清单、字体测量和边界。带 `--work-dir` 时同时检查局部文件。请按交付模式传入 `--mode`。

`prepare` 将对象试装并回读，输出 `page_XX/proof-overlay.png`。分层模式分别输出 `proof-assets.png` 和 `proof-text.png`。命令不交付试装稿。检查图来自 PPTX 的实际对象，渐变、字形和阴影为近似效果，图表仅标位置。请查看告警和静态图，特别是普通字低于 4.5:1、大字低于 3:1、文字框与画布边缘小于 2% 等情况。

`export` 重新组装并做相同检查，通过后才原子替换目标文件。默认 `overlay` 每张原稿一页，`separate_slides` 按资源页、文字和图表页成对导出。仅在明确要求时用 `image_only`。项目文件、交付文件与工作目录放在 Skill 之外。`preview` 用本机 PowerPoint 渲染实际文件，未实机回看时如实说明。

校验或导出的 `--pages` 使用项目中的逻辑页码，规划与事实锚点仍按整套检查。预览的 `--pages` 使用交付文件中的实际幻灯片编号。
