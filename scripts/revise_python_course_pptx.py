"""Revise slides 3–6 of the Python course deck while preserving slides 1, 2, 7, 8."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from build_7page_defense_pptx import (
    _add_rect,
    _add_round_rect,
    _add_text,
    _style_run,
)

SOURCE_PATH = Path(r"D:\CODES\徐瑞宏 python课PPT.pptx")
OUTPUT_PATH = Path(r"D:\CODES\徐瑞宏 python课PPT-修改版.pptx")

BLUE = RGBColor(0x1B, 0x52, 0xB4)
DEEP_BLUE = RGBColor(0x12, 0x44, 0x92)
LIGHT_BLUE = RGBColor(0xEE, 0xF4, 0xFF)
PALE_BLUE = RGBColor(0xF7, 0xFA, 0xFF)
INK = RGBColor(0x20, 0x2E, 0x3B)
MUTED = RGBColor(0x5F, 0x6F, 0x7D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xD8, 0xE2, 0xEF)
GREEN = RGBColor(0x1F, 0x7A, 0x5A)
PALE_GREEN = RGBColor(0xEC, 0xF8, 0xF2)
AMBER = RGBColor(0xA5, 0x66, 0x16)
PALE_AMBER = RGBColor(0xFF, 0xF7, 0xE6)
LIGHT_GRAY = RGBColor(0xF4, 0xF7, 0xFA)


def _add_title(slide: object, title: str, kicker: str, page: int) -> None:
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
        width=8.9,
        height=0.43,
        size=23,
        color=DEEP_BLUE,
        bold=True,
    )
    _add_text(
        slide,
        f"{page:02d} / 07",
        x=12.42,
        y=7.13,
        width=0.7,
        height=0.2,
        size=8,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )


def _clear_slide_content(slide: object, keep_count: int = 2) -> None:
    for shape in list(slide.shapes)[keep_count:]:
        shape._element.getparent().remove(shape._element)


def _set_cell(
    cell: object,
    text: str,
    *,
    size: float,
    color: RGBColor = INK,
    bold: bool = False,
    fill: RGBColor = WHITE,
    align: PP_ALIGN = PP_ALIGN.LEFT,
) -> None:
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill
    cell.margin_left = Inches(0.1)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.035)
    cell.margin_bottom = Inches(0.035)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame = cell.text_frame
    frame.clear()
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_before = Pt(0)
    paragraph.space_after = Pt(0)
    paragraph.line_spacing = 1.0
    run = paragraph.add_run()
    run.text = text
    _style_run(run, size=size, color=color, bold=bold)


def _add_table(
    slide: object,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    widths: tuple[float, ...],
    rows: tuple[tuple[str, ...], ...],
    highlight_row: int | None = None,
) -> None:
    row_count = len(rows)
    column_count = len(widths)
    shape = slide.shapes.add_table(
        row_count,
        column_count,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    table = shape.table
    for index, column_width in enumerate(widths):
        table.columns[index].width = Inches(column_width)
    for row_index, row in enumerate(rows):
        table.rows[row_index].height = Inches(height / row_count)
        for column_index, text in enumerate(row):
            is_header = row_index == 0
            is_highlight = row_index == highlight_row
            fill = (
                BLUE
                if is_header
                else LIGHT_BLUE
                if is_highlight
                else WHITE
                if row_index % 2
                else LIGHT_GRAY
            )
            color = WHITE if is_header else DEEP_BLUE if is_highlight else INK
            _set_cell(
                table.cell(row_index, column_index),
                text,
                size=8.5 if row_index else 9,
                color=color,
                bold=is_header or is_highlight or column_index == 0,
                fill=fill,
                align=PP_ALIGN.CENTER if column_index in {0, 3} else PP_ALIGN.LEFT,
            )


def _add_page3(slide: object) -> None:
    _clear_slide_content(slide)
    _add_title(
        slide,
        "与大模型配合编程：用了什么，为什么",
        "AI 协作编程 · 工具与实践",
        3,
    )
    _add_round_rect(
        slide,
        x=0.55,
        y=1.2,
        width=8.55,
        height=0.72,
        fill=LIGHT_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        "本项目使用 Codex 编码代理（GPT-5 系列模型）作为主开发助手；"
        "大模型只参与开发，不进入客户端预测运行链。",
        x=0.8,
        y=1.39,
        width=8.05,
        height=0.38,
        size=12.5,
        color=DEEP_BLUE,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )
    rows = (
        ("工具 / 方案", "核心能力", "主要限制", "本项目定位"),
        (
            "Codex",
            "读取仓库、跨文件修改、执行命令、运行测试、生成文档",
            "需要人工审查与权限授权",
            "主开发代理",
        ),
        (
            "GitHub Copilot",
            "编辑器内代码补全、局部函数生成",
            "长链路任务需要人工拆分和验证",
            "日常补全备选",
        ),
        (
            "Cursor",
            "AI IDE、代码库对话、就地修改",
            "依赖 IDE 迁移、配额和使用习惯",
            "同类 IDE 备选",
        ),
        (
            "Claude Code",
            "终端代理、长上下文分析、多文件修改",
            "命令行工作流，仍需人工把关",
            "同类代理备选",
        ),
        (
            "ChatGPT 网页版",
            "概念解释、方案讨论、代码片段",
            "不能直接操作本地仓库和测试",
            "答疑与头脑风暴",
        ),
    )
    _add_table(
        slide,
        x=0.55,
        y=2.08,
        width=8.55,
        height=3.95,
        widths=(1.35, 3.45, 2.25, 1.5),
        rows=rows,
        highlight_row=1,
    )
    _add_round_rect(
        slide,
        x=0.55,
        y=6.25,
        width=8.55,
        height=0.58,
        fill=PALE_GREEN,
        line=RGBColor(0xCD, 0xE7, 0xDA),
    )
    _add_text(
        slide,
        "选择理由：不只是单行补全，而是能围绕当前仓库完成“修改—运行—测试—修正”的闭环。",
        x=0.78,
        y=6.4,
        width=8.08,
        height=0.26,
        size=11.3,
        color=GREEN,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    _add_round_rect(
        slide,
        x=9.28,
        y=1.2,
        width=3.5,
        height=5.63,
        fill=WHITE,
        line=BORDER,
    )
    _add_rect(slide, x=9.28, y=1.2, width=0.08, height=5.63, fill=BLUE)
    _add_text(
        slide,
        "实际协作闭环",
        x=9.55,
        y=1.42,
        width=2.9,
        height=0.32,
        size=14,
        color=DEEP_BLUE,
        bold=True,
    )
    steps = (
        ("01", "拆分需求", "确定功能、参数和验收条件"),
        ("02", "读取仓库", "理解模块职责与依赖关系"),
        ("03", "分步修改", "每次只改有关文件"),
        ("04", "自动验证", "运行测试、检查图表和启动"),
        ("05", "人工确认", "核对公式、数据和结论边界"),
    )
    for index, (number, heading, detail) in enumerate(steps):
        y = 1.9 + index * 0.88
        _add_round_rect(
            slide,
            x=9.52,
            y=y,
            width=0.5,
            height=0.5,
            fill=BLUE,
            line=None,
        )
        _add_text(
            slide,
            number,
            x=9.52,
            y=y + 0.09,
            width=0.5,
            height=0.22,
            size=9,
            color=WHITE,
            bold=True,
            align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide,
            heading,
            x=10.16,
            y=y - 0.01,
            width=2.1,
            height=0.25,
            size=11,
            color=INK,
            bold=True,
        )
        _add_text(
            slide,
            detail,
            x=10.16,
            y=y + 0.27,
            width=2.25,
            height=0.35,
            size=8.8,
            color=MUTED,
        )


def _add_page4(slide: object) -> None:
    _clear_slide_content(slide)
    _add_title(
        slide,
        "算法选型：为什么选择随机森林",
        "AI 算法选择 · 多方案对比",
        4,
    )
    _add_round_rect(
        slide,
        x=0.55,
        y=1.2,
        width=8.55,
        height=0.64,
        fill=LIGHT_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        "任务特点：28 维表格特征、3 个连续输出、客户端 CPU 推理、需要可解释性。",
        x=0.8,
        y=1.35,
        width=8.02,
        height=0.3,
        size=12.2,
        color=DEEP_BLUE,
        bold=True,
    )
    rows = (
        ("算法", "优势", "对本项目的问题", "适配度"),
        (
            "随机森林",
            "非线性、抗噪声、无需特征缩放、可看特征重要性",
            "模型体积较大，但不能外推训练范围",
            "最适合",
        ),
        (
            "BP 神经网络",
            "拟合能力强，适合更复杂的大数据映射",
            "需标准化和调参，训练更慢，可解释性较弱",
            "中等",
        ),
        (
            "SVR",
            "适合中小样本，核方法可拟合非线性",
            "训练复杂度高，多输出需多模型，参数敏感",
            "中偏低",
        ),
        (
            "XGBoost",
            "表格数据表现通常较强，精度潜力高",
            "依赖更多、调参更多，课程展示链路更复杂",
            "潜力方案",
        ),
        (
            "多元线性回归",
            "公式透明、训练和推理都很快",
            "难以表达磁路、角度和几何强非线性",
            "基准对照",
        ),
    )
    _add_table(
        slide,
        x=0.55,
        y=1.98,
        width=8.55,
        height=4.1,
        widths=(1.25, 3.15, 3.0, 1.15),
        rows=rows,
        highlight_row=1,
    )
    _add_text(
        slide,
        "说明：本页是面向数据形态与部署条件的定性选型，并没有宣称随机森林在统一调参实验中的精度必然最高。",
        x=0.62,
        y=6.25,
        width=8.4,
        height=0.46,
        size=9.8,
        color=AMBER,
    )

    _add_round_rect(
        slide,
        x=9.28,
        y=1.2,
        width=3.5,
        height=5.62,
        fill=PALE_GREEN,
        line=RGBColor(0xCD, 0xE7, 0xDA),
    )
    _add_text(
        slide,
        "选择随机森林的四个理由",
        x=9.55,
        y=1.42,
        width=2.95,
        height=0.55,
        size=14,
        color=GREEN,
        bold=True,
    )
    reasons = (
        ("表格数据友好", "不要求输入是图像、文本或时序信号。"),
        ("非线性表达", "可学习气隙、电流和几何参数间的复杂关系。"),
        ("工程负担低", "无需 GPU，不需要复杂的特征缩放和训练流程。"),
        ("结果可解释", "可输出特征重要性，并与公式基准做差。"),
    )
    for index, (heading, detail) in enumerate(reasons):
        y = 2.15 + index * 1.0
        _add_round_rect(
            slide,
            x=9.55,
            y=y,
            width=2.95,
            height=0.78,
            fill=WHITE,
            line=BORDER,
        )
        _add_text(
            slide,
            heading,
            x=9.72,
            y=y + 0.11,
            width=2.55,
            height=0.24,
            size=10.5,
            color=DEEP_BLUE,
            bold=True,
        )
        _add_text(
            slide,
            detail,
            x=9.72,
            y=y + 0.38,
            width=2.55,
            height=0.28,
            size=8.4,
            color=MUTED,
        )
    _add_text(
        slide,
        "BP 并非不可用，但需要更多训练数据、调参与验证，不适合作为当前课程原型的首选。",
        x=9.55,
        y=6.25,
        width=2.9,
        height=0.36,
        size=8.7,
        color=AMBER,
    )


def _add_page5(slide: object) -> None:
    _clear_slide_content(slide)
    _add_title(
        slide,
        "算法怎么落地：从样本到三个模型",
        "工程实现 · 数据与训练",
        5,
    )
    steps = (
        ("01", "参数采样", "拉丁超立方"),
        ("02", "公式生成标签", "25,000 条样本"),
        ("03", "特征工程", "原始 + 拓扑 + 派生"),
        ("04", "训练与部署", "三模型 + 本地加载"),
    )
    for index, (number, heading, detail) in enumerate(steps):
        x = 0.55 + index * 3.08
        _add_round_rect(
            slide,
            x=x,
            y=1.2,
            width=2.78,
            height=0.88,
            fill=LIGHT_BLUE,
            line=BORDER,
        )
        _add_text(
            slide,
            number,
            x=x + 0.14,
            y=1.32,
            width=0.38,
            height=0.24,
            size=10,
            color=BLUE,
            bold=True,
        )
        _add_text(
            slide,
            heading,
            x=x + 0.52,
            y=1.31,
            width=2.0,
            height=0.24,
            size=11,
            color=DEEP_BLUE,
            bold=True,
        )
        _add_text(
            slide,
            detail,
            x=x + 0.52,
            y=1.63,
            width=2.05,
            height=0.23,
            size=8.7,
            color=MUTED,
        )

    _add_round_rect(
        slide,
        x=0.55,
        y=2.35,
        width=6.0,
        height=2.05,
        fill=WHITE,
        line=BORDER,
    )
    _add_text(
        slide,
        "数据与特征",
        x=0.82,
        y=2.57,
        width=2.0,
        height=0.3,
        size=14,
        color=DEEP_BLUE,
        bold=True,
    )
    _add_text(
        slide,
        "• 5 种表贴式拓扑 × 5,000 = 25,000 条",
        x=0.82,
        y=2.98,
        width=5.3,
        height=0.25,
        size=10.5,
        color=INK,
    )
    _add_text(
        slide,
        "• 16 原始参数 + 5 拓扑 one-hot + 7 派生特征",
        x=0.82,
        y=3.31,
        width=5.35,
        height=0.25,
        size=10.5,
        color=INK,
    )
    _add_text(
        slide,
        "• 几何约束 + 300–3500 W 功率范围过滤",
        x=0.82,
        y=3.64,
        width=5.35,
        height=0.25,
        size=10.5,
        color=INK,
    )
    _add_text(
        slide,
        "• 按拓扑分层划分 70% / 15% / 15%",
        x=0.82,
        y=3.97,
        width=5.35,
        height=0.25,
        size=10.5,
        color=INK,
    )

    _add_round_rect(
        slide,
        x=6.75,
        y=2.35,
        width=6.03,
        height=2.05,
        fill=WHITE,
        line=BORDER,
    )
    _add_text(
        slide,
        "随机森林设置",
        x=7.02,
        y=2.57,
        width=2.0,
        height=0.3,
        size=14,
        color=DEEP_BLUE,
        bold=True,
    )
    _add_text(
        slide,
        "• 转矩、脉动、效率各一个随机森林",
        x=7.02,
        y=2.98,
        width=5.3,
        height=0.25,
        size=10.5,
        color=INK,
    )
    _add_text(
        slide,
        "• 200 棵树，最大深度 18，随机种子 42",
        x=7.02,
        y=3.31,
        width=5.3,
        height=0.25,
        size=10.5,
        color=INK,
    )
    _add_text(
        slide,
        "• 固定 feature_names，保证训练/推理一致",
        x=7.02,
        y=3.64,
        width=5.3,
        height=0.25,
        size=10.5,
        color=INK,
    )
    _add_text(
        slide,
        "• joblib 保存模型、指标和接口约定",
        x=7.02,
        y=3.97,
        width=5.3,
        height=0.25,
        size=10.5,
        color=INK,
    )

    rows = (
        ("拓扑", "转矩 R2", "脉动 R2", "效率 R2"),
        ("4极6槽", "0.9713", "0.9645", "0.9655"),
        ("6极9槽", "0.9737", "0.9670", "0.9775"),
        ("8极12槽", "0.9871", "0.9669", "0.9811"),
        ("8极18槽", "0.9714", "0.9660", "0.9811"),
        ("10极12槽", "0.9763", "0.9661", "0.9735"),
    )
    _add_table(
        slide,
        x=0.55,
        y=4.72,
        width=12.23,
        height=1.82,
        widths=(2.3, 3.31, 3.31, 3.31),
        rows=rows,
    )
    _add_text(
        slide,
        "指标只表示随机森林对合成解析生成器的拟合程度，不代表真实电机精度。",
        x=0.62,
        y=6.78,
        width=12.0,
        height=0.22,
        size=9,
        color=AMBER,
        align=PP_ALIGN.CENTER,
    )


def _add_page6(slide: object) -> None:
    _clear_slide_content(slide)
    _add_title(
        slide,
        "可信度边界：能说明什么，不能说明什么",
        "验证体系 · 当前状态",
        6,
    )
    cards = (
        (
            "公式基线",
            "透明、可解释\n给出物理方向\n与 AI 结果做差",
            "作用：解释",
            LIGHT_BLUE,
        ),
        (
            "随机森林验证",
            "独立测试集\nR2 / MAE / RMSE\n分拓扑指标",
            "作用：拟合检查",
            PALE_GREEN,
        ),
        (
            "Maxwell 自动化",
            "100 点采样计划\n75 校准 + 25 保留\n断点续跑与日志",
            "状态：链路已建，数据未完成",
            PALE_AMBER,
        ),
    )
    for index, (heading, body, footer, fill) in enumerate(cards):
        x = 0.55 + index * 4.1
        _add_round_rect(
            slide,
            x=x,
            y=1.2,
            width=3.82,
            height=1.78,
            fill=fill,
            line=BORDER,
        )
        _add_text(
            slide,
            heading,
            x=x + 0.24,
            y=1.39,
            width=3.3,
            height=0.32,
            size=14,
            color=DEEP_BLUE if index < 2 else AMBER,
            bold=True,
        )
        _add_text(
            slide,
            body,
            x=x + 0.24,
            y=1.79,
            width=3.28,
            height=0.7,
            size=10.2,
            color=INK,
        )
        _add_text(
            slide,
            footer,
            x=x + 0.24,
            y=2.61,
            width=3.3,
            height=0.23,
            size=8.8,
            color=MUTED,
            bold=True,
        )

    _add_round_rect(
        slide,
        x=0.55,
        y=3.2,
        width=5.9,
        height=2.42,
        fill=WHITE,
        line=BORDER,
    )
    _add_text(
        slide,
        "已经完成的工程验证",
        x=0.82,
        y=3.43,
        width=2.5,
        height=0.32,
        size=14,
        color=GREEN,
        bold=True,
    )
    completed = (
        "41 项自动化测试通过",
        "便携版在无 Python/Conda 环境下启动成功",
        "模型缺失、数据损坏、超范围输入均有处理",
        "未把失败试算包装成 FEA 指标",
    )
    for index, text in enumerate(completed):
        _add_text(
            slide,
            "✓  " + text,
            x=0.84,
            y=3.94 + index * 0.38,
            width=5.25,
            height=0.25,
            size=10.4,
            color=INK,
        )

    _add_round_rect(
        slide,
        x=6.68,
        y=3.2,
        width=6.1,
        height=2.42,
        fill=WHITE,
        line=BORDER,
    )
    _add_text(
        slide,
        "必须主动说明的边界",
        x=6.95,
        y=3.43,
        width=2.6,
        height=0.32,
        size=14,
        color=AMBER,
        bold=True,
    )
    limits = (
        "当前模型是合成解析基线，尚未 FEA 校准",
        "R2 只说明拟合数据生成器",
        "趋势图是固定其他参数后的单参数扫描",
        "正式设计仍需有限元、实测和工程规范",
    )
    for index, text in enumerate(limits):
        _add_text(
            slide,
            "!  " + text,
            x=6.97,
            y=3.94 + index * 0.38,
            width=5.55,
            height=0.25,
            size=10.4,
            color=INK,
        )

    _add_round_rect(
        slide,
        x=0.55,
        y=5.92,
        width=12.23,
        height=0.78,
        fill=PALE_AMBER,
        line=RGBColor(0xEF, 0xDC, 0xB8),
    )
    _add_text(
        slide,
        "答辩口径：已完成 Maxwell/PyAEDT 自动化链和 100 点采样方案；"
        "由于三相参数化模板尚未全部通过质量门槛，参考库未完成，"
        "因此当前模型明确标注为“未 FEA 校准”。",
        x=0.82,
        y=6.11,
        width=11.7,
        height=0.39,
        size=10.2,
        color=AMBER,
        bold=True,
    )


def main() -> int:
    if not SOURCE_PATH.is_file():
        raise FileNotFoundError(SOURCE_PATH)
    prs = Presentation(str(SOURCE_PATH))
    if len(prs.slides) != 8:
        raise RuntimeError(f"Expected 8 slides, got {len(prs.slides)}")
    _add_page3(prs.slides[2])
    _add_page4(prs.slides[3])
    _add_page5(prs.slides[4])
    _add_page6(prs.slides[5])
    prs.core_properties.title = "徐瑞宏 Python 课程项目答辩"
    prs.core_properties.subject = "大模型协作编程与随机森林算法"
    prs.save(OUTPUT_PATH)
    print(f"PPT: {OUTPUT_PATH}")
    print(f"Slides: {len(prs.slides)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
