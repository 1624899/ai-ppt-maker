# 逐区还原原稿

## 先看图再编排

在工作区保存原稿及转录原文。先对照全页划分层次，再放大查看容易读错的内容。以规范化后原图左上角为坐标原点，向右为 x，向下为 y。不同原稿分别量取位置、尺寸、间距和颜色。不同画幅共存时按选定统一画布等比放置，再测量规范化后的各页。文本、图形和图片共享坐标系。

每个区域先想清楚编辑动作。时间线的节点说明与时间组合，贯穿全线的路径单列。流程把每步图文和底板归组，箭头单列。对照内容保持左右或上下对应。照片页保留照片的主体和原有留白。数据页核实类别、单位、数值与来源，有真实数据再建立图表。仅复用组件的画法与间距规则，不能套用上一份稿件的固定版式。

## 建模脚本

在工作区编写一个 UTF-8 的 Python 脚本。使用当前 Skill 的 Python，运行 `python -X utf8 -B build.py <Skill根目录> project.json`。下例仅说明调用方法，尺寸与内容取自各自原稿。同一项目多页按页独立建模，每页只初始化一次 Layout。要重建已有页时先保存待用的旧数据，重新传入所有图表。

```python
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(sys.argv[1]) / "scripts"))
from skill_core.layout import Layout

path = Path(sys.argv[2])
project = json.loads(path.read_text(encoding="utf-8"))
page = project["pages"][0]
drawing = Layout(project, page)
drawing.group = "阶段说明"
drawing.box("说明背景", 60, 90, 520, 164, ["FFFFFF","EDF5FF"],
            radius=18, stroke="B9D4FC", lw=1.5, angle=70,
            shadow={"color":"153E70","blur":10,"distance":3,"opacity":0.12})
drawing.text("阶段目标", 90, 135, 450, 32, bold=True, color="0B3460", emphasis={"目标":"0067DC"})
drawing.text("说明第一行\n说明第二行", 90, 205, 455, 24, step=32)
drawing.group = "进度路径"
drawing.path("引导线", [(80,335),(200,335,350,280,540,280)],
             stroke="006DE7", lw=4)
drawing.path("箭头", [(540,269),(562,280),(540,291)], fill="006DE7", closed=True)
path.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
```

- `drawing.group` 填有业务含义的名称。对象按从底到顶的顺序创建。同一组对象必须相邻。只有一个对象时直接按对象名保留，多对象组整体可移动。
- `box(name,x,y,w,h,fill,radius=...,stroke=...,lw=...,angle=...,shadow=...)` 可画矩形、圆角框和椭圆。radius 使用像素，字符串 "o" 表示椭圆。填充可为单色、等距渐变颜色数组或空值。描边宽度以原稿像素计。阴影按图选择，不默认增加。
- `path(name,points,fill=...,stroke=...,lw=...,closed=...)` 首点和直线终点用坐标对，贝塞尔段用两个控制点和一个终点的六个坐标。需要填充时闭合。组合弧线、尖角和直线可还原复杂轮廓。对照原图判断是否需要先绘制宽衬线、再叠细主线。
- `text(text,x,cy,w,size,...)` 中 cy 是文本块垂直中心，size 为目标像素字号。测量真实字体并按可用宽度限制字号，按 step 固定多行行距。center 控制居中，bold、italic 控制字形。微软雅黑按本机字体文件测量，其他字体同时传 family 与对应字重的 font_file。检查最终字号是否偏小。先调整边界与语义断行，保留英数缩写、单位、专有名词和完整标点。标题和副标题样式不同可分框，不能拆散同一段的字词。
- `picture(name,src,x,y,w,h,svg=False,circle=False,radius=0,soft=0)` 的 src 是相对项目文件或绝对的无扩展名路径，必须有同名 PNG。图标按[图标步骤](icons.md)准备，svg=True。圆形头像先按原图裁成正方形。嵌入图内的专用标志可随图片保留，业务文字一律单独制作。
- 独立素材可用 sharp 按原稿坐标裁取。跨区背景被前景遮住时，明确局部范围和保留特征，传原图给生图工具重建此局部。移动前景后不应有旧字、旧边框或残留图标。保留原图与复核过的独立素材，重跑不要随机重新生成。
- `chart(name,spec)` 使用[项目格式](project-format.md)的图表对象。调用后自动登记，勿重复添加。数据图表不应压成位图。

同一段中不同字色与字重用 `emphasis={"原文关键词":"0050D8"}`。工具用实际粗体字宽排版并生成同一文本框内的多个文字段。自选字体可通过 bold_file 指定粗体文件。重点词应完整出现在单行中。

## 每页验收

对照原稿和检查图逐区核对正文、图形轮廓、层次、留白、阅读顺序、图标识别度。比较全页缩略图，再放大检查密集文字、细线、照片边缘与交叠位置。检查是否误将矢量轮廓做成图片、是否有重复文字、前景是否会露出残影。警告需逐一复核，保留原稿已有的特征时说明原因。检查图不模拟实际图表、字体替换和全部图片效果，需按主流程说明验证范围。
