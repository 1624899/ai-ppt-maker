from __future__ import annotations

from typing import Any

DEFAULT_STYLE_CORE: dict[str, Any] = {
    "background_tone": "按主题选择浅色或中性底色，保证正文可读",
    "palette": ["主题主色", "辅助强调色", "中性色", "背景色"],
    "title_style": "标题层级清楚，关键词强调方式与主题气质一致",
    "card_style": "信息分组方式随内容语义选择，需要容器时保持边界可辨",
    "icon_style": "图标风格与内容领域一致，保持统一和可识别",
    "line_style": "连接线、箭头和编号关系清晰，样式随版式语义适配",
}

DEFAULT_ELEMENT_PRIMITIVES: list[str] = [
    "语义分组",
    "重点标记",
    "步骤或指标标记",
    "内容匹配图标",
    "关系连接",
    "反馈或依赖提示",
]

DEFAULT_VARIATION_POLICY: dict[str, Any] = {
    "same_layout_max_repeat": 1,
    "min_distinct_layout_families": 3,
    "allow_local_recomposition": True,
}

DEFAULT_NEGATIVE_RULES: list[str] = [
    "不要套用与主题无关的固定行业模板",
    "不要使用干扰阅读的复杂背景",
    "不要让页面之间的视觉语言突然断裂",
]

DEFAULT_LAYOUT_FAMILIES: list[str] = [
    "grid_n_x_m",
    "timeline_horizontal",
    "timeline_vertical",
    "hub_and_spoke",
    "split_left_right",
    "split_top_bottom",
    "compare_dual_axis",
    "process_horizontal",
    "process_vertical",
    "hero_with_supporting_cards",
    "floor_plan", "magazine_editorial", "full_screen_visual", "circular_cycle", "pyramid_structure", "funnel", "staircase", "progressive_relation", "road_map", "gantt_chart", "cycle_process", "swimlane", "org_chart", "relationship_chain", "venn_relation", "data_cards", "big_number", "dashboard", "bar_chart", "line_chart", "pie_chart", "scatter_plot", "data_table", "map_distribution", "people_profile", "product_showcase", "case_breakdown", "problem_cause_solution", "goal_strategy_action", "summary_detail", "layered_structure", "module_combination", "collage", "tag_categories", "checklist", "milestones", "priority_ranking", "value_chain", "ecosystem", "closed_loop_management", "input_process_output", "three_part", "five_step", "comparison_table", "pros_cons", "swot", "fishbone", "iceberg_model", "tower_structure", "growth_staircase", "route_planning", "annual_plan", "retrospective", "achievement_wall", "scenario_showcase", "scenario_map", "infographic", "visual_metaphor",
]

ALLOWED_LAYOUT_FAMILIES: set[str] = set(DEFAULT_LAYOUT_FAMILIES)

LAYOUT_FAMILY_LABELS: dict[str, str] = {
    "grid_n_x_m": "宫格卡片",
    "timeline_horizontal": "横向时间线",
    "timeline_vertical": "纵向时间线",
    "hub_and_spoke": "中心辐射",
    "split_left_right": "左右分栏",
    "split_top_bottom": "上下分区",
    "compare_dual_axis": "双轴对比",
    "process_horizontal": "横向流程",
    "process_vertical": "纵向流程",
    "hero_with_supporting_cards": "主视觉卡片",
    "floor_plan": "房型图（户型图）", "magazine_editorial": "杂志排版", "full_screen_visual": "全屏视觉", "circular_cycle": "环形循环图", "pyramid_structure": "金字塔结构", "funnel": "漏斗图", "staircase": "阶梯式", "progressive_relation": "递进关系", "road_map": "路径地图（Road Map）", "gantt_chart": "甘特图", "cycle_process": "循环流程图", "swimlane": "泳道图", "org_chart": "组织架构图", "relationship_chain": "关系链路图", "venn_relation": "Venn关系图", "data_cards": "数据卡片", "big_number": "大数字展示", "dashboard": "仪表盘（Dashboard）", "bar_chart": "柱状图分析", "line_chart": "折线趋势图", "pie_chart": "饼图占比", "scatter_plot": "散点分析", "data_table": "数据表格", "map_distribution": "地图分布", "people_profile": "人物介绍", "product_showcase": "产品展示", "case_breakdown": "案例拆解", "problem_cause_solution": "问题—原因—方案", "goal_strategy_action": "目标—策略—行动", "summary_detail": "总分结构", "layered_structure": "分层结构", "module_combination": "模块组合", "collage": "拼贴式", "tag_categories": "标签分类", "checklist": "清单列表", "milestones": "里程碑", "priority_ranking": "优先级排序", "value_chain": "价值链", "ecosystem": "生态圈", "closed_loop_management": "闭环管理", "input_process_output": "输入—过程—输出", "three_part": "三段式", "five_step": "五步法", "comparison_table": "对照表", "pros_cons": "优劣势分析", "swot": "SWOT分析", "fishbone": "鱼骨图", "iceberg_model": "冰山模型", "tower_structure": "塔式结构", "growth_staircase": "阶梯成长", "route_planning": "路径规划", "annual_plan": "年度规划", "retrospective": "复盘总结", "achievement_wall": "成果墙", "scenario_showcase": "场景化展示", "scenario_map": "场景地图", "infographic": "信息图表", "visual_metaphor": "视觉隐喻",
}


def validate_layout_family(name: str) -> bool:
    return name in ALLOWED_LAYOUT_FAMILIES


