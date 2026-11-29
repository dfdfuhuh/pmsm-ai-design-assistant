"""Insert accuracy and future-work slides before the final slide."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from revise_python_course_pptx import (
    AMBER,
    BLUE,
    BORDER,
    DEEP_BLUE,
    GREEN,
    INK,
    LIGHT_BLUE,
    MUTED,
    PALE_AMBER,
    PALE_GREEN,
    WHITE,
    _add_rect,
    _add_round_rect,
    _add_table,
    _add_text,
)

SOURCE_PATH = Path(r"D:\CODES\徐瑞宏 python课PPT-修改版.pptx")
OUTPUT_PATH = Path(r"D:\CODES\徐瑞宏 python课PPT-最终版.pptx")


def _remove_placeholders(slide: object) -> None:
    for shape in list(slide.shapes):
        if shape.is_placeholder:
            shape._element.getparent().remove(shape._element)


def _add_template_header(slide: object, source_slide: object) -> None:
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Inches(0),
        Inches(0.94),
        Inches(13.36),
        Inches(0.94),
    )
    line.line.color.rgb = RGBColor(0x3A, 0x75, 0xC6)
    line.line.width = Pt(1)
    logo = source_slide.shapes[1]
    slide.shapes.add_picture(
        BytesIO(logo.image.blob),
        Inches(9.69),
        Inches(0.3),
        Inches(3.37),
        Inches(0.54),
    )


def _add_new_title(slide: object, title: str, kicker: str) -> None:
    _add_rect(slide, x=0.55, y=0.29, width=0.08, height=0.48, fill=BLUE)
    _add_text(
        slide,
        kicker,
        x=0.76,
        y=0.2,
        width=5.0,
        height=0.23,
        size=9,
        color=BLUE,
        bold=True,
    )
    _add_text(
        slide,
        title,
        x=0.76,
        y=0.41,
        width=9.4,
        height=0.43,
        size=23,
        color=DEEP_BLUE,
        bold=True,
    )


def _add_accuracy_slide(slide: object, source_slide: object) -> None:
    _remove_placeholders(slide)
    _add_template_header(slide, source_slide)
    _add_new_title(slide, "作品与实际软件的精度", "精度评估 · 当前证据")

    _add_round_rect(
        slide,
        x=0.55,
        y=1.2,
        width=12.23,
        height=0.72,
        fill=LIGHT_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        "当前能证明的是“对合成解析基线的拟合与复现”，还不能证明真实电机或 Maxwell 软件的工程精度。",
        x=0.82,
        y=1.39,
        width=11.7,
        height=0.35,
        size=12.5,
        color=DEEP_BLUE,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )

    metrics = (
        ("目标", "R2", "MAE", "RMSE"),
        ("平均转矩", "0.9759", "0.1051 N·m", "0.1725 N·m"),
        ("转矩脉动", "0.9857", "0.0843 个百分点", "0.1109 个百分点"),
        ("效率", "0.9756", "0.9542 个百分点", "1.3144 个百分点"),
    )
    _add_table(
        slide,
        x=0.55,
        y=2.18,
        width=7.2,
        height=2.12,
        widths=(1.5, 1.25, 2.1, 2.35),
        rows=metrics,
        highlight_row=None,
    )
    _add_text(
        slide,
        "独立测试集结果（随机种子固定，按拓扑分层划分）",
        x=0.62,
        y=4.42,
        width=7.0,
        height=0.25,
        size=9,
        color=MUTED,
        align=PP_ALIGN.CENTER,
    )

    _add_round_rect(
        slide,
        x=8.05,
        y=2.18,
        width=4.73,
        height=2.12,
        fill=PALE_AMBER,
        line=RGBColor(0xEF, 0xDC, 0xB8),
    )
    _add_text(
        slide,
        "真实工程精度：尚未验证",
        x=8.33,
        y=2.4,
        width=4.15,
        height=0.32,
        size=14,
        color=AMBER,
        bold=True,
    )
    _add_text(
        slide,
        "• 当前训练标签来自合成解析模型\n"
        "• 尚未完成 Maxwell/JMAG 参考库\n"
        "• 没有样机实测误差统计\n"
        "• 20 多分钟是外部仿真耗时口径，不是本软件实测结论",
        x=8.33,
        y=2.86,
        width=4.08,
        height=1.15,
        size=10.2,
        color=INK,
    )

    rows = (
        ("验证层级", "已有证据", "能代表真实精度吗"),
        ("解析公式自洽", "公式链完整、可解释", "不能"),
        ("代理模型测试", "R2 / MAE / RMSE + 分拓扑指标", "只能代表合成生成器"),
        ("Maxwell 自动化", "100 点计划：75 校准 + 25 保留", "数据尚未完成"),
        ("样机实测", "目前没有", "不能"),
    )
    _add_table(
        slide,
        x=0.55,
        y=4.76,
        width=12.23,
        height=1.63,
        widths=(2.25, 6.2, 3.78),
        rows=rows,
        highlight_row=None,
    )
    _add_text(
        slide,
        "答辩结论：R2 约 0.965–0.987 只说明模型很好地拟合了解析数据生成器，"
        "不能表述为“已证明达到实际电机或 Maxwell 精度”。",
        x=0.62,
        y=6.55,
        width=12.0,
        height=0.46,
        size=10.4,
        color=AMBER,
        bold=True,
        align=PP_ALIGN.CENTER,
    )


def _add_outlook_slide(slide: object, source_slide: object) -> None:
    _remove_placeholders(slide)
    _add_template_header(slide, source_slide)
    _add_new_title(slide, "不足与展望", "边界反思 · 后续路线")

    cards = (
        (
            "数据不足",
            "尚无完整 FEA 参考库和实测数据，当前结果仍是合成基线。",
        ),
        (
            "模型简化",
            "饱和、温度、谐波、端部效应和逆变器损耗尚未完整建模。",
        ),
        (
            "工程覆盖有限",
            "仅 5 种拓扑，参数范围固定，不支持外推，也没有多目标优化。",
        ),
    )
    for index, (heading, body) in enumerate(cards):
        x = 0.55 + index * 4.1
        _add_round_rect(
            slide,
            x=x,
            y=1.2,
            width=3.82,
            height=1.56,
            fill=PALE_AMBER if index == 0 else LIGHT_BLUE,
            line=BORDER,
        )
        _add_text(
            slide,
            heading,
            x=x + 0.22,
            y=1.4,
            width=3.25,
            height=0.3,
            size=14,
            color=AMBER if index == 0 else DEEP_BLUE,
            bold=True,
        )
        _add_text(
            slide,
            body,
            x=x + 0.22,
            y=1.85,
            width=3.25,
            height=0.68,
            size=10.1,
            color=INK,
        )

    _add_text(
        slide,
        "下一步路线",
        x=0.58,
        y=3.14,
        width=2.0,
        height=0.32,
        size=15,
        color=DEEP_BLUE,
        bold=True,
    )
    steps = (
        ("01", "打通模板", "先完成一个三相电流平衡的 Maxwell 参数化模板"),
        ("02", "批量采样", "执行 100 点 FEA：75 点校准 + 25 点独立保留"),
        ("03", "校准复验", "用 FEA 标签校准，并在保留集报告真实误差"),
        ("04", "样机实测", "补充温度、材料与制造误差，扩展到优化设计"),
    )
    for index, (number, heading, detail) in enumerate(steps):
        x = 0.55 + index * 3.08
        _add_round_rect(
            slide,
            x=x,
            y=3.62,
            width=2.78,
            height=1.55,
            fill=WHITE,
            line=BORDER,
        )
        _add_round_rect(
            slide,
            x=x + 0.16,
            y=3.8,
            width=0.5,
            height=0.5,
            fill=BLUE,
            line=None,
        )
        _add_text(
            slide,
            number,
            x=x + 0.16,
            y=3.89,
            width=0.5,
            height=0.23,
            size=9,
            color=WHITE,
            bold=True,
            align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide,
            heading,
            x=x + 0.75,
            y=3.83,
            width=1.78,
            height=0.28,
            size=11.2,
            color=DEEP_BLUE,
            bold=True,
        )
        _add_text(
            slide,
            detail,
            x=x + 0.2,
            y=4.48,
            width=2.36,
            height=0.52,
            size=8.8,
            color=MUTED,
        )

    _add_round_rect(
        slide,
        x=0.55,
        y=5.55,
        width=6.0,
        height=1.15,
        fill=PALE_GREEN,
        line=RGBColor(0xCD, 0xE7, 0xDA),
    )
    _add_text(
        slide,
        "预期改进",
        x=0.82,
        y=5.73,
        width=1.6,
        height=0.28,
        size=12,
        color=GREEN,
        bold=True,
    )
    _add_text(
        slide,
        "从“合成数据趋势工具”升级为“可追溯的 FEA 校准代理模型”，"
        "在同一边界下报告与真实数据的误差。",
        x=0.82,
        y=6.04,
        width=5.38,
        height=0.44,
        size=9.8,
        color=INK,
    )

    _add_round_rect(
        slide,
        x=6.78,
        y=5.55,
        width=6.0,
        height=1.15,
        fill=LIGHT_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        "应用展望",
        x=7.05,
        y=5.73,
        width=1.6,
        height=0.28,
        size=12,
        color=DEEP_BLUE,
        bold=True,
    )
    _add_text(
        slide,
        "面向多目标优化、快速方案排序和客户参数预筛选，减少无意义的全量 FEA 求解。",
        x=7.05,
        y=6.04,
        width=5.34,
        height=0.44,
        size=9.8,
        color=INK,
    )


def _move_slides_before_final(prs: Presentation, final_slide: object) -> None:
    slide_ids = list(prs.slides._sldIdLst)
    final_id = str(final_slide.slide_id)
    final_element = next(
        element for element in slide_ids if int(element.id) == int(final_id)
    )
    non_final = [element for element in slide_ids if element is not final_element]
    for element in slide_ids:
        prs.slides._sldIdLst.remove(element)
    for element in non_final:
        prs.slides._sldIdLst.append(element)
    prs.slides._sldIdLst.append(final_element)


def main() -> int:
    if not SOURCE_PATH.is_file():
        raise FileNotFoundError(SOURCE_PATH)
    prs = Presentation(str(SOURCE_PATH))
    if len(prs.slides) < 2:
        raise RuntimeError("Source presentation must contain at least two slides")

    source_body_slide = prs.slides[-2]
    last_slide = prs.slides[-1]
    accuracy_slide = prs.slides.add_slide(source_body_slide.slide_layout)
    outlook_slide = prs.slides.add_slide(source_body_slide.slide_layout)
    _add_accuracy_slide(accuracy_slide, source_body_slide)
    _add_outlook_slide(outlook_slide, source_body_slide)
    _move_slides_before_final(prs, last_slide)

    prs.core_properties.title = "徐瑞宏 Python 课程项目最终版"
    prs.save(OUTPUT_PATH)
    print(f"PPT: {OUTPUT_PATH}")
    print(f"Slides: {len(prs.slides)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
