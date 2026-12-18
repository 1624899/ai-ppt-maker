"""把底稿对象按业务组重排，补入原生路径、效果和独立素材。"""
from hashlib import sha256
from itertools import groupby
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

from skill_core.project import normalize_hex_color


def sub(parent, tag, **attrs):
    el = OxmlElement("a:" + tag)
    for k, v in attrs.items():
        el.set(k, str(v))
    parent.append(el)
    return el


def decorate(shape, spec, scale):
    props = shape._element.spPr
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)
    for child in list(props):
        if etree.QName(child).localname not in ("xfrm", "prstGeom", "custGeom"):
            props.remove(child)
    if spec.get("r") and spec["r"] != "o":
        av = props.find(".//" + qn("a:avLst"))
        av.clear()
        radius = round(spec["r"] * 100000 * scale / min(shape.width, shape.height))
        sub(av, "gd", name="adj", fmla=f"val {radius}")
    fill = spec.get("fill")
    if not fill:
        sub(props, "noFill")
    elif isinstance(fill, str):
        sub(sub(props, "solidFill"), "srgbClr", val=normalize_hex_color(fill)[1:])
    else:
        grad = sub(props, "gradFill", rotWithShape=1)
        stops = sub(grad, "gsLst")
        for i, color in enumerate(fill):
            stop = sub(stops, "gs", pos=round(i*100000/(len(fill)-1)))
            sub(stop, "srgbClr", val=normalize_hex_color(color)[1:])
        sub(grad, "lin", ang=round(spec.get("angle", 90)*60000) % 21600000, scaled=0)
    stroke = spec.get("stroke")
    line = sub(props, "ln", w=round(spec.get("lw", 1.6)*scale) if stroke else 0, cap="rnd")
    if stroke:
        sub(sub(line, "solidFill"), "srgbClr", val=normalize_hex_color(stroke)[1:])
    else:
        sub(line, "noFill")
    sub(line, "round")
    effects = sub(props, "effectLst")
    if spec.get("shadow"):
        shadow = spec["shadow"] if isinstance(spec["shadow"], dict) else {}
        shade = sub(effects, "outerShdw", blurRad=round(scale*shadow.get("blur", 13)),
                    dist=round(scale*shadow.get("distance", 4)), dir=5400000, algn="ctr", rotWithShape=0)
        rgb = normalize_hex_color(shadow.get("color", "145BB3"))[1:]
        sub(sub(shade, "srgbClr", val=rgb), "alpha", val=round(shadow.get("opacity", .185)*100000))


def freeform(slide, spec, scale):
    points = spec["points"]
    xs = [x for point in points for x in point[::2]]
    ys = [y for point in points for y in point[1::2]]
    x, y = min(xs), min(ys)
    w, h = max(1, round((max(xs)-x)*scale)), max(1, round((max(ys)-y)*scale))
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, round(x*scale), round(y*scale), w, h)
    props = shape._element.spPr
    props.remove(props.prstGeom)
    geom = sub(props, "custGeom")
    for tag in ("avLst", "gdLst", "ahLst", "cxnLst"):
        sub(geom, tag)
    sub(geom, "rect", l="l", t="t", r="r", b="b")
    path = sub(sub(geom, "pathLst"), "path", w=w, h=h)
    for i, point in enumerate(points):
        step = sub(path, "moveTo" if i == 0 else "lnTo" if len(point) == 2 else "cubicBezTo")
        for px, py in zip(point[::2], point[1::2]):
            sub(step, "pt", x=round((px-x)*scale), y=round((py-y)*scale))
    if spec.get("closed"):
        sub(path, "close")
    return shape


def picture(slide, spec, scale, folder, vectors):
    stem = folder / spec["src"]
    raster = Path(str(stem) + ".png")
    with Image.open(raster) as im:
        im.verify()
    shape = slide.shapes.add_picture(str(raster), *(round(spec[k]*scale) for k in ("x", "y", "w", "h")))
    props = shape._element.spPr
    if spec.get("circle"):
        props.prstGeom.set("prst", "ellipse")
    elif spec.get("radius"):
        props.prstGeom.set("prst", "roundRect")
        adj = round(spec["radius"] * 100000 / min(spec["w"], spec["h"]))
        sub(props.prstGeom.find(qn("a:avLst")), "gd", name="adj", fmla=f"val {adj}")
    if spec.get("soft"):
        sub(sub(props, "effectLst"), "softEdge", rad=round(spec["soft"]*scale))
    if spec.get("svg"):
        blob = Path(str(stem) + ".svg").read_bytes()
        root = etree.fromstring(blob, parser=etree.XMLParser(resolve_entities=False, no_network=True))
        if root.tag != "{http://www.w3.org/2000/svg}svg" or root.xpath(
                "//*[local-name()='script' or local-name()='foreignObject'] | //@*[local-name()='href' and not(starts-with(.,'#'))]"):
            raise ValueError(f"只允许内嵌静态矢量图标：{stem}")
        package = slide.part.package
        key = sha256(blob).hexdigest()
        if key not in vectors:
            vectors[key] = Part(package.next_partname("/ppt/media/icon%d.svg"), "image/svg+xml", package, blob)
        rid = slide.part.relate_to(vectors[key], RT.IMAGE)
        blip = shape._element.find(".//" + qn("a:blip"))
        ext = sub(sub(blip, "extLst"), "ext", uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}")
        ns = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
        vector = etree.SubElement(ext, "{" + ns + "}svgBlip", nsmap={"asvg": ns})
        vector.set(qn("r:embed"), rid)
    return shape


def assemble(page, visual, content, scale, folder, vectors):
    base = {
        "form": [s for s in visual.shapes if s.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE],
        "text": [s for s in content.shapes if s.shape_type == MSO_SHAPE_TYPE.TEXT_BOX],
        "chart": [s for s in content.shapes if s.has_chart],
    }
    layers = {id(visual): (visual, []), id(content): (content, [])}
    for spec in page["scene"]:
        kind = spec["kind"]
        slide = content if kind in ("chart", "text") else visual
        if kind == "picture":
            shape = picture(slide, spec, scale, folder, vectors)
        elif kind == "path":
            shape = freeform(slide, spec, scale)
        else:
            shape = base[kind][spec["idx"]]
        if kind in ("form", "path"):
            decorate(shape, spec, scale)
        if kind == "text":
            paragraphs = shape.text_frame.paragraphs
            for paragraph in paragraphs:
                if len(paragraphs) > 1:
                    paragraph.line_spacing = Pt(spec["step"] * scale / 12700)
                for run in paragraph.runs:
                    props = run._r.get_or_add_rPr()
                    props.set("lang", "zh-CN")
                    props.set("altLang", "en-US")
        shape.name = spec["name"]
        layers[id(slide)][1].append((spec["group"], shape))

    # 所有对象创建后才编组，避免图形编号重用。
    for slide, pairs in layers.values():
        if len(pairs) != len(slide.shapes):
            raise ValueError("对象清单与页面对象数量不符。")
        for name, items in groupby(pairs, key=lambda item: item[0]):
            members = [shape for _, shape in items]
            if len(members) == 1:
                tree = slide.shapes._spTree
                tree.remove(members[0]._element)
                tree.insert_element_before(members[0]._element, "p:extLst")
            else:
                slide.shapes.add_group_shape(members).name = name
