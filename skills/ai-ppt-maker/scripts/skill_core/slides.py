from __future__ import annotations

import json
import os
from functools import partial
from pathlib import Path
from typing import Any

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

from asset_assembly import add_assets_to_slide
from ppt_system.export.editable_charts import add_editable_chart
from ppt_system.export.export_artifact_policy import save_final_presentation_atomically
from ppt_system.export.ppt_calibration_renderer import render_pptx_slides_to_png
from ppt_system.export.reference_preview_export import export_reference_images_to_pptx
from ppt_system.export.text_style_runtime import DEFAULT_FONT_NAME, apply_run_font_family, should_wrap_text

from skill_core import DELIVERY_MODES
from skill_core.project import DEFAULT_SLIDE_WIDTH_INCH, DEFAULT_TEXT_COLOR, normalize_hex_color, page_background, selected_pages


def _new_slide(presentation: Presentation, background_color: str):
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(background_color[1:])
    return slide


def _add_assets(slide, manifest_path: Path, slide_width: float, slide_height: float, shapes: list[dict[str, Any]]) -> int:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"元素清单不存在：{manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = [asset["file"] for asset in manifest.get("assets", [])]
    for asset in manifest.get("assets", []):
        if not (manifest_path.parent / str(asset.get("file", ""))).is_file():
            raise FileNotFoundError(f"元素文件不存在：{asset.get('file')}")
    replacements = {}
    for spec in shapes:
        selected = spec["asset_files"]
        for filename in selected:
            if filename not in files:
                raise ValueError(f"原生形状引用了不存在的切分素材：{filename}")
            if filename in replacements:
                raise ValueError(f"切分素材被重复替换：{filename}")
            replacements[filename] = None
        # 框体可能由多个切分素材组成，按其最早的图层位置绘制一次。
        first = min(selected, key=files.index)
        replacements[first] = partial(_add_native_shape, slide, spec, slide_width / manifest["image_width"])
    return add_assets_to_slide(slide, manifest_path, slide_width, slide_height, replacements=replacements)


SHAPE_TYPES = {"rect": MSO_SHAPE.RECTANGLE, "round_rect": MSO_SHAPE.ROUNDED_RECTANGLE, "ellipse": MSO_SHAPE.OVAL}


def _add_native_shape(slide, spec: dict[str, Any], inches_per_pixel: float) -> None:
    def coord(key: str):
        return Inches(spec[key] * inches_per_pixel)

    left, top = coord("left"), coord("top")
    if spec["type"] == "line":
        shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, left, top, coord("end_x"), coord("end_y"))
    else:
        shape = slide.shapes.add_shape(SHAPE_TYPES[spec["type"]], left, top, coord("width"), coord("height"))
        if spec.get("fill"):
            shape.fill.solid()
            shape.fill.fore_color.rgb = RGBColor.from_string(normalize_hex_color(spec["fill"])[1:])
        else:
            shape.fill.background()
    shape.shadow.inherit = False
    if spec.get("stroke"):
        shape.line.color.rgb = RGBColor.from_string(normalize_hex_color(spec["stroke"])[1:])
        shape.line.width = Pt(spec.get("stroke_pt", 1))
    else:
        shape.line.fill.background()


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
    frame.word_wrap = should_wrap_text(box["text"], width.pt, height.pt, font_size)
    text_color = normalize_hex_color(box.get("color") or DEFAULT_TEXT_COLOR)

    for line_index, line in enumerate(str(box["text"]).split("\n")):
        paragraph = frame.paragraphs[0] if line_index == 0 else frame.add_paragraph()
        paragraph.alignment = getattr(PP_ALIGN, str(box.get("align", "LEFT")).upper(), PP_ALIGN.LEFT)
        paragraph.space_before = Pt(0)
        paragraph.space_after = Pt(0)
        paragraph.line_spacing = 1.0
        run = paragraph.add_run()
        run.text = line
        run.font.size = Pt(font_size)
        run.font.bold = bool(box.get("bold", False))
        run.font.italic = bool(box.get("italic", False))
        run.font.color.rgb = RGBColor.from_string(text_color[1:])
        apply_run_font_family(run, str(box.get("font_name", DEFAULT_FONT_NAME)))


def build_presentation(
    project: dict[str, Any],
    work_dir: Path,
    output_path: Path,
    *,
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

    presentation = Presentation()
    presentation.slide_width = Inches(slide_width)
    presentation.slide_height = Inches(slide_height)
    for page in pages:
        page_no = int(page["page_no"])
        manifest_path = work_dir / f"page_{page_no:02d}" / "assets" / "assets.json"
        background = page_background(project, page)
        asset_slide = _new_slide(presentation, background)
        charts = page.get("charts", [])
        shapes = page.get("native_shapes", [])
        if not page.get("elements_image"):
            raise ValueError(f"第 {page_no} 页缺少完整元素图，请生成元素图并运行 prepare。")
        _add_assets(asset_slide, manifest_path, slide_width, slide_height, shapes)
        if mode == "separate_slides":
            text_slide = _new_slide(presentation, background)
        else:
            text_slide = asset_slide
        for chart in charts:
            add_editable_chart(
                text_slide,
                chart,
                Inches(chart["left"] / canvas_width * slide_width),
                Inches(chart["top"] / canvas_height * slide_height),
                Inches(chart["width"] / canvas_width * slide_width),
                Inches(chart["height"] / canvas_height * slide_height),
            )
        for box in page.get("text_boxes", []):
            _add_text_box(text_slide, box, canvas_width, canvas_height, slide_width, slide_height)

    saved = save_final_presentation_atomically(presentation, output_path)
    return {
        "output_pptx": str(saved.resolve()),
        "logical_pages": len(pages),
        "slides": len(presentation.slides),
        "mode": mode,
    }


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
