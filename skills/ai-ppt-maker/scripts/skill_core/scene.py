"""验证每页的对象清单。显式报出遗漏、重复与旧切片输入。"""
from math import isfinite

from skill_core.project import _check_region_bounds, normalize_hex_color


def number(value):
    return type(value) in (int, float) and isfinite(value)


def check_scene(page, width, height):
    scene = page.get("scene")
    if not isinstance(scene, list) or not scene:
        raise ValueError("需要按原稿建立 scene 对象清单，禁止整页切片替换。")
    pending = {kind: set(range(len(page.get(field, [])))) for kind, field in
               (("form", "native_shapes"), ("text", "text_boxes"), ("chart", "charts"))}
    seen = set()
    last = None
    for item in scene:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip():
            raise ValueError("每个对象需要名称。")
        group = item.get("group")
        if not isinstance(group, str) or not group.strip():
            raise ValueError(f"{item['name']} 缺少业务组名。")
        if group != last and group in seen:
            raise ValueError(f"同一组合必须连续排列，请调整 {group} 的层序。")
        last = group
        seen.add(group)
        kind = item.get("kind")
        if kind in pending:
            idx = item.get("idx")
            if type(idx) is not int or idx not in pending[kind]:
                raise ValueError(f"{kind} 索引重复或越界：{idx}")
            pending[kind].remove(idx)
        if kind == "text":
            if not number(item.get("step")) or item["step"] <= 0:
                raise ValueError("文字需要正行距 step。")
            continue
        if kind == "chart":
            continue
        if kind == "picture":
            x, y, w, h = (item.get(k) for k in ("x", "y", "w", "h"))
            error = _check_region_bounds(dict(left=x, top=y, width=w, height=h), width, height)
            if error or not isinstance(item.get("src"), str) or not item["src"].strip():
                raise ValueError("图片需要有效路径和画布内的正尺寸。")
            if w >= width and h >= height:
                raise ValueError("可编辑页禁止整页位图覆盖，请裁取局部素材。")
            for key in ("radius", "soft"):
                value = item.get(key, 0)
                if not number(value) or not 0 <= value <= min(w, h)/2:
                    raise ValueError(f"无效的图片效果尺寸 {key}。")
            continue
        if kind == "form":
            geom = page["native_shapes"][item["idx"]]
            if not isinstance(geom, dict) or geom.get("type") not in ("ellipse", "rect", "round_rect"):
                raise ValueError("基础形状类型无效。")
            if set(geom) != {"type", "left", "top", "width", "height"}:
                raise ValueError("native_shapes 只记录几何，样式请写入 scene；不接受旧切片绑定。")
            error = _check_region_bounds(geom, width, height)
            if error:
                raise ValueError(error)
            if geom["type"] == "round_rect":
                r = item.get("r")
                if not number(r) or not 0 < r <= min(geom["width"], geom["height"])/2:
                    raise ValueError("圆角半径超出形状。")
        elif kind == "path":
            points = item.get("points")
            if not isinstance(points, list) or len(points) < 2:
                raise ValueError("路径至少需要两个点。")
            for i, point in enumerate(points):
                if not isinstance(point, list) or len(point) not in ((2, 6) if i else (2,)):
                    raise ValueError("路径从坐标对开始，后续使用坐标对或三次贝塞尔曲线的六个坐标。")
                if any(not number(v) or not 0 <= v <= (width, height)[j%2] for j, v in enumerate(point)):
                    raise ValueError("路径坐标超出画布。")
            if item.get("fill") and not item.get("closed"):
                raise ValueError("有填充的路径必须闭合。")
        else:
            raise ValueError(f"不支持的对象类型 {kind}。")
        fill = item.get("fill")
        stroke = item.get("stroke")
        if not fill and not stroke:
            raise ValueError("图形需要填充或描边。")
        if isinstance(fill, list) and len(fill) < 2:
            raise ValueError("渐变至少需要两个颜色。")
        for color in (fill if isinstance(fill, list) else [fill]) + [stroke]:
            if color is not None:
                normalize_hex_color(color)
        if not number(item.get("angle", 90)) or not number(item.get("lw", 1.6)) or item.get("lw", 1.6) <= 0:
            raise ValueError("渐变角度或描边宽度无效。")
        shadow = item.get("shadow", False)
        if isinstance(shadow, dict):
            normalize_hex_color(shadow.get("color", "145BB3"))
            for key in ("opacity", "blur", "distance"):
                v = shadow.get(key, 0)
                if not number(v) or v < 0 or (key == "opacity" and v > 1):
                    raise ValueError(f"阴影参数无效：{key}")
        elif not isinstance(shadow, bool):
            raise ValueError("阴影必须是布尔值或参数对象。")
    if any(pending.values()):
        raise ValueError(f"清单遗漏对象：{pending}")
