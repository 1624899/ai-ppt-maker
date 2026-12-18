"""在独立工作目录校验可编辑成品与失败时的文件保护。"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as T

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from skill_core.layout import Layout


class EditableTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.output = self.folder / "result.pptx"
        self.plan = self.folder / "project.json"
        self.work = self.folder / "work"
        self.page = {"page_no": 1, "title": "方案", "reference_image": "ref.png"}
        self.project = {"source_mode": "external_reference", "canvas": {"width": 800, "height": 600},
                        "style_guide": {"style_name": "测试", "style_core": {}}, "pages": [self.page]}
        ref = Image.new("RGB", (800, 600), "#FFFDFA")
        draw = ImageDraw.Draw(ref)
        draw.rounded_rectangle((30, 40, 320, 140), 15, fill="#832921")
        draw.ellipse((400, 220, 500, 320), fill="#123456")
        ref.save(self.folder / "ref.png")
        ref.crop((400, 220, 500, 320)).save(self.folder / "sample.png")
        self.cli("normalize", "--work-dir", str(self.work))
        self.layout = Layout(self.project, self.page)
        self.layout.group = "项目名称"
        self.layout.box("标题底色", 30, 40, 290, 100, ["832921", "632120"], radius=15,
                        shadow=dict(color="612000", opacity=.15))
        self.layout.text("方案 2026", 50, 90, 250, 33, color="FFFFFF", emphasis={"2026":"FFEFBE"})
        self.layout.group = "内容区"
        self.layout.picture("局部素材", "sample", 400, 220, 100, 100, circle=True)
        self.layout.path("轨迹", [(70, 350), (300, 300, 350, 470, 610, 240)], stroke="832921")
        self.layout.text("中文与英文混排 ABC\n2026 年 12 月", 60, 460, 380, 25, step=38)

    def cli(self, cmd, *args, error=None):
        self.plan.write_text(json.dumps(self.project, ensure_ascii=False), encoding="utf8")
        result = subprocess.run([sys.executable, "-X", "utf8", "-B", str(SCRIPTS / "deck_cli.py"), cmd,
                                 "--project", str(self.plan), *args], capture_output=True, encoding="utf8")
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stdout + result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            return json.loads(result.stdout)

    def export(self, mode="overlay", error=None):
        return self.cli("export", "--work-dir", str(self.work), "--output", str(self.output),
                        "--mode", mode, error=error)

    def test_grouped_roundtrip(self):
        prompt = self.cli("prompts")["prompts"][0]
        self.assertNotIn("elements_prompt", prompt)
        self.assertIn("局部", prompt["local_asset_prompt"])
        checked = self.cli("validate", "--require-text-boxes", "--work-dir", str(self.work))
        self.assertTrue(checked["ok"])
        self.assertEqual(checked["warnings"], [])
        proof = self.cli("prepare", "--work-dir", str(self.work))["checks"][0]["proof"]
        self.assertFalse(self.output.exists())
        self.assertTrue(Path(proof).is_file())
        self.export()
        p = Presentation(self.output)
        self.assertEqual(len(p.slides), 1)
        self.assertAlmostEqual(p.slide_width / p.slide_height, 4/3, places=5)
        a, b = p.slides[0].shapes
        self.assertEqual(a.name, "项目名称")
        self.assertEqual(a.shapes[0].shape_type, T.AUTO_SHAPE)
        self.assertEqual(a.shapes[1].text, "方案 2026")
        first, second = a.shapes[1].text_frame.paragraphs[0].runs
        self.assertFalse(first.font.bold)
        self.assertTrue(second.font.bold)
        self.assertEqual(str(second.font.color.rgb), "FFEFBE")
        self.assertEqual(b.shapes[0].shape_type, T.PICTURE)
        self.assertEqual(b.shapes[1].shape_type, T.FREEFORM)
        self.assertEqual(b.shapes[2].text, "中文与英文混排 ABC\n2026 年 12 月")
        self.assertFalse(b.shapes[2].text_frame.word_wrap)
        with ZipFile(self.output) as z:
            xml = z.read("ppt/slides/slide1.xml")
            for tag in (b"gradFill", b"outerShdw", b"cubicBezTo"):
                self.assertIn(tag, xml)
            self.assertEqual(sum(k.startswith("ppt/media/") for k in z.namelist()), 1)
        self.export("separate_slides")
        slides = Presentation(self.output).slides
        self.assertEqual(len(slides), 2)
        self.assertEqual(slides[1].shapes[0].text, "方案 2026")
        self.export("image_only")
        self.assertEqual(Presentation(self.output).slides[0].shapes[0].shape_type, T.PICTURE)

    def test_native_only_portrait(self):
        self.project["canvas"] = {"width": 600, "height": 800}
        self.page["resize_mode"] = "contain"
        layout = Layout(self.project, self.page)
        layout.group = "纵向"
        layout.box("圆", 200, 100, 200, 200, "15652D", radius="o")
        layout.text("很长的年度标题需要量字后确定大小", 50, 460, 500, 64, center=True)
        self.cli("normalize", "--work-dir", str(self.work))
        self.export()
        slide = Presentation(self.output).slides[0]
        self.assertEqual(len(slide.shapes[0].shapes), 2)
        with ZipFile(self.output) as z:
            self.assertFalse(any(k.startswith("ppt/media/") for k in z.namelist()))

    def test_chart(self):
        layout = Layout(self.project, self.page)
        layout.group = "占比"
        layout.chart("构成", dict(type="pie", categories=["甲", "乙"], series=[dict(name="份额", values=[2,5])],
                                  left=20, top=20, width=760, height=560))
        self.export()
        sh = Presentation(self.output).slides[0].shapes[0]
        self.assertEqual(tuple(sh.chart.series[0].values), (2, 5))
        self.assertTrue(sh.chart.part.chart_workbook.xlsx_part)

    def test_prevent_flattening(self):
        self.page["elements_image"] = "ref.png"
        self.export(error="已停用")
        del self.page["elements_image"]
        self.page["scene"][2].update(x=0, y=0, w=800, h=600)
        self.export(error="整页位图")
        self.page["scene"] = []
        self.export(error="scene")
        self.assertFalse(self.output.exists())

    def test_bad_assets_or_overflow_keep_previous_delivery(self):
        self.export()
        original = self.output.read_bytes()
        self.page["scene"][2]["src"] = "absent"
        self.export(error="absent.png")
        self.page["scene"][2]["src"] = "sample"
        self.page["text_boxes"][0]["width"] = 15
        self.export(error="文字超框")
        self.page["text_boxes"][0]["width"] = 250
        self.page["text_boxes"][1]["top"] = 65
        self.export(error="文字相撞")
        self.assertEqual(self.output.read_bytes(), original)

    def test_reject_incomplete_layer_order(self):
        self.page["scene"][3]["points"] = [[1, 1], [900, 20]]
        self.export(error="超出画布")
        self.page["scene"].pop(3)
        self.page["scene"][-1]["idx"] = 0
        self.export(error="索引重复")
        self.page["scene"].pop()
        self.export(error="遗漏对象")


if __name__ == "__main__":
    unittest.main()
