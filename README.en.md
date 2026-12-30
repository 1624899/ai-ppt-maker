<h1 align="center"><img src="docs/readme-assets/banner.webp" width="100%" alt="AI PPT Maker"></h1>

<p align="center"><strong>Turn screenshots, design mockups and notes into editable PowerPoint slides.</strong></p>

<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-087F70?style=flat-square" alt="MIT License"></a>
  <a href="skills/ai-ppt-maker/SKILL.md"><img src="https://img.shields.io/badge/Skill-Codex%20%7C%20Antigravity-3456E8?style=flat-square" alt="Codex and Antigravity"></a>
  <a href="#gallery"><img src="https://img.shields.io/badge/PPTX-editable-D44B26?style=flat-square" alt="Editable PPTX"></a>
  <a href="https://github.com/1624899/ai-ppt-maker/stargazers"><img src="https://img.shields.io/github/stars/1624899/ai-ppt-maker?style=flat-square&amp;color=F4B829" alt="GitHub stars"></a>
</p>

<p align="center"><a href="#install">Install</a> · <a href="#gallery">Gallery</a> · <a href="#web">Web app</a> · <a href="#dev">Developer guide</a> · <a href="#support">Support</a></p>

![WPS renders showing a title edit, a new fill color and a photo moving independently](docs/readme-assets/editing.gif)

**[Download the editable slide](docs/readme-assets/editable-slide.pptx)** · [View the selection boxes in WPS](docs/readme-assets/skill-editorial-wps.png)

The animation uses WPS renders of this sample. Change the title, recolor the brown shape or move the inset photo without disturbing the rest of the slide. It contains 11 text boxes, 6 shapes, 4 SVG icons and 2 photos.

| Start with | Try this prompt |
| --- | --- |
| A screenshot | Recreate this slide. Keep its colors and layout, and make the title, cards and arrows independently movable. |
| A reference image and a new report | Match the type and spacing in this image. Turn my report into a cover, a comparison slide and a timeline. |
| Speaker notes | Make an eight-slide project update. Keep the original numbers and end with next steps. |

<a id="install"></a>

## Install the skill

The [standalone skill](skills/ai-ppt-maker/SKILL.md) uses your agent for planning and image generation. Local Python scripts lay out the slides and export the PPTX. You can skip the web server and its API configuration.

### 1. Choose your agent

Use Node.js 22.20 or later with `npx`. Run **one** of these commands for a global install.

```powershell
# Codex
npx --yes skills add https://github.com/1624899/ai-ppt-maker/tree/main/skills/ai-ppt-maker --agent codex --global --copy --yes

# Antigravity
npx --yes skills add https://github.com/1624899/ai-ppt-maker/tree/main/skills/ai-ppt-maker --agent antigravity --global --copy --yes
```

For a project-only install, run the command in your project root without `--global`. Both agents read [project skills](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) from `.agents/skills/`.

### 2. Check your Python environment

Activate a dedicated Python 3.10+ environment. From the installed `ai-ppt-maker` folder containing `SKILL.md`, install the [dependencies](skills/ai-ppt-maker/requirements.txt) and check your local setup.

```bash
python -m pip install -r requirements.txt
python scripts/deck_cli.py doctor
```

For visual checks on Windows, use PowerPoint or WPS Presentation with a passing render check.

### 3. Make your first slide

