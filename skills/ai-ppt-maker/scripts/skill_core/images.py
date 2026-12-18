from pathlib import Path
from typing import Any

from ppt_system.image.canvas_normalization import normalize_image_canvas
from skill_core.project import page_background, resolve_project_path, selected_pages


def normalize_references(
    project: dict[str, Any],
    project_path: Path,
    work_dir: Path,
    page_numbers: list[int] | None = None,
) -> list[dict[str, Any]]:
    width = int(project["canvas"]["width"])
    height = int(project["canvas"]["height"])
    results: list[dict[str, Any]] = []
    for page in selected_pages(project, page_numbers):
        page_no = int(page["page_no"])
        source = resolve_project_path(project_path, str(page.get("reference_image", "")))
        if not source.is_file():
            raise FileNotFoundError(f"第 {page_no} 页原稿图不存在：{source}")
        target = work_dir / f"page_{page_no:02d}" / "reference.png"
        result = normalize_image_canvas(
            source,
            target,
            target_width=width,
            target_height=height,
            resize_mode=str(page.get("resize_mode", "auto")),
            background=page_background(project, page),
            flatten=True,
        )
        results.append({"page_no": page_no, "reference_image": str(target.resolve()), "normalization": result.as_dict()})
    return results
