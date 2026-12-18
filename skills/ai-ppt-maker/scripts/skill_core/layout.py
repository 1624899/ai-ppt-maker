"""按归一化原稿的像素坐标规划对象。生成阶段和复核阶段使用同一套字体度量。"""
from functools import lru_cache
from pathlib import Path
import os
import re
from PIL import ImageFont

from skill_core.project import DEFAULT_SLIDE_WIDTH_INCH


@lru_cache(maxsize=64)
def typeface(family, bold, file=None, size=400):
    if not file and family == "Microsoft YaHei":
        file = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / ("msyhbd.ttc" if bold else "msyh.ttc")
    if not file or not Path(file).is_file():
        raise ValueError(f"找不到 {family} 的{'粗体' if bold else '常规'}字体，请提供对应的 font_file 绝对路径。")
    font = ImageFont.truetype(str(file), size)
    actual, style = font.getname()
    if actual.casefold() != family.casefold() or bold != ("bold" in style.casefold()):
        raise ValueError(f"字体文件与声明不一致，实际为 {actual} {style}。")
    return font


def width_em(text, family, bold, file=None):
    font = typeface(family, bold, file)
    return font.getlength(text) / font.size


def segments(line, box):
    """保留完整段落，按原稿中的关键词切换字色和字重。"""
    emphasis = box.get("emphasis", {})
    parts = [line]
    if emphasis:
        pattern = "|".join(re.escape(word) for word in sorted(emphasis, key=len, reverse=True))
        parts = re.split("(" + pattern + ")", line)
    for part in parts:
        if not part and line:
            continue
        special = part in emphasis
        bold = special or bool(box.get("bold"))
        file = box.get("bold_file") if special and not box.get("bold") else box.get("font_file")
        yield part, bold, emphasis.get(part, box.get("color", "222222")), file


def line_width(line, box):
    return sum(width_em(part, box.get("font_name", "Microsoft YaHei"), bold, file)
               for part, bold, _, file in segments(line, box))


class Layout:
    """每页独立建模，图层按调用顺序由底至顶排列。"""

    def __init__(self, project, page):
        self.page = page
        self.pt = float(project.get("slide_width_inch", DEFAULT_SLIDE_WIDTH_INCH)) * 72 / project["canvas"]["width"]
        self.group = ""
        page.update(text_boxes=[], native_shapes=[], scene=[], charts=[])

    def add(self, kind, name, **values):
        self.page["scene"].append(dict(kind=kind, name=name, group=self.group, **values))

    def box(self, name, x, y, w, h, fill=None, *, radius=0, stroke=None, lw=1.6, angle=90, shadow=False):
        kind = "ellipse" if radius == "o" else ("round_rect" if radius else "rect")
        geom = dict(type=kind, left=x, top=y, width=w, height=h)
        self.add("form", name, idx=len(self.page["native_shapes"]), fill=fill, stroke=stroke,
                 r=radius, lw=lw, angle=angle, shadow=shadow)
        self.page["native_shapes"].append(geom)

    def path(self, name, points, *, fill=None, stroke=None, lw=2, closed=False, angle=90, shadow=False):
        self.add("path", name, points=points, fill=fill, stroke=stroke, lw=lw,
                 closed=closed, angle=angle, shadow=shadow)

    def picture(self, name, src, x, y, w, h, *, svg=False, circle=False, radius=0, soft=0):
        self.add("picture", name, src=str(src), x=x, y=y, w=w, h=h, svg=svg,
                 circle=circle, radius=radius, soft=soft)

    def text(self, text, x, cy, w, size, *, bold=False, color="222222", center=False,
             step=None, italic=False, family="Microsoft YaHei", font_file=None, emphasis=None, bold_file=None):
        lines = text.split("\n")
        style = dict(font_name=family, bold=bold, font_file=font_file, emphasis=emphasis or {}, bold_file=bold_file)
        longest = max(line_width(line, style) for line in lines)
        if longest <= 0 or w <= 2:
            raise ValueError("文字和可用行宽必须为正。")
        size = round(min(size, (w - 2) / longest), 2)
        step = step if step is not None else size * 1.29
        height = round((len(lines) - 1) * step + size * 1.25, 2)
        spec = dict(text=text, left=x, top=round(cy-height/2, 2), width=w, height=height,
                    font_size=round(size*self.pt, 2), font_name=family, bold=bold, italic=italic,
                    color=color, align="CENTER" if center else "LEFT", valign="MIDDLE")
        if font_file:
            spec["font_file"] = str(Path(font_file).resolve())
        if emphasis:
            spec["emphasis"] = emphasis
            if bold_file:
                spec["bold_file"] = str(Path(bold_file).resolve())
        self.add("text", text.replace("\n", "")[:20], idx=len(self.page["text_boxes"]), step=step)
        self.page["text_boxes"].append(spec)

    def chart(self, name, spec):
        charts = self.page.setdefault("charts", [])
        self.add("chart", name, idx=len(charts))
        charts.append(spec)
