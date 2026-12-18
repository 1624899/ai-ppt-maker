from __future__ import annotations

import os
from tempfile import TemporaryDirectory
from pathlib import Path
from typing import Any

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

from skill_core.assembly import assemble
from skill_core.audit import audit
from skill_core.layout import segments
from ppt_system.export.editable_charts import add_editable_chart
from ppt_system.export.ppt_calibration_renderer import render_pptx_slides_to_png
from ppt_system.export.reference_preview_export import export_reference_images_to_pptx
from ppt_system.export.text_style_runtime import DEFAULT_FONT_NAME, apply_run_font_family

from skill_core import DELIVERY_MODES
from skill_core.project import DEFAULT_SLIDE_WIDTH_INCH, normalize_hex_color, page_background, selected_pages


def _new_slide(presentation: Presentation, background_color: str):
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(background_color[1:])
    return slide


SHAPE_TYPES = {"rect": MSO_SHAPE.RECTANGLE, "round_rect": MSO_SHAPE.ROUNDED_RECTANGLE, "ellipse": MSO_SHAPE.OVAL}


def _add_native_shape(slide, spec: dict[str, Any], inches_per_pixel: float) -> None:
    def coord(key: str):
        return Inches(spec[key] * inches_per_pixel)

    slide.shapes.add_shape(SHAPE_TYPES[spec["type"]], coord("left"), coord("top"), coord("width"), coord("height"))


def _add_text_box(slide, box: dict[str, Any], canvas_width: int, canvas_height: int, slide_width: float, slide_height: float) -> None:
    left = Inches(float(box["left"]) / canvas_width * slide_width)
    top = Inches(float(box["top"]) / canvas_height * slide_height)
    width = Inches(float(box["width"]) / canvas_width * slide_width)
    height = Inches(float(box["height"]) / canvas_height * slide_height)
    shape = slide.shapes.add_textbox(left, top, width, height)
    shape.fill.background()
    shape.line.fill.background()
    frame = shape.text_frame
    frame.clear()
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.margin_left = Pt(0)
    frame.margin_right = Pt(0)
    frame.margin_top = Pt(0)
    frame.margin_bottom = Pt(0)
    frame.vertical_anchor = getattr(MSO_ANCHOR, str(box.get("valign", "TOP")).upper(), MSO_ANCHOR.TOP)
    font_size = float(box["font_size"])
    frame.word_wrap = False

    for line_index, line in enumerate(str(box["text"]).split("\n")):
        paragraph = frame.paragraphs[0] if line_index == 0 else frame.add_paragraph()
        paragraph.alignment = getattr(PP_ALIGN, str(box.get("align", "LEFT")).upper(), PP_ALIGN.LEFT)
        paragraph.space_before = Pt(0)
        paragraph.space_after = Pt(0)
        paragraph.line_spacing = 1.0
        for part, bold, color, _ in segments(line, box):
            run = paragraph.add_run()
            run.text = part
            run.font.size = Pt(font_size)
            run.font.bold = bold
            run.font.italic = bool(box.get("italic", False))
            run.font.color.rgb = RGBColor.from_string(normalize_hex_color(color)[1:])
            apply_run_font_family(run, str(box.get("font_name", DEFAULT_FONT_NAME)))