_LAYOUT_ALIASES: dict[str, str] = {
    "grid": "grid_n_x_m",
    "table": "grid_n_x_m",
    "matrix": "grid_n_x_m",
    "timeline": "timeline_horizontal",
    "horizontal_timeline": "timeline_horizontal",
    "vertical_timeline": "timeline_vertical",
    "radial": "hub_and_spoke",
    "hub": "hub_and_spoke",
    "spoke": "hub_and_spoke",
    "split": "split_left_right",
    "left_right": "split_left_right",
    "two_column": "split_left_right",
    "top_bottom": "split_top_bottom",
    "stack": "split_top_bottom",
    "compare": "compare_dual_axis",
    "dual_axis": "compare_dual_axis",
    "comparison": "compare_dual_axis",
    "contrast": "compare_dual_axis",
    "process": "process_horizontal",
    "flow": "process_horizontal",
    "pipeline": "process_horizontal",
    "vertical_process": "process_vertical",
    "hero": "hero_with_supporting_cards",
    "cards": "hero_with_supporting_cards",
    "feature_cards": "hero_with_supporting_cards",
    "title_content": "split_top_bottom",
    "title_and_content": "split_top_bottom",
    "cover": "hero_with_supporting_cards",
    "dashboard": "grid_n_x_m",
    "宫格": "grid_n_x_m",
    "宫格卡片": "grid_n_x_m",
    "卡片宫格": "grid_n_x_m",
    "矩阵": "grid_n_x_m",
    "横向时间线": "timeline_horizontal",
    "横向时间轴": "timeline_horizontal",
    "时间线": "timeline_horizontal",
    "时间轴": "timeline_horizontal",
    "纵向时间线": "timeline_vertical",
    "纵向时间轴": "timeline_vertical",
    "中心辐射": "hub_and_spoke",
    "中心发散": "hub_and_spoke",
    "辐射图": "hub_and_spoke",
    "左右分栏": "split_left_right",
    "左右分区": "split_left_right",
    "双栏": "split_left_right",
    "上下分区": "split_top_bottom",
    "上下分栏": "split_top_bottom",
    "标题正文": "split_top_bottom",
    "双轴对比": "compare_dual_axis",
    "双轴比较": "compare_dual_axis",
    "对比": "compare_dual_axis",
    "比较": "compare_dual_axis",
    "对照": "compare_dual_axis",
    "左右对照": "compare_dual_axis",
    "横向流程": "process_horizontal",
    "横向流程图": "process_horizontal",
    "流程图": "process_horizontal",
    "纵向流程": "process_vertical",
    "纵向流程图": "process_vertical",
    "封面主视觉": "hero_with_supporting_cards",
    "主视觉卡片": "hero_with_supporting_cards",
    "封面": "hero_with_supporting_cards",
    "大标题卡片": "hero_with_supporting_cards",
}

_LAYOUT_FAMILY_LIST = list(ALLOWED_LAYOUT_FAMILIES)


def normalize_layout_family_name(name: str) -> str:
    if not name:
        return "grid_n_x_m"
    cleaned = _normalize_layout_token(name)
    cleaned = _strip_number_suffix(cleaned)
    if validate_layout_family(cleaned):
        return cleaned
    for family, label in LAYOUT_FAMILY_LABELS.items():
        if _normalize_layout_token(label) == cleaned:
            return family
    if cleaned in _LAYOUT_ALIASES:
        return _LAYOUT_ALIASES[cleaned]
    for key, val in _LAYOUT_ALIASES.items():
        if key in cleaned or cleaned in key:
            return val
    return "grid_n_x_m"


def get_layout_family_label(name: str) -> str:
    family = normalize_layout_family_name(name)
    return LAYOUT_FAMILY_LABELS.get(family, family)


def build_layout_family_options(families: list[str] | None = None) -> list[dict[str, str]]:
    # 延迟导入避免版式画像与语法校验在模块初始化时形成循环依赖。
    from ppt_system.generation.layout_profiles import build_layout_profile_options

    return build_layout_profile_options(families)


def _build_legacy_layout_family_options(families: list[str] | None = None) -> list[dict[str, str]]:
    source = families if families is not None else DEFAULT_LAYOUT_FAMILIES
    options: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in source:
        family = normalize_layout_family_name(item)
        if family in seen:
            continue
        seen.add(family)
        options.append({"value": family, "label": get_layout_family_label(family)})
    return options


def format_layout_family_for_prompt(name: str) -> str:
    """将内部版式标识转换为面向中文模型提示词的名称。"""

    return get_layout_family_label(name)


def build_layout_family_prompt_catalog(families: list[str] | None = None) -> str:
    """生成规划模型可用的固定枚举目录，同时明确机器值与中文含义。"""

    return "；".join(
        f'"{item["value"]}"（{item["label"]}）'
        for item in build_layout_family_options(families)
    )


def _normalize_layout_token(name: str) -> str:
    return str(name).strip().lower().replace(" ", "_").replace("-", "_")


def _strip_number_suffix(name: str) -> str:
    import re
    return re.sub(r"_?\d+$", "", name).strip("_")


def build_prompt_anchor(style_guide: dict[str, Any]) -> str:
    core = style_guide.get("style_core", DEFAULT_STYLE_CORE)
    bg = core.get("background_tone", DEFAULT_STYLE_CORE["background_tone"])
    palette = core.get("palette", DEFAULT_STYLE_CORE["palette"])
    title = core.get("title_style", DEFAULT_STYLE_CORE["title_style"])
    card = core.get("card_style", DEFAULT_STYLE_CORE["card_style"])
    if isinstance(palette, list):
        palette_str = "、".join(palette[:3])
    else:
        palette_str = str(palette)
    return f"{bg}，{palette_str}配色，{title}，{card}"