- **Codex** — Attach a screenshot and type `Use $ai-ppt-maker to recreate this as one editable slide.`
- **Antigravity** — Invoke [`/ai-ppt-maker`](https://antigravity.google/docs/skills/#invoking-skills-in-the-antigravity-app), attach your material and specify the slide count.

> The author recommends GPT-6.2 Sol in Codex and Gemini 4 Neon in Antigravity. Each client uses its default image generator.

<a id="gallery"></a>

## Before and after

### Rebuild a slide from a screenshot

The source is on the left. The right side shows the exported PPTX rendered in WPS. The dark sidebar and medical illustrations stay in place while the text, cards, timeline and arrows can be edited individually.

<p align="center">
  <img src="docs/readme-assets/skill-research-source.png" alt="Research overview, source" width="49%">
  <img src="docs/readme-assets/skill-research-result.png" alt="Research overview in WPS" width="49%">
</p>

<p align="center">
  <img src="docs/readme-assets/skill-timeline-source.png" alt="Study timeline, source" width="49%">
  <img src="docs/readme-assets/skill-timeline-result.png" alt="Study timeline in WPS" width="49%">
</p>

<details>
<summary><strong>More examples · Style matching, layouts, photos and editable charts</strong></summary>

### Adapt a design to new content

The agent kept the blue and white palette and three-dimensional details of a reference slide. It replaced the circular layout with a side-by-side comparison of time and usage.

![Two-column comparison rendered in WPS](docs/readme-assets/skill-efficiency.png)

### Four layouts in one deck

A wave motif connects the cover, case study, chart and three-step process.

<p align="center">
  <img src="docs/readme-assets/skill-blue-1.png" alt="Cover" width="49%">
  <img src="docs/readme-assets/skill-blue-3.png" alt="Case study" width="49%">
</p>

<p align="center">
  <img src="docs/readme-assets/skill-blue-4.png" alt="Column chart" width="49%">
  <img src="docs/readme-assets/skill-blue-6.png" alt="Three-step workflow" width="49%">
</p>

### Switch to an editorial style

A new reference gives the same product a warm palette, serif typography and a staggered photo layout. The WPS screenshot linked above shows the editable objects in this slide.

![Editorial layout with two photos](docs/readme-assets/skill-editorial.png)

### Edit the underlying data

In this energy planning example, you can move individual nodes and arrows. Edit the embedded Excel sheets to update all four charts. The sample values approximate trends in the original images.

<p align="center">
  <img src="docs/readme-assets/skill-energy-1.png" alt="Energy system and load curve" width="49%">
  <img src="docs/readme-assets/skill-energy-2.png" alt="Forecast intervals and stacked area chart" width="49%">
</p>

</details>

<a id="web"></a>

## Web workspace

The optional web app combines task management, agent chat and PPT Studio. It needs Python 3.10+, Node.js 20.19+ on the 20.x line or 22.12+, and OpenAI-compatible chat and image generation endpoints.

![Task center, agent chat and PPT Studio](docs/readme-assets/system-interface.png)

### 1. Clone the repository

```bash
git clone https://github.com/1624899/ai-ppt-maker.git
cd ai-ppt-maker
```

### 2. Install backend dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Build the frontend

```bash
cd web_ui
npm install
npm run build
cd ..
```

### 4. Start the server

```bash
python main.py
```

Open the [local workspace](http://127.0.0.1:7860). Enter endpoints and API keys under Model Configuration (模型配置), or set environment variables using [.env.example](.env.example). Keep your local `.env` out of version control.

<details>
<summary><strong>Create a task from text or existing slides</strong></summary>

Choose Create Task (创建任务). For text, enter your brief, page count, canvas and output mode. Optionally add style references. You can preview and remove individual uploads.

To import existing slides, choose 从已有原稿图继续. Add one full-slide image per page in presentation order.

| Setting | Effect |
| --- | --- |
| Canvas | Sets the target size for all imported slides. |
| Fit | Stretch fills the canvas, contain preserves the full image with padding, and cover crops the edges if needed. |
| Image quality | Affects processing time and element quality. |
| Register only | Stops after importing. Resume later to create editable elements. |

</details>

<a id="dev"></a>

## Developer guide

[Architecture](docs/architecture.md) · [Runbook](docs/runbook.md) · [Windows packaging](docs/desktop-packaging.md) (Chinese)

<details>
<summary><strong>How the web app builds a deck</strong></summary>

The planner extracts dates, numbers and numbered items from the brief, then proposes a style guide and per-slide layouts. The design rules encourage at least three layout families and avoid consecutive repeats. Prompt compression and generation concurrency are configurable.

The first image pass creates a complete slide with text. The second removes text so the exporter can isolate visual elements. Imported slides enter at the second pass. With built-in Lucide icons enabled, an extra model request locates generic icons on each page. Results can be reused on resume. Missing icons or invalid positions raise an error. Photos, logos and complex illustrations stay intact.

The exporter separates connected image regions and positions editable text over them. A second review compares the rendered slide against the reference to refine text position and style. The layered output pairs asset pages with editable text pages. Export a single page or the whole deck.

In PPT Studio, compare previews, mark regions or ask the agent to draft edits before applying them. You can regenerate a page, refine text or layout, restore earlier versions and resume interrupted tasks. Server-sent events deliver live progress.

</details>

<details>
<summary><strong>Architecture and repository layout</strong></summary>

```mermaid
flowchart TD
    A["Brief and optional style reference"] --> B["Plan slides"]
    B --> C["Render full slide"]
    C --> D["Create text-free elements"]
    R["Imported slide images"] --> D
    D --> E["Generate text layout"]
    E --> F["Render in PowerPoint"]
    F --> G["Compare with reference and refine"]
    G --> H["Export layered PPTX"]
```

| Path | Responsibility |
| --- | --- |
| `skills/ai-ppt-maker/` | Standalone agent skill, scripts and icon library |
| `main.py`, `ppt_system/web/` | Flask startup, API routes and services |
| `ppt_system/generation/` | Content planning, source checks and prompts |
| `ppt_system/image/` | Background removal and segmentation |
| `ppt_system/export/` | Layout scripts, rendering and PPTX assembly |
| `ppt_system/integrations/` | Chat and image providers |
| `ppt_system/jobs/`, `output/` | Task state, SQLite database and generated files |
| `web_ui/` | React 19, Vite 8, Framer Motion and Lucide React |
| `tests/`, `scripts/`, `tools/` | Tests, packaging and diagnostics |

The Python backend uses OpenCV and python-pptx, with optional PowerPoint COM rendering.

</details>

<details>
<summary><strong>Configuration and image sizes</strong></summary>

[config.json](config.json) provides shared defaults. Local settings in `config.local.json` override them. The web app stores model settings locally and writes keys to `.env`.

| Setting | Purpose | Default |
| --- | --- | --- |
| `default_pages` | Default slide count | `4` |
| `max_pages` | Maximum slides | `30` |
| `default_image_preset` | Image preset | `landscape_2k` |
| `stage1_concurrency` | Reference concurrency | `10` |
| `stage2_concurrency` | Element concurrency | `10` |
| `request_retry_count` | Retries | `4` |
| `enable_design_grammar` | Layout rules | `true` |
| `enable_page_evaluation` | Page evaluation | `true` |
| `prompt_compression_mode` | Prompt compression | `compressed` |

| Preset | Resolution | Ratio |
| --- | --- | --- |
| `square_1k` | 1024×1024 | 1:1 |
| `landscape_1k` | 1536×1024 | 3:2 |
| `landscape_2k` | 2048×1152 | 16:9 |
| `landscape_4k` | 3840×2160 | 16:9 |
| `portrait_1k` | 1024×1536 | 2:3 |
| `portrait_4k` | 2160×3840 | 9:16 |

</details>

<details>
<summary><strong>REST API and image import</strong></summary>

| Method | Path | Action |
| --- | --- | --- |
| `POST` | `/api/jobs` | Create task |
| `GET` | `/api/jobs/:id` | Read status |
| `GET` | `/api/jobs/:id/stream` | Stream progress |
| `POST` | `/api/jobs/:id/interrupt` | Interrupt |
| `POST` | `/api/jobs/:id/resume` | Resume |
| `POST` | `/api/jobs/:id/deliver` | Export again |
| `POST` | `/api/jobs/:id/operations` | Apply page operations |
| `POST` | `/api/jobs/:id/agent/draft` | Draft agent edits |
| `POST` | `/api/jobs/:id/image-edit-candidates` | Generate image edit candidates |

By default, `POST /api/jobs` starts planning from `content`, `page_count` and optional `style_images`. To start with existing images, submit PNG, JPEG or WebP files as `reference_images`.

```bash
curl -X POST http://127.0.0.1:7860/api/jobs \
  -F source_mode=external_reference \
  -F content="Convert designs to editable slides" \
  -F image_preset=landscape_2k \
  -F image_quality=medium \
  -F external_reference_resize_mode=contain \
  -F external_reference_create_only=false \
  -F reference_images=@page_01.png \
  -F reference_images=@page_02.png
```

Set `external_reference_create_only=true` to pause after registration. Continue from the workspace or call `/api/jobs/:id/resume`.

</details>

<details>
<summary><strong>Development, tests and Windows packaging</strong></summary>

Run the Vite development server with the backend running. Requests from `http://127.0.0.1:5173` are proxied to Flask.

```bash
cd web_ui
npm run dev
```

Run tests from the repository root, then check the frontend build.

```bash
python -m pytest -q
cd web_ui
npm run build
```

From the repository root, package the static frontend and PyInstaller backend on Windows.

```powershell
.\scripts\build_windows_desktop.ps1 -Clean
```

Source builds use the project directory. The packaged app stores settings, credentials, task data and output under `%APPDATA%\AI PPT Maker\`. The included `卸载 AI PPT Maker.cmd` guides removal of local data or program files.

</details>

<details>
<summary><strong>Maintenance tools</strong></summary>

| Script under `tools/` | Purpose |
| --- | --- |
| `inspect_layered_ppt.py` | Inspect layered slides |
| `render_preview_from_script.py` | Render previews from text scripts |
| `continue_from_reference_image.py` | Import existing slide images |
| `rerun_transparent_asset_split.py` | Repeat asset segmentation |
| `assemble_assets_only_ppt.py` | Assemble an assets-only deck |
| `assemble_preview_ppt_from_assets.py` | Preview assembled assets |
| `reconstruct_transparent_pages_from_assets.py` | Reconstruct transparent pages |

Convert a folder of images, register it for later, or resume an existing task.

```bash
python tools/continue_from_reference_image.py slides --resize-mode contain
python tools/continue_from_reference_image.py slides --create-only
python tools/continue_from_reference_image.py --resume-job <job_id>
```

</details>

## Contributing

[Open an issue](https://github.com/1624899/ai-ppt-maker/issues) with steps to reproduce a problem, or fork the repository, make your changes on a branch and submit a pull request.

<a id="support"></a>

## Buy me a coffee

Your support helps maintain the project, improve documentation and add examples. Feedback and bug reports are welcome too.

<p align="center">
  <img src="docs/readme-assets/wx-qrcode.jpg" alt="WeChat Pay QR code" width="220">
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="docs/readme-assets/zfb-qrcode.jpg" alt="Alipay QR code" width="220">
</p>

<p align="center">
  <strong>WeChat Pay</strong>
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <strong>Alipay</strong>
</p>

## License

The [MIT License](LICENSE) permits commercial use, modification, redistribution and sale. Retain the copyright and license notices. Third-party assets and dependencies keep their own licenses.
