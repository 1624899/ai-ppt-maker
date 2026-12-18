"""回读待交付字节，核对关系、实际字宽与组合，再生成静态检查图。"""
from io import BytesIO
import posixpath
from zipfile import ZipFile

from lxml import etree
import numpy as np
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as T
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

from skill_core.layout import typeface, width_em, segments
from skill_core.project import page_background
from skill_core.proof import shape
from skill_core.text_quality import check_contrast


def verify_package(path):
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("演示文稿压缩包损坏。")
        names = set(archive.namelist())
        for name in names:
            if name.endswith(".rels"):
                folder = posixpath.dirname(posixpath.dirname(name))
                for rel in etree.fromstring(archive.read(name)):
                    target = posixpath.normpath(posixpath.join(folder, rel.get("Target"))).lstrip("/")
                    if rel.get("TargetMode") == "External" or target not in names:
                        raise ValueError(f"未嵌入的文件引用：{target}")


def descend(shapes):
    for sh in shapes:
        if sh.shape_type == T.GROUP:
            xf = sh._element.grpSpPr.xfrm
            if (xf.off.x, xf.off.y, xf.ext.cx, xf.ext.cy) != (xf.chOff.x, xf.chOff.y, xf.chExt.cx, xf.chExt.cy):
                raise ValueError(f"编组改变了原有坐标：{sh.name}")
            yield from descend(sh.shapes)
        else:
            yield sh


def paint_text(im, sh, box, sc, occupied, warnings):
    x, y, w, h = [v*sc for v in (sh.left, sh.top, sh.width, sh.height)]
    if sh.text != box["text"] or sh.text_frame.word_wrap:
        raise ValueError(f"文字发生变化或触发自动换行：{sh.name}")
    paras = sh.text_frame.paragraphs
    for i, para in enumerate(paras):
        size = para.runs[0].font.size * sc
        parts = []
        for run, (_, _, _, file) in zip(para.runs, segments(para.text, box), strict=True):
            font = run.font
            span = width_em(run.text, font.name, bool(font.bold), file) * size
            parts.append((run, span, file))
        width = sum(part[1] for part in parts)
        step = para.line_spacing * sc if len(paras) > 1 else 0
        total_h = (len(paras)-1)*step + size
        if width > w+.05 or total_h > h+.05:
            raise ValueError(f"文字超框，请核对字号、行距和断行：{run.text}")
        ax = {PP_ALIGN.LEFT: 0, PP_ALIGN.CENTER: .5, PP_ALIGN.RIGHT: 1}[para.alignment]
        ay = {MSO_ANCHOR.TOP: 0, MSO_ANCHOR.MIDDLE: .5, MSO_ANCHOR.BOTTOM: 1}[sh.text_frame.vertical_anchor]
        left, top = x + ax*(w-width), y + ay*(h-total_h) + i*step
        right, bottom = left + width, top + size
        for l, t, r, b, text in occupied:
            if min(r,right)-max(l,left) >= 1 and min(b,bottom)-max(t,top) >= 1:
                raise ValueError(f"文字相撞：{text} / {run.text}")
        occupied.append((left, top, right, bottom, run.text))
        for run, span, file in parts:
            font = run.font
            sample = im.crop((int(left), int(top), int(left+span), int(bottom)))
            if sample.width and sample.height:
                contrast = check_contrast(dict(box, color=str(font.color.rgb), bold=font.bold), np.asarray(sample))
                if contrast:
                    warnings.append({"code": "text_low_contrast", "name": sh.name, **contrast})
            face = typeface(font.name, bool(font.bold), file, max(1, round(size*4)))
            # 分数像素字号先高分辨率排印，避免长行取整后在相邻颜色段产生缝隙。
            sw, sh_px = max(1, round(span+4)), max(1, round(size*1.8))
            glyphs = Image.new("L", (sw*4, sh_px*4))
            ImageDraw.Draw(glyphs).text((sw*2, sh_px*2), run.text, 255, font=face, anchor="mm")
            mask = glyphs.resize((sw, sh_px), Image.Resampling.LANCZOS)
            im.paste(tuple(font.color.rgb), (round(left-2), round((top+bottom-sh_px)/2)), mask)
            left += span


def audit(path, project, pages, work_dir, mode):
    verify_package(path)
    ppt = Presentation(path)
    width, height = (int(project["canvas"][k]) for k in ("width", "height"))
    sc = width / ppt.slide_width
    split = mode == "separate_slides"
    if len(ppt.slides) != len(pages)*(2 if split else 1) or abs(ppt.slide_height*sc-height) > .01:
        raise ValueError("页数或画幅不匹配。")
    results = []
    for i, slide in enumerate(ppt.slides):
        page = pages[i//2 if split else i]
        ids = [el.get("id") for el in slide._element.iter(qn("p:cNvPr"))]
        if len(ids) != len(set(ids)):
            raise ValueError("对象编号重复。")
        items = [s for s in page["scene"] if not split or (s["kind"] in ("text", "chart")) == bool(i%2)]
        im = Image.new("RGB", (width, height), page_background(project, page))
        occupied, warnings = [], []
        shapes = list(descend(slide.shapes))
        if len(items) != len(shapes):
            raise ValueError("成品存在缺失或冗余对象。")
        for sh, item in zip(shapes, items):
            x, y, w, h = [round(v*sc) for v in (sh.left, sh.top, sh.width, sh.height)]
            if sh.name != item["name"] or x < 0 or y < 0 or x+w > width+1 or y+h > height+1:
                raise ValueError(f"层序错误或对象越界：{sh.name}")
            w, h = max(1,w), max(1,h)
            if sh.shape_type == T.TEXT_BOX:
                paint_text(im, sh, page["text_boxes"][item["idx"]], sc, occupied, warnings)
            elif sh.shape_type == T.PICTURE:
                img = Image.open(BytesIO(sh.image.blob)).convert("RGBA").resize((w,h), Image.Resampling.LANCZOS)
                if item.get("circle") or item.get("radius"):
                    mask = Image.new("L",(w,h))
                    radius = min(w,h)/2 if item.get("circle") else item["radius"]
                    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1), radius, 255)
                    img.putalpha(Image.composite(img.getchannel("A"), Image.new("L", (w,h)), mask))
                im.paste(img,(x,y),img)
            elif sh.has_chart:
                if not sh.chart.part.chart_workbook.xlsx_part:
                    raise ValueError("图表未嵌入工作簿。")
                warnings.append({"code": "chart_needs_native_preview", "name": sh.name})
                ImageDraw.Draw(im).rectangle((x,y,x+w,y+h), outline="#888888")
            else:
                shape(im, sh, x, y, w, h, sc)
        suffix = ("text" if i%2 else "assets") if split else "overlay"
        proof = work_dir / f"page_{page['page_no']:02d}" / f"proof-{suffix}.png"
        im.save(proof)
        results.append(dict(page_no=page["page_no"], objects=len(items), proof=str(proof.resolve()), warnings=warnings))
    return results
