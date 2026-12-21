import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


CLI = Path(__file__).resolve().parents[1] / "scripts" / "deck_cli.py"


class PlanningTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.project = {"page_count": 1, "source_file": "brief.txt", "style_notes": "蓝白背景，避免机械卡片。",
                        "generation_options": {"page_richness_default": "high"}}
        self.page = {"page_no": 1, "title": "测试质量与风险管控", "summary": "以过程管理保障交付",
                     "bullets": ["测试前明确范围", "测试中复核计算", "交付前检查风险"],
                     "layout_family": "compare_dual_axis", "layout_locked": True,
                     "layout_slots": ["阶段主线", "风险侧栏", "问题闭环"], "image_prompt": "规划草稿"}
        source = "。".join([self.page["title"], self.page["summary"], *self.page["bullets"]])
        (self.root / "brief.txt").write_text(source, encoding="utf-8")
        anchors = self.run_cli("anchors", "--source", "brief.txt", "--pages", "1")["anchors"]
        self.page["source_anchor_ids"] = [anchor["id"] for anchor in anchors]

    def run_cli(self, command, *args):
        (self.root / "project.json").write_text(json.dumps(self.project, ensure_ascii=False), encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", str(CLI), command, *(args or ("--project", "project.json"))],
                                cwd=self.root, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_catalog_before_selection_and_compact(self):
        request = self.run_cli("planning")
        self.assertIn("不生成纯封面", request["prompt"])
        for family in request["style_guide"]["layout_families"]:
            self.assertIn(f'"{family}"（', request["prompt"])
        self.assertIn("layout_intent", request["prompt"])
        self.project.update(style_guide=request["style_guide"], pages=[self.page])
        page = self.run_cli("prompts")["prompts"][0]
        self.assertTrue(page["layout_candidates"])
        prompt = page["reference_prompt"]
        for item in ["核心表达：以过程管理保障交付", "信息分区：阶段主线；风险侧栏；问题闭环",
                     "必须采用 双轴对比", "允许容纳更多信息模块", self.project["style_notes"]]:
            self.assertIn(item, prompt)
        self.assertIn("两者均未指定时使用二维图标", prompt)
        self.assertIn("图标风格优先遵循用户明确要求", prompt)
        self.assertNotIn("规划草稿", prompt)

    def test_reference_analysis_and_slot_brief(self):
        self.project["style_reference_images"] = ["a.png", "b.png", "c.png", "d.png"]
        self.assertEqual(self.run_cli("style-analysis")["images"], ["a.png", "b.png", "c.png"])
        self.project["style_guide"] = {"style_name": "浅蓝", "prompt_anchor": "深蓝线性图标",
                                       "layout_families": ["compare_dual_axis", "split_left_right", "grid_n_x_m"]}
        self.project["generation_options"]["reference_style_adherence"] = "strict"
        request = self.run_cli("planning")
        self.assertIn("slot_brief", request["prompt"])
        self.project.update(style_guide=request["style_guide"], pages=[self.page])
        page = self.run_cli("prompts")["prompts"][0]
        self.assertEqual(page["style_reference_images"], self.project["style_reference_images"])
        self.assertIn("用户未指定时沿用参考图的图标风格，包括立体效果", page["reference_prompt"])
        for item in ["页面任务：", "1. 阶段主线", "严格贴近 双轴对比", "视觉锚点：深蓝线性图标"]:
            self.assertIn(item, page["reference_prompt"])
