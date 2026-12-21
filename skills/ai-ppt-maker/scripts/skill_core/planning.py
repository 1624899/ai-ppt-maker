from typing import Any

from ppt_system.generation.content_agent import (
    PLANNING_SYSTEM,
    STYLE_SYSTEM,
    build_planning_prompt,
    build_planning_revision_prompt,
    build_style_analysis_prompt,
    fallback_style_guide,
    normalize_content_plan,
    normalize_style_guide,
)
from ppt_system.generation.page_evaluator import evaluate_plan


def style_request(project: dict[str, Any]) -> dict[str, Any]:
    return {
        "system": STYLE_SYSTEM,
        "prompt": build_style_analysis_prompt(project.get("style_notes", "")),
        "images": project.get("style_reference_images", [])[:3],
    }


def _inputs(project: dict[str, Any], source: str) -> dict[str, Any]:
    count = project.get("page_count", len(project.get("pages", [])))
    if not source.strip() or type(count) is not int or count < 1:
        raise ValueError("需要非空原文和正整数 page_count。")
    canvas = project["canvas"]
    notes = project.get("style_notes", "")
    references = project.get("style_reference_images", [])
    options = project.get("generation_options", {})
    if not isinstance(notes, str) or not isinstance(references, list) or not isinstance(options, dict):
        raise ValueError("style_notes、style_reference_images、generation_options 应分别为字符串、数组、对象。")
    guide = fallback_style_guide(notes, bool(references))
    if references and project.get("style_guide"):
        guide = normalize_style_guide(project["style_guide"], guide)
    color = str(options.get("theme_color") or "auto").strip()
    if color != "auto":
        guide["style_core"]["user_theme_color"] = color
    return dict(content=source, page_count=count, image_width=int(canvas["width"]),
                image_height=int(canvas["height"]), style_notes=notes, style_guide=guide,
                generation_options=options)


def planning_request(project: dict[str, Any], source: str) -> dict[str, Any]:
    inputs = _inputs(project, source)
    count = len(project.get("style_reference_images", []))
    return {
        "system": PLANNING_SYSTEM,
        "prompt": build_planning_prompt(**inputs, style_image_count=count),
        "style_guide": inputs["style_guide"],
    }


def compile_plan(project: dict[str, Any], source: str) -> tuple[dict, dict]:
    inputs = _inputs(project, source)
    if len(project["pages"]) != inputs["page_count"]:
        raise ValueError("pages 数量必须与 page_count 一致。")
    plan = normalize_content_plan(project, **inputs, has_reference_images=bool(project.get("style_reference_images")))
    evaluation = evaluate_plan(plan, inputs["style_guide"])
    feedback = {"evaluation": evaluation}
    if not evaluation["passed"]:
        prompt = planning_request(project, source)["prompt"]
        feedback["revision_prompt"] = build_planning_revision_prompt(prompt, plan, evaluation)
    return plan, feedback
