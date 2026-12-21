from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skill_core import DELIVERY_MODES, EDITABLE_DELIVERY_MODES


def _write_result(payload: Any, output_path: Path | None = None) -> None:
    value = json.dumps(payload, ensure_ascii=False, indent=2)
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(value + "\n", encoding="utf-8")
    print(value)


def _add_project(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--project", required=True, type=Path, help="UTF-8 项目 JSON 路径。")
    parser.add_argument("--source", type=Path, help="原始长文路径；优先于项目中的 source_file。")


def _add_pages(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--pages", nargs="+", type=int, help="仅处理指定页；省略时处理整套。")


def _load(args: argparse.Namespace) -> tuple[dict[str, Any], str]:
    from skill_core.project import read_project, read_source, resolve_project_path

    project = read_project(args.project)
    source_path = args.source
    if source_path is None and project.get("source_file"):
        source_path = resolve_project_path(args.project, str(project["source_file"]))
    source = read_source(source_path)
    return project, source


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Codex AI PPT Skill 的本地执行入口；不调用项目服务或模型 API。")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("doctor", help="检查 Python 依赖、PowerPoint 渲染和本机字体。")

    icons = commands.add_parser("icons", help="离线检索随包 Lucide 图标，或导出改色 SVG。")
    icon_selection = icons.add_mutually_exclusive_group()
    icon_selection.add_argument("--query", default="", help="中英文关键词，多个词以空格分隔。")
    icon_selection.add_argument("--name", help="要导出的图标名称。")
    icons.add_argument("--limit", type=int, default=8, help="最多返回的检索结果数，范围 1 到 50。")
    icons.add_argument("--output", type=Path, help="导出的 SVG 路径，配合 --name 使用。")
    icons.add_argument("--color", default="#111111", help="导出图标颜色，格式为 #RRGGBB。")
    icons.add_argument("--size", type=int, default=256, help="导出 SVG 的宽高像素。")

    anchors = commands.add_parser("anchors", help="从原文提取事实锚点。")
    anchors.add_argument("--source", required=True, type=Path)
    anchors.add_argument("--pages", required=True, type=int)
    anchors.add_argument("--output", type=Path)

    for name, help_text in (("style-analysis", "输出参考图风格分析提示。"), ("planning", "输出含候选版式的内容规划提示。")):
        request = commands.add_parser(name, help=help_text)
        _add_project(request)
        request.add_argument("--output", type=Path)

    validate = commands.add_parser("validate", help="校验规划、事实与文字层。")
    _add_project(validate)
    validate.add_argument("--require-text-boxes", action="store_true")
    validate.add_argument("--work-dir", type=Path, help="检查工作区中的局部素材和实际字宽。")
    validate.add_argument("--mode", choices=EDITABLE_DELIVERY_MODES, default="overlay", help="按对应交付模式检查底色。")
    _add_pages(validate)

    prompts = commands.add_parser("prompts", help="输出整页设计和可选局部素材提示。")
    _add_project(prompts)
    prompts.add_argument("--output", type=Path)

    normalize = commands.add_parser("normalize", help="把已有或新生成的原稿图统一到目标画布。")
    _add_project(normalize)
    normalize.add_argument("--work-dir", required=True, type=Path)
    _add_pages(normalize)

    prepare = commands.add_parser("prepare", help="逐页试装原生对象并生成静态检查图，不交付临时文稿。")
    _add_project(prepare)
    prepare.add_argument("--work-dir", required=True, type=Path)
    prepare.add_argument("--mode", choices=EDITABLE_DELIVERY_MODES, default="overlay")
    _add_pages(prepare)

    preview = commands.add_parser("preview", help="用本机 PowerPoint 渲染已导出的 PPTX。")
    preview.add_argument("--pptx", required=True, type=Path, help="最终交付的 PPTX 文件。")
    preview.add_argument("--output-dir", required=True, type=Path)
    preview.add_argument("--pages", nargs="+", type=int, help="按 PPTX 中的实际幻灯片编号选页。")

    export = commands.add_parser("export", help="导出图片版或可编辑分层 PPTX。")
    _add_project(export)
    export.add_argument("--work-dir", required=True, type=Path)
    export.add_argument("--output", required=True, type=Path)
    export.add_argument("--mode", choices=sorted(DELIVERY_MODES), default="overlay")
    _add_pages(export)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "icons":
        from skill_core.icons import export_icon, search_icons

        if bool(args.name) != (args.output is not None):
            raise ValueError("导出图标需要同时提供 --name 与 --output。")
        if args.name:
            _write_result(export_icon(args.name, args.output, args.color, args.size))
        else:
            _write_result(search_icons(args.query, args.limit))
        return 0
    if args.command == "doctor":
        from skill_core.doctor import diagnose_environment

        result = diagnose_environment()
        _write_result(result)
        return 0 if result["ok"] else 1

    from skill_core.project import build_prompts, collect_anchors, read_source, validate_project

    if args.command == "anchors":
        source = read_source(args.source)
        if not source.strip() or args.pages < 1:
            raise ValueError("原文不能为空，页数必须大于 0。")
        _write_result({"anchors": collect_anchors(source, args.pages)}, args.output)
        return 0

    if args.command == "preview":
        from skill_core.slides import render_delivery_previews

        _write_result(render_delivery_previews(args.pptx, args.output_dir, slide_numbers=args.pages))
        return 0

    project, source = _load(args)
    if args.command in ("style-analysis", "planning"):
        from skill_core.planning import planning_request, style_request

        request = style_request(project) if args.command == "style-analysis" else planning_request(project, source)
        _write_result(request, args.output)
        return 0
    if args.command == "validate":
        errors = validate_project(
            project,
            source=source,
            require_text_boxes=args.require_text_boxes,
            text_page_numbers=args.pages,
        )
        warnings = []
        if args.require_text_boxes and not errors:
            from skill_core.text_quality import check_text_quality

            warnings = check_text_quality(project, project_dir=args.project.parent, work_dir=args.work_dir, mode=args.mode, page_numbers=args.pages)
        _write_result({"ok": not errors, "errors": errors, "warnings": warnings})
        return 0 if not errors else 1
    require_boxes = args.command in ("export", "prepare") and args.mode != "image_only"
    errors = validate_project(project, source=source, require_text_boxes=require_boxes, text_page_numbers=getattr(args, "pages", None))
    if errors:
        raise ValueError("项目校验失败：\n- " + "\n- ".join(errors))

    if args.command == "prompts":
        _write_result(build_prompts(project, source), args.output)
    elif args.command == "normalize":
        from skill_core.images import normalize_references

        _write_result({"pages": normalize_references(project, args.project, args.work_dir, args.pages)})
    elif args.command in ("prepare", "export"):
        from skill_core.slides import build_presentation

        output = args.output if args.command == "export" else None
        _write_result(build_presentation(project, args.work_dir, output, project_path=args.project,
                                         mode=args.mode, page_numbers=args.pages))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        raise SystemExit(main())
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2) from exc
