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
    def test_prepare_then_replace_selected_asset(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            work = root / "work"
            path = root / "project.json"
            elements = Image.new("RGB", (320, 180), "white")
            draw = ImageDraw.Draw(elements)
            draw.rectangle((20, 25, 100, 85), fill="#173C84")
            draw.ellipse((202, 80, 270, 140), fill="#148DD0")
            elements.save(root / "elements.png")
            reference = elements.copy()
            ImageDraw.Draw(reference).text((22, 92), "Title", fill="black")
            reference.save(root / "reference.png")

            page = {
                "page_no": 1,
                "title": "Title",
                "reference_image": "reference.png",
                "elements_image": "elements.png",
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
                    [sys.executable, str(SKILL_CLI), command, "--project", str(path), *args],
                    capture_output=True,
                    encoding="utf-8",
                )
                if success:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    return json.loads(result.stdout)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                return result

            save_project()
            prepared = cli("prepare", "--work-dir", str(work))["pages"][0]
            manifest_path = Path(prepared["asset_manifest"])
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["count"], 2)
            self.assertTrue(Path(prepared["text_boxes_draft"]).is_file())
            rectangle = manifest["assets"][0]
            self.assertLess(rectangle["left"], 100)

            candidates = prepared["native_shape_candidates"]
            self.assertEqual([item["type"] for item in candidates], ["rect", "ellipse"])
            self.assertEqual(candidates[0]["asset_files"], [rectangle["file"]])
            self.assertEqual(candidates[0]["fill"], "#173C84")
            page["native_shapes"] = [candidates[0]]
            save_project()
            prompt = cli("prompts")["prompts"][0]["elements_prompt"]
            self.assertIn("容器", prompt)
            self.assertNotIn("asset_files", prompt)
            prepared_again = cli("prepare", "--work-dir", str(work))["pages"][0]
            self.assertEqual(prepared_again["asset_count"], 2)
            self.assertTrue(Path(prepared_again["text_boxes_draft"]).is_file())
            self.assertEqual(json.loads(manifest_path.read_text(encoding="utf-8")), manifest)
            validated = cli("validate", "--require-text-boxes", "--work-dir", str(work))
            self.assertFalse(any(warning["code"] == "text_contrast_unchecked" for warning in validated["warnings"]))

            for mode in ("overlay", "separate_slides"):
                output = root / f"{mode}.pptx"
                cli("export", "--work-dir", str(work), "--output", str(output), "--mode", mode)
                shapes = Presentation(output).slides[0].shapes
                self.assertEqual(shapes[0].shape_type, MSO_SHAPE_TYPE.AUTO_SHAPE)
                self.assertEqual(shapes[1].shape_type, MSO_SHAPE_TYPE.PICTURE)
                self.assertEqual(sum(shape.shape_type == MSO_SHAPE_TYPE.PICTURE for shape in shapes), 1)

            page["native_shapes"].append({
                "asset_files": [manifest["assets"][1]["file"]],
                "type": "ellipse",
                "left": 202,
                "top": 80,
                "width": 69,
                "height": 61,
                "fill": "#148DD0",
            })
            save_project()
            all_native = root / "all_native.pptx"
            cli("export", "--work-dir", str(work), "--output", str(all_native))
            shapes = Presentation(all_native).slides[0].shapes
            self.assertEqual(sum(shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE for shape in shapes), 2)
            self.assertFalse(any(shape.shape_type == MSO_SHAPE_TYPE.PICTURE for shape in shapes))

            # 原生替换不能指向不存在的素材，也不能绕过完整元素图。
            page["native_shapes"][0]["asset_files"] = ["missing.png"]
            save_project()
            failure = cli("export", "--work-dir", str(work), "--output", str(root / "invalid.pptx"), success=False)
            self.assertIn("不存在的切分素材", failure.stderr)
            del page["native_shapes"]
            del page["elements_image"]
            page["charts"] = [{
                "type": "pie",
                "categories": ["A", "B"],
                "series": [{"name": "Count", "values": [1, 2]}],
                "left": 40, "top": 25, "width": 100, "height": 60,
            }]
            save_project()
            failure = cli("prepare", "--work-dir", str(work), success=False)
            self.assertIn("缺少完整元素图", failure.stderr)
            failure = cli("export", "--work-dir", str(work), "--output", str(root / "invalid.pptx"), success=False)
            self.assertIn("缺少完整元素图", failure.stderr)
            cli("export", "--work-dir", str(work), "--output", str(root / "image_only.pptx"), "--mode", "image_only")


if __name__ == "__main__":
    unittest.main()
