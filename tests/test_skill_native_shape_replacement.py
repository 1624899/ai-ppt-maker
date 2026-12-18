from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


SKILL_CLI = Path(__file__).resolve().parents[1] / "skills" / "ai-ppt-maker" / "scripts" / "deck_cli.py"


class SkillNativeShapeReplacementTests(unittest.TestCase):
    def test_prepare_and_export_native_and_cropped_objects(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            work = root / "work"
            path = root / "project.json"
            elements = Image.new("RGB", (320, 180), "white")
            draw = ImageDraw.Draw(elements)
            draw.rectangle((20, 25, 100, 85), fill="#173C84")
            draw.ellipse((202, 80, 270, 140), fill="#148DD0")
            elements.crop((202, 80, 271, 141)).save(root / "circle.png")
            reference = elements.copy()
            ImageDraw.Draw(reference).text((22, 92), "Title", fill="black")
            reference.save(root / "reference.png")

            page = {
                "page_no": 1,
                "title": "Title",
                "reference_image": "reference.png",
                "native_shapes": [
                    {"type": "rect", "left": 20, "top": 25, "width": 81, "height": 61}
                ],
                "scene": [
                    {"kind": "form", "idx": 0, "fill": "#173C84", "name": "矩形", "group": "形状"},
                    {"kind": "picture", "src": "circle", "x": 202, "y": 80, "w": 69, "h": 61,
                     "name": "圆形", "group": "插画"},
                    {"kind": "text", "idx": 0, "name": "Title", "group": "标题", "step": 8}
                ],
                "text_boxes": [
                    {"text": "Title", "left": 20, "top": 90, "width": 90, "height": 22, "font_size": 12}
                ],
            }
            project = {
                "source_mode": "external_reference",
                "canvas": {"width": 320, "height": 180},
                "style_guide": {
                    "style_name": "Example",
                    "style_core": {"palette": ["#173C84", "#148DD0"]},
                },
                "pages": [page],
            }

            def save_project() -> None:
                path.write_text(json.dumps(project, ensure_ascii=False), encoding="utf-8")

            def cli(command: str, *args: str, success: bool = True):
                result = subprocess.run(
                    [sys.executable, "-X", "utf8", "-B", str(SKILL_CLI), command, "--project", str(path), *args],
                    capture_output=True,
                    encoding="utf-8",
                )
                if success:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    return json.loads(result.stdout)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                return result

            save_project()
            cli("normalize", "--work-dir", str(work))
            prepared = cli("prepare", "--work-dir", str(work))["checks"][0]
            self.assertEqual(prepared["objects"], 3)
            proof = Path(prepared["proof"])
            with Image.open(proof) as im:
                self.assertEqual(im.getpixel((40, 40)), (23, 60, 132))
                self.assertEqual(im.getpixel((236, 110)), (20, 141, 208))
            original_proof = proof.read_bytes()
            second = cli("prepare", "--work-dir", str(work))["checks"][0]
            self.assertEqual(Path(second["proof"]).read_bytes(), original_proof)
            validated = cli("validate", "--require-text-boxes", "--work-dir", str(work))
            self.assertTrue(validated["ok"])
            self.assertEqual(prepared["warnings"], [])
            self.assertNotIn("elements_prompt", cli("prompts")["prompts"][0])

            for mode in ("overlay", "separate_slides"):
                output = root / f"{mode}.pptx"
                cli("export", "--work-dir", str(work), "--output", str(output), "--mode", mode)
                shapes = Presentation(output).slides[0].shapes
                self.assertEqual(shapes[0].shape_type, MSO_SHAPE_TYPE.AUTO_SHAPE)
                self.assertEqual(shapes[1].shape_type, MSO_SHAPE_TYPE.PICTURE)
                self.assertEqual(sum(shape.shape_type == MSO_SHAPE_TYPE.PICTURE for shape in shapes), 1)

            # 缺少局部素材时必须给出具体文件名，不能静默省略图片。
            page["scene"][1]["src"] = "missing"
            save_project()
            failure = cli("export", "--work-dir", str(work), "--output", str(root / "invalid.pptx"), success=False)
            self.assertIn("missing.png", failure.stderr)
            page["scene"][1] = {
                "kind": "form", "idx": 1, "name": "圆形", "group": "插画", "fill": "#148DD0"
            }
            page["native_shapes"].append({
                "type": "ellipse", "left": 202, "top": 80, "width": 69, "height": 61,
            })
            save_project()
            all_native = root / "all_native.pptx"
            cli("export", "--work-dir", str(work), "--output", str(all_native))
            shapes = Presentation(all_native).slides[0].shapes
            self.assertEqual(sum(shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE for shape in shapes), 2)
            self.assertFalse(any(shape.shape_type == MSO_SHAPE_TYPE.PICTURE for shape in shapes))

            # 不再允许通过切片绑定覆盖原生图层。
            page["native_shapes"][0]["asset_files"] = ["missing.png"]
            save_project()
            failure = cli("export", "--work-dir", str(work), "--output", str(root / "invalid.pptx"), success=False)
            self.assertIn("不接受旧切片绑定", failure.stderr)
            del page["native_shapes"]
            page["scene"] = [{"kind": "chart", "idx": 0, "name": "份额", "group": "统计"}]
            del page["text_boxes"]
            page["charts"] = [{
                "type": "pie",
                "categories": ["A", "B"],
                "series": [{"name": "Count", "values": [1, 2]}],
                "left": 40, "top": 25, "width": 100, "height": 60,
            }]
            save_project()
            # 纯图表直接生成可编辑工作簿，不依赖任何去字素材。
            cli("prepare", "--work-dir", str(work))
            chart_file = root / "chart.pptx"
            cli("export", "--work-dir", str(work), "--output", str(chart_file))
            chart = Presentation(chart_file).slides[0].shapes[0].chart
            self.assertEqual(tuple(chart.series[0].values), (1, 2))
            self.assertTrue(chart.part.chart_workbook.xlsx_part)
            self.assertFalse((root / "invalid.pptx").exists())
            cli("export", "--work-dir", str(work), "--output", str(root / "image_only.pptx"), "--mode", "image_only")


if __name__ == "__main__":
    unittest.main()
