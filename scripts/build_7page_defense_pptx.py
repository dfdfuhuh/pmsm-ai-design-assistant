"""Build the seven-slide PMSM project defense deck from the fixed template."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = Path(r"D:\1、上海电机学院\固定模板.pptx")
OUTPUT_PATH = PROJECT_ROOT.parent / "PMSM-AI-Design-Assistant-7页答辩.pptx"
CODE_DIR = PROJECT_ROOT.parent / "PMSM-Python-Code-Walkthrough-assets" / "code"
APP_SCREENSHOT = (
    PROJECT_ROOT.parent
    / "PMSM-Python-Code-Walkthrough-assets"
    / "app-trend.png"
)

BLUE = RGBColor(0x1B, 0x52, 0xB4)
DEEP_BLUE = RGBColor(0x12, 0x44, 0x92)
LIGHT_BLUE = RGBColor(0xEE, 0xF4, 0xFF)
PALE_BLUE = RGBColor(0xF7, 0xFA, 0xFF)
INK = RGBColor(0x20, 0x2E, 0x3B)
MUTED = RGBColor(0x5F, 0x6F, 0x7D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xD8, 0xE2, 0xEF)
AMBER = RGBColor(0xA5, 0x66, 0x16)
PALE_AMBER = RGBColor(0xFF, 0xF7, 0xE6)
GREEN = RGBColor(0x1F, 0x7A, 0x5A)
PALE_GREEN = RGBColor(0xEC, 0xF8, 0xF2)


@dataclass(frozen=True, slots=True)
class CodeSlide:
    """Content for one code explanation slide."""

    title: str
    code_label: str
    image_name: str
    purpose: str
    flow: str
    python_points: tuple[str, ...]
    talking_point: str
    highlight: str


@dataclass(frozen=True, slots=True)
class CodeSlideTwoImages:
    """Content for the startup slide, which uses two code images."""

    title: str
    first_label: str
    first_image: str
    second_label: str
    second_image: str
    purpose: str
    flow: str
    python_points: tuple[str, ...]
    talking_point: str


CODE_SLIDES: tuple[CodeSlide, ...] = (
    CodeSlide(
        title="界面如何读取客户参数",
        code_label="src/pmsm_ai/ui/dashboard.py · current_design() · line 674",
        image_name="03_current_design.png",
        purpose="把界面输入框里的零散数字，组装成统一的 PMSMDesign 对象。",
        flow=(
            "点击“预测当前设计” → current_design() → inputs 字典 "
            "→ PMSMDesign(**values) → validate()"
        ),
        python_points=(
            "for 循环遍历参数定义，避免逐个手写输入框。",
            "字典 values 保存“参数名 → 当前值”。",
            "**values 把字典展开成对象的关键字参数。",
            "对象创建后立即调用 validate() 做统一校验。",
        ),
        talking_point=(
            "界面层只负责收集客户参数；公式和 AI 都接收规范化的 PMSMDesign 对象，"
            "因此界面与算法彼此解耦。"
        ),
        highlight="重点：界面数据 → Python 字典 → 电机对象",
    ),
    CodeSlide(
        title="电机参数为什么必须先校验",
        code_label="src/pmsm_ai/domain.py · PMSMDesign.validate() · line 156",
        image_name="04_validate.png",
        purpose="集中检查参数范围、定子内外径、转子机械空间和数据类型。",
        flow="PMSMDesign.validate() → 逐项检查 → errors.append(...) → raise ValueError",
        python_points=(
            "类表示一类对象，self 表示当前这个电机设计。",
            "@dataclass 自动生成初始化等基础代码。",
            "方法中可以组合多个条件判断。",
            "errors 列表一次收集多个问题，最后统一抛出异常。",
        ),
        talking_point=(
            "先校验再计算，可以阻止模型处理物理上不存在的电机结构。"
            "例如转轴与转子轭厚不能超过转子外径允许空间。"
        ),
        highlight="重点：合法性检查在进入公式和 AI 之前完成",
    ),
    CodeSlide(
        title="电机公式如何转化为 Python 代码",
        code_label="src/pmsm_ai/analytical.py · evaluate() · line 47",
        image_name="06_analytical_main.png",
        purpose="把气隙磁密、永磁磁链、平均转矩和电频率等公式写成可执行代码。",
        flow="设计参数 → Bδ → ψf → T=1.5pψfI cosβ → fe=p·n/60 → 损耗与效率",
        python_points=(
            "函数封装一整段计算流程，输入对象、输出结果对象。",
            "math.radians 把角度转换成弧度。",
            "中间变量分别命名，便于核对公式和单位。",
            "f-string 只用于说明文字，核心计算保持清晰的浮点运算。",
        ),
        talking_point=(
            "这个模块提供透明、可解释的公式基准；AI 预测结果会与它并排展示，"
            "避免只有一个无法解释的数字。"
        ),
        highlight="重点：公式基准让 AI 结果具备物理参照",
    ),
    CodeSlide(
        title="随机森林如何完成快速预测",
        code_label="src/pmsm_ai/surrogate.py · ModelBundle.predict() · line 75",
        image_name="07_surrogate_predict.png",
        purpose="按固定特征顺序构造数组，再调用三个随机森林模型预测三个目标。",
        flow=(
            "PMSMDesign → feature_dict() → NumPy 二维数组 "
            "→ 三个模型 predict() → PerformancePrediction"
        ),
        python_points=(
            "feature_names 保证训练和推理的特征顺序完全一致。",
            "np.array([[...]]) 表示“一个样本、多个特征”。",
            "字典推导式一次完成三个目标的预测。",
            "模型包可保存到本地，客户端启动后直接加载。",
        ),
        talking_point=(
            "AI 用于快速方案筛选，但当前训练数据仍是合成解析基线，"
            "不能替代 Maxwell/JMAG 有限元或样机实测。"
        ),
        highlight="重点：当前是快速代理模型，不是最终工程验证工具",
    ),
)

STARTUP_SLIDE = CodeSlideTwoImages(
    title="程序从哪里启动、窗口怎样持续运行",
    first_label="① 入口模块：src/pmsm_ai/__main__.py · line 1",
    first_image="01_entry.png",
    second_label="② 主程序：src/pmsm_ai/app.py · main() · line 324",
    second_image="02_app_main.png",
    purpose="入口文件把启动权交给 app.main；main() 创建 Qt 应用和主窗口。",
    flow="EXE / python -m pmsm_ai → __main__.py → main() → QApplication → MainWindow → exec()",
    python_points=(
        "import 从其他模块导入函数。",
        "if __name__ == '__main__' 只在直接运行时执行。",
        "QApplication 管理 GUI 事件和界面资源。",
        "exec() 进入事件循环，持续等待用户操作。",
    ),
    talking_point=(
        "这是程序总开关。窗口显示后不会立即退出，而是在事件循环中等待客户填写参数、"
        "点击预测和更新趋势。"
    ),
)


def _set_font(run: object, name: str) -> None:
    run.font.name = name
    r_pr = run._r.get_or_add_rPr()
    east_asian = r_pr.find(qn("a:ea"))
    if east_asian is None:
        east_asian = r_pr.makeelement(qn("a:ea"), {})
        r_pr.append(east_asian)
    east_asian.set("typeface", name)


def _style_run(
    run: object,
    *,
    size: float,
    color: RGBColor,
    bold: bool = False,
    font_name: str = "Microsoft YaHei",
) -> None:
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    _set_font(run, font_name)


def _add_text(
    slide: object,
    text: str,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    size: float,
    color: RGBColor = INK,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    font_name: str = "Microsoft YaHei",
    margin: float = 0.04,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
) -> object:
    box = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    frame = box.text_frame
    frame.clear()
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_before = Pt(0)
    paragraph.space_after = Pt(0)
    paragraph.line_spacing = 1.08
    run = paragraph.add_run()
    run.text = text
    _style_run(run, size=size, color=color, bold=bold, font_name=font_name)
    return box


def _add_rich_text(
    slide: object,
    paragraphs: list[list[tuple[str, float, RGBColor, bool]]],
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    margin: float = 0.06,
    space_after: float = 4.0,
) -> object:
    box = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    for index, runs in enumerate(paragraphs):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_before = Pt(0)
        paragraph.space_after = Pt(space_after)
        paragraph.line_spacing = 1.05
        for text, size, color, bold in runs:
            run = paragraph.add_run()
            run.text = text
            _style_run(run, size=size, color=color, bold=bold)
    return box


def _add_round_rect(
    slide: object,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    fill: RGBColor,
    line: RGBColor | None = None,
) -> object:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.8)
    shape.shadow.inherit = False
    return shape


def _add_rect(
    slide: object,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    fill: RGBColor,
) -> object:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def _replace_text_preserve_format(shape: object, text: str) -> None:
    paragraph = shape.text_frame.paragraphs[0]
    runs = paragraph.runs
    if not runs:
        run = paragraph.add_run()
    else:
        run = runs[0]
        for extra in runs[1:]:
            extra._r.getparent().remove(extra._r)
    run.text = text


def _add_slide_title(
    slide: object,
    title: str,
    index: int | None,
    page_number: int,
) -> None:
    _add_rect(
        slide,
        x=0.55,
        y=0.29,
        width=0.08,
        height=0.48,
        fill=BLUE,
    )
    _add_text(
        slide,
        (
            "项目背景与总体方案"
            if index is None
            else f"核心技术讲解  {index:02d} / 05"
        ),
        x=0.76,
        y=0.21,
        width=3.8,
        height=0.22,
        size=9,
        color=BLUE,
        bold=True,
    )
    _add_text(
        slide,
        title,
        x=0.76,
        y=0.42,
        width=8.65,
        height=0.42,
        size=23,
        color=DEEP_BLUE,
        bold=True,
    )
    _add_text(
        slide,
        f"{page_number:02d} / 07",
        x=12.45,
        y=7.13,
        width=0.65,
        height=0.2,
        size=8,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )


def _add_picture_contain(
    slide: object,
    image_path: Path,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
) -> float:
    with Image.open(image_path) as image:
        image_width, image_height = image.size
    image_aspect = image_width / image_height
    box_aspect = width / height
    if image_aspect >= box_aspect:
        display_width = width
        display_height = width / image_aspect
    else:
        display_height = height
        display_width = height * image_aspect
    display_x = x + (width - display_width) / 2
    display_y = y + (height - display_height) / 2
    picture = slide.shapes.add_picture(
        str(image_path),
        Inches(display_x),
        Inches(display_y),
        width=Inches(display_width),
        height=Inches(display_height),
    )
    picture.line.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    picture.line.width = Pt(0.8)
    return display_y + display_height


def _delete_slide(prs: Presentation, slide: object) -> None:
    slide_id = slide.slide_id
    for slide_id_element in list(prs.slides._sldIdLst):
        if int(slide_id_element.id) != slide_id:
            continue
        relationship_id = slide_id_element.rId
        prs.part.drop_rel(relationship_id)
        prs.slides._sldIdLst.remove(slide_id_element)
        return
    raise RuntimeError(f"Slide id {slide_id} not found")


def _update_cover(slide: object) -> None:
    title_shape = slide.shapes[2]
    date_shape = slide.shapes[1]
    _replace_text_preserve_format(
        title_shape,
        "表贴式永磁同步电机 AI 快速设计助手",
    )
    _replace_text_preserve_format(date_shape, "日期：2026-11-22")
    date_shape.left = Inches(4.85)
    date_shape.width = Inches(3.65)
    date_run = date_shape.text_frame.paragraphs[0].runs[0]
    date_run.font.size = Pt(14)
    _add_text(
        slide,
        "课程项目答辩 · Python / PyQt6 / 随机森林",
        x=2.0,
        y=5.24,
        width=9.35,
        height=0.28,
        size=12,
        color=MUTED,
        align=PP_ALIGN.CENTER,
    )


def _add_body_page_header(slide: object) -> None:
    # Slides 3–8 already contain the fixed blue line and SDJU logo.
    pass


def _build_background_slide(slide: object) -> None:
    _add_body_page_header(slide)
    _add_slide_title(slide, "项目背景与核心目标", None, 2)

    _add_round_rect(
        slide,
        x=0.55,
        y=1.22,
        width=5.45,
        height=1.35,
        fill=PALE_AMBER,
        line=RGBColor(0xEF, 0xDC, 0xB8),
    )
    _add_text(
        slide,
        "现状痛点",
        x=0.82,
        y=1.42,
        width=1.2,
        height=0.3,
        size=13,
        color=AMBER,
        bold=True,
    )
    _add_text(
        slide,
        "Maxwell / JMAG 精度高，但参数化建模与求解耗时，前期方案筛选速度慢。",
        x=1.95,
        y=1.37,
        width=3.72,
        height=0.76,
        size=13.5,
        color=INK,
        valign=MSO_ANCHOR.MIDDLE,
    )

    _add_round_rect(
        slide,
        x=0.55,
        y=2.76,
        width=5.45,
        height=1.45,
        fill=PALE_GREEN,
        line=RGBColor(0xCD, 0xE7, 0xDA),
    )
    _add_text(
        slide,
        "本作品方案",
        x=0.82,
        y=3.02,
        width=1.4,
        height=0.3,
        size=13,
        color=GREEN,
        bold=True,
    )
    _add_text(
        slide,
        "客户输入关键参数 → 图形界面校验 → 本地 AI 模型快速预测转矩、脉动与效率。",
        x=1.95,
        y=2.93,
        width=3.72,
        height=0.95,
        size=13.5,
        color=INK,
        valign=MSO_ANCHOR.MIDDLE,
    )

    steps = (
        ("参数输入", "客户填写关键设计点"),
        ("规则校验", "拦截不合理几何"),
        ("AI 预测", "秒级输出性能结果"),
        ("趋势分析", "公式 / AI 曲线对照"),
    )
    start_x = 0.6
    widths = 1.23
    gap = 0.18
    for index, (heading, detail) in enumerate(steps):
        x = start_x + index * (widths + gap)
        _add_round_rect(
            slide,
            x=x,
            y=4.62,
            width=widths,
            height=0.86,
            fill=LIGHT_BLUE,
            line=BORDER,
        )
        _add_text(
            slide,
            heading,
            x=x + 0.06,
            y=4.72,
            width=widths - 0.12,
            height=0.25,
            size=11,
            color=BLUE,
            bold=True,
            align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide,
            detail,
            x=x + 0.05,
            y=5.03,
            width=widths - 0.1,
            height=0.27,
            size=8.5,
            color=MUTED,
            align=PP_ALIGN.CENTER,
        )

    chips = (
        ("便捷", "两级参数界面"),
        ("快速", "本地模型推理"),
        ("预测", "转矩 / 脉动 / 效率"),
    )
    for index, (title, subtitle) in enumerate(chips):
        x = 0.82 + index * 1.72
        _add_round_rect(
            slide,
            x=x,
            y=5.82,
            width=1.48,
            height=0.78,
            fill=BLUE,
        )
        _add_text(
            slide,
            title,
            x=x,
            y=5.91,
            width=1.48,
            height=0.27,
            size=15,
            color=WHITE,
            bold=True,
            align=PP_ALIGN.CENTER,
        )
        _add_text(
            slide,
            subtitle,
            x=x,
            y=6.24,
            width=1.48,
            height=0.2,
            size=8.2,
            color=RGBColor(0xDC, 0xE9, 0xFF),
            align=PP_ALIGN.CENTER,
        )

    _add_picture_contain(
        slide,
        APP_SCREENSHOT,
        x=6.45,
        y=1.27,
        width=6.18,
        height=4.18,
    )
    _add_text(
        slide,
        "五种表贴式拓扑 · 客户关键参数输入 · 公式与 AI 同步对照",
        x=6.45,
        y=5.55,
        width=6.18,
        height=0.32,
        size=10.5,
        color=MUTED,
        align=PP_ALIGN.CENTER,
    )


def _build_code_slide(
    slide: object,
    content: CodeSlide,
    *,
    index: int,
    page_number: int,
) -> None:
    _add_body_page_header(slide)
    _add_slide_title(slide, content.title, index, page_number)
    _add_round_rect(
        slide,
        x=0.52,
        y=1.18,
        width=8.18,
        height=5.82,
        fill=PALE_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        content.code_label,
        x=0.78,
        y=1.36,
        width=7.65,
        height=0.24,
        size=9,
        color=BLUE,
        bold=True,
    )
    _add_picture_contain(
        slide,
        CODE_DIR / content.image_name,
        x=0.76,
        y=1.7,
        width=7.7,
        height=3.65,
    )
    _add_round_rect(
        slide,
        x=0.78,
        y=5.58,
        width=7.66,
        height=0.88,
        fill=WHITE,
        line=BORDER,
    )
    _add_text(
        slide,
        content.highlight,
        x=0.98,
        y=5.76,
        width=7.25,
        height=0.44,
        size=13,
        color=BLUE,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )

    _add_round_rect(
        slide,
        x=8.88,
        y=1.18,
        width=3.92,
        height=5.82,
        fill=WHITE,
        line=BORDER,
    )
    _add_rect(
        slide,
        x=8.88,
        y=1.18,
        width=0.08,
        height=5.82,
        fill=BLUE,
    )
    _add_rich_text(
        slide,
        [
            [("这段代码负责", 11, BLUE, True)],
            [(content.purpose, 12.5, INK, True)],
            [("执行链", 10.5, BLUE, True)],
            [(content.flow, 10.2, MUTED, False)],
            [("需要看懂的 Python", 10.5, BLUE, True)],
            *[
                [("• ", 10.5, BLUE, True), (point, 10.4, INK, False)]
                for point in content.python_points
            ],
        ],
        x=9.12,
        y=1.42,
        width=3.4,
        height=4.55,
        space_after=3.2,
    )
    _add_round_rect(
        slide,
        x=9.12,
        y=5.83,
        width=3.42,
        height=0.83,
        fill=LIGHT_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        "答辩一句话：",
        x=9.26,
        y=5.91,
        width=1.1,
        height=0.2,
        size=9,
        color=BLUE,
        bold=True,
    )
    _add_text(
        slide,
        content.talking_point,
        x=9.26,
        y=6.12,
        width=3.12,
        height=0.42,
        size=8.8,
        color=INK,
    )


def _build_startup_slide(slide: object, page_number: int = 3) -> None:
    _add_body_page_header(slide)
    _add_slide_title(slide, STARTUP_SLIDE.title, 1, page_number)
    _add_round_rect(
        slide,
        x=0.52,
        y=1.18,
        width=8.18,
        height=5.82,
        fill=PALE_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        STARTUP_SLIDE.first_label,
        x=0.78,
        y=1.34,
        width=7.6,
        height=0.22,
        size=9,
        color=BLUE,
        bold=True,
    )
    _add_picture_contain(
        slide,
        CODE_DIR / STARTUP_SLIDE.first_image,
        x=0.78,
        y=1.58,
        width=7.58,
        height=1.08,
    )
    _add_text(
        slide,
        STARTUP_SLIDE.second_label,
        x=0.78,
        y=2.9,
        width=7.6,
        height=0.22,
        size=9,
        color=BLUE,
        bold=True,
    )
    _add_picture_contain(
        slide,
        CODE_DIR / STARTUP_SLIDE.second_image,
        x=0.78,
        y=3.15,
        width=7.58,
        height=3.25,
    )

    _add_round_rect(
        slide,
        x=8.88,
        y=1.18,
        width=3.92,
        height=5.82,
        fill=WHITE,
        line=BORDER,
    )
    _add_rect(
        slide,
        x=8.88,
        y=1.18,
        width=0.08,
        height=5.82,
        fill=BLUE,
    )
    _add_rich_text(
        slide,
        [
            [("这段代码负责", 11, BLUE, True)],
            [(STARTUP_SLIDE.purpose, 12.5, INK, True)],
            [("执行链", 10.5, BLUE, True)],
            [(STARTUP_SLIDE.flow, 10.2, MUTED, False)],
            [("需要看懂的 Python", 10.5, BLUE, True)],
            *[
                [("• ", 10.5, BLUE, True), (point, 10.4, INK, False)]
                for point in STARTUP_SLIDE.python_points
            ],
        ],
        x=9.12,
        y=1.42,
        width=3.4,
        height=4.55,
        space_after=3.2,
    )
    _add_round_rect(
        slide,
        x=9.12,
        y=5.83,
        width=3.42,
        height=0.83,
        fill=LIGHT_BLUE,
        line=BORDER,
    )
    _add_text(
        slide,
        "答辩一句话：",
        x=9.26,
        y=5.91,
        width=1.1,
        height=0.2,
        size=9,
        color=BLUE,
        bold=True,
    )
    _add_text(
        slide,
        STARTUP_SLIDE.talking_point,
        x=9.26,
        y=6.12,
        width=3.12,
        height=0.42,
        size=8.8,
        color=INK,
    )


def main() -> int:
    if not TEMPLATE_PATH.is_file():
        raise FileNotFoundError(f"固定模板不存在：{TEMPLATE_PATH}")
    if not APP_SCREENSHOT.is_file():
        raise FileNotFoundError(f"界面截图不存在：{APP_SCREENSHOT}")
    for content in CODE_SLIDES:
        if not (CODE_DIR / content.image_name).is_file():
            raise FileNotFoundError(CODE_DIR / content.image_name)
    if not (CODE_DIR / STARTUP_SLIDE.first_image).is_file():
        raise FileNotFoundError(CODE_DIR / STARTUP_SLIDE.first_image)
    if not (CODE_DIR / STARTUP_SLIDE.second_image).is_file():
        raise FileNotFoundError(CODE_DIR / STARTUP_SLIDE.second_image)

    prs = Presentation(str(TEMPLATE_PATH))
    if len(prs.slides) < 8:
        raise RuntimeError("固定模板页面数量不足")

    cover_slide = prs.slides[0]
    body_slides = [prs.slides[index] for index in (2, 3, 4, 5, 6, 7)]
    kept_slides = [cover_slide, *body_slides]
    kept_ids = {slide.slide_id for slide in kept_slides}
    for slide in list(prs.slides):
        if slide.slide_id not in kept_ids:
            _delete_slide(prs, slide)

    _update_cover(cover_slide)
    _build_background_slide(body_slides[0])
    _build_startup_slide(body_slides[1], page_number=3)
    for relative_index, (slide, content) in enumerate(
        zip(body_slides[2:], CODE_SLIDES, strict=True),
        start=2,
    ):
        _build_code_slide(
            slide,
            content,
            index=relative_index,
            page_number=relative_index + 2,
        )

    output_path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUTPUT_PATH
    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.core_properties.title = "表贴式永磁同步电机 AI 快速设计助手"
    prs.core_properties.subject = "7 页课程项目答辩"
    prs.core_properties.author = "徐瑞宏"
    prs.save(output_path)
    print(f"PPT: {output_path}")
    print(f"Slides: {len(prs.slides)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