def build_presentation(
    project: dict[str, Any],
    work_dir: Path,
    output_path: Path | None,
    *,
    project_path: Path,
    mode: str = "overlay",
    page_numbers: list[int] | None = None,
) -> dict[str, Any]:
    if mode not in DELIVERY_MODES:
        raise ValueError("不支持的交付模式：" + mode)
    pages = selected_pages(project, page_numbers)
    canvas_width = int(project["canvas"]["width"])
    canvas_height = int(project["canvas"]["height"])
    slide_width = float(project.get("slide_width_inch", DEFAULT_SLIDE_WIDTH_INCH))
    slide_height = slide_width * canvas_height / canvas_width

    # 所有页面均须有可核对的整页原稿。
    for page in pages:
        page_no = int(page["page_no"])
        reference = work_dir / f"page_{page_no:02d}" / "reference.png"
        if not str(page.get("reference_image") or "").strip() or not reference.is_file():
            raise ValueError(f"第 {page_no} 页缺少原稿，请先取得整页原稿图，填写 reference_image 并运行 normalize。")
        try:
            with Image.open(reference) as image:
                if image.size != (canvas_width, canvas_height):
                    raise ValueError(f"第 {page_no} 页原稿尺寸与画布不符，请重新运行 normalize。")
                image.load()
        except OSError as exc:
            raise ValueError(f"第 {page_no} 页原稿无法读取，请检查原图并重新运行 normalize。") from exc

    if mode == "image_only":
        reference_pages = [
            {
                "page_no": int(page["page_no"]),
                "image": str((work_dir / f"page_{int(page['page_no']):02d}" / "reference.png").resolve()),
            }
            for page in pages
        ]
        result = export_reference_images_to_pptx(
            reference_pages,
            work_dir,
            output_path,
            image_width=canvas_width,
            image_height=canvas_height,
            slide_width_inch=slide_width,
        )
        return {"output_pptx": str(Path(result["pptx_path"]).resolve()), "logical_pages": len(pages), "slides": len(pages), "mode": mode}

    # 基础对象一次创建。第二阶段恢复手工规划的层级及几何样式。
    presentation = Presentation()
    presentation.slide_width = round(slide_width * 914400)
    presentation.slide_height = round(slide_height * 914400)
    plans = []
    for page in pages:
        background = page_background(project, page)
        visual = _new_slide(presentation, background)
        content = _new_slide(presentation, background) if mode == "separate_slides" else visual
        for item in page.get("native_shapes", []):
            _add_native_shape(visual, item, slide_width / canvas_width)
        for chart in page.get("charts", []):
            add_editable_chart(content, chart, *(Inches(chart[k] * slide_width / canvas_width)
                                                 for k in ("left", "top", "width", "height")))
        for box in page.get("text_boxes", []):
            _add_text_box(content, box, canvas_width, canvas_height, slide_width, slide_height)
        plans.append((page, visual, content))

    vectors = {}
    for page, visual, content in plans:
        assemble(page, visual, content, presentation.slide_width / canvas_width, project_path.parent, vectors)

    # 从实际序列化结果复核，只有通过的同一份字节可以替换交付文件。
    folder = output_path.parent if output_path else work_dir
    folder.mkdir(parents=True, exist_ok=True)
    if output_path and output_path.suffix.lower() != ".pptx":
        raise ValueError("导出文件必须为 .pptx。")
    with TemporaryDirectory(dir=folder) as temp:
        staged = Path(temp) / "assembled.pptx"
        presentation.save(staged)
        checks = audit(staged, project, pages, work_dir, mode)
        if output_path:
            os.replace(staged, output_path)
    return {"output_pptx": str(output_path.resolve()) if output_path else None,
            "logical_pages": len(pages), "slides": len(presentation.slides), "mode": mode, "checks": checks}


def render_delivery_previews(
    pptx_path: Path,
    output_dir: Path,
    *,
    slide_numbers: list[int] | None = None,
) -> dict[str, Any]:
    if os.name != "nt":
        raise RuntimeError("PowerPoint 真实渲染需要 Windows 与本机 PowerPoint。")
    if not pptx_path.is_file():
        raise FileNotFoundError(f"交付文件不存在：{pptx_path}")
    slide_count = len(Presentation(pptx_path).slides)
    numbers = sorted(set(slide_numbers)) if slide_numbers is not None else list(range(1, slide_count + 1))
    if not numbers or numbers[0] < 1 or numbers[-1] > slide_count:
        raise ValueError(f"预览页码必须在交付文件的实际页码范围内（共 {slide_count} 页）。")
    previews = render_pptx_slides_to_png(pptx_path, output_dir, numbers)
    return {
        "input_pptx": str(pptx_path.resolve()),
        "slide_count": slide_count,
        "pages": [
            {"slide_no": number, "preview_png": str(path.resolve())}
            for number, path in zip(numbers, previews)
        ],
    }
