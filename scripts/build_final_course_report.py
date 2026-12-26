"""Build the final 3500-5000 character course paper from the school template."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = PROJECT_ROOT.parent / "course-paper-template.docx"
OUTPUT_PATH = PROJECT_ROOT.parent / "表贴式永磁同步电机 AI 快速设计助手-期末课程论文报告.docx"
FIGURE_PATH = (
    PROJECT_ROOT.parent
    / "PMSM-Python-Code-Walkthrough-assets"
    / "app-trend.png"
)

TITLE = "表贴式永磁同步电机 AI 快速设计助手"
BLACK = RGBColor(0, 0, 0)

# Filled again after the first rendering pass determines the real page numbers.
TOC_PAGES = {
    "1 引言": 5,
    "1.1 研究背景与意义": 5,
    "1.2 国内外研究现状": 6,
    "2 算法原理与数学模型": 7,
    "2.1 表贴式PMSM解析模型": 7,
    "2.2 随机森林代理模型": 8,
    "2.3 合成数据与FEA校准框架": 9,
    "3 Python实现方案": 10,
    "3.1 开发环境与模块架构": 10,
    "3.2 主流程与图形界面": 11,
    "3.3 核心预测实现": 12,
    "4 仿真实验与结果分析": 13,
    "4.1 实验设置": 13,
    "4.2 结果与讨论": 13,
    "5 结论与展望": 16,
    "参考文献": 17,
}

ABSTRACT = (
    "针对表贴式永磁同步电机在前期方案筛选中依赖Maxwell、JMAG等有限元软件、"
    "参数化建模与求解周期较长的问题，本文设计并实现了一套基于Python的AI快速"
    "设计助手。系统支持4极6槽、6极9槽、8极12槽、8极18槽和10极12槽五种表贴式"
    "拓扑，将客户常用参数与高级电气、机械参数分层输入；采用降阶解析模型计算"
    "气隙磁密、永磁磁链、平均转矩、损耗和效率，并生成受几何约束与功率范围约束"
    "的25000条合成样本；以16个原始参数、5个拓扑特征和7个物理派生量构成28维"
    "特征，分别训练转矩、转矩脉动和效率三个随机森林回归模型。软件基于Python "
    "3.11和PyQt6实现参数校验、性能预测、公式基准对照、参数扫描、后台训练、"
    "模型评估和趋势可视化，并可构建Windows便携版。结果表明，随机森林能够较好"
    "地复现合成解析生成器；但当前仍未完成有效的Maxwell参考库与样机实测，因此"
    "结果适用于快速方案筛选和趋势分析，不能替代正式工程验证。"
)

KEYWORDS = "Python；永磁同步电机；随机森林；PyQt6；有限元校准"

BODY = {
    "1 引言": [
        (
            "1.1 研究背景与意义",
            [
                "永磁同步电机具有转矩密度高、效率高、控制性能好等特点，广泛应用于"
                "伺服驱动、新能源汽车、机器人和工业自动化等场景。表贴式永磁同步"
                "电机将永磁体布置在转子表面，结构清晰，适合作为电机设计教学和前期"
                "方案筛选对象。其输出性能同时受槽极配合、定子尺寸、气隙、磁钢厚度、"
                "绕组匝数、电流、转速以及电流角等因素影响，设计空间具有明显的多变量"
                "和非线性特征。",
                "Maxwell、JMAG等有限元软件能够较细致地求解电磁场，但建立参数化模型、"
                "生成网格和迭代求解需要较长时间，难以满足客户在概念设计阶段快速比较"
                "多个方案的需求。本文并不试图在客户端复现完整有限元求解，而是利用"
                "Python构建轻量化图形界面，并在离线阶段完成数据生成和模型训练，使"
                "客户端只加载本地模型即可快速输出转矩、转矩脉动和效率。该方案强调"
                "便捷、快速和可解释，为后续引入真正的Maxwell/JMAG样本提供统一接口。",
            ],
        ),
        (
            "1.2 国内外研究现状",
            [
                "目前电机性能计算主要采用有限元法、等效磁路法、响应面法和数据驱动代理"
                "模型。有限元法精度较高，但计算成本高；等效磁路与解析模型计算速度快，"
                "却包含饱和、谐波和端部效应等简化。随机森林由Breiman提出[1]，通过"
                "多棵决策树降低单树方差，在中小规模表格数据上具有稳定性好、无需复杂"
                "特征缩放等优点。Scikit-learn提供了完整实现和统一评估接口[2]，便于"
                "构建可复现实验。",
                "在电机工程中，唐任远[3]和Krishnan[4]对永磁电机磁路、转矩和损耗关系"
                "进行了系统总结。本文结合这些基础关系，将解析模型作为标签生成器和在线"
                "物理解释基准，将随机森林作为快速代理模型；同时建立Maxwell/PyAEDT"
                "自动化与保留集校准框架，为后续提高可信度保留清晰路径。",
                "从工程应用看，现有研究并非缺少高精度工具，而是缺少面向早期沟通的"
                "轻量化入口。客户通常只掌握拓扑、主要尺寸和工作点，难以提供完整槽型、"
                "材料曲线与绕组排布；若每次都启动完整有限元流程，方案比较周期会被"
                "建模与后处理占用。因此，本作品选择“先快速筛选、再对候选方案开展"
                "精细仿真”的流程，并将客户常用参数与高级参数分开，使软件能够先完成"
                "合法性检查、数量级估计和趋势判断，再进行后续FEA验证。",
            ],
        ),
    ],
    "2 算法原理与数学模型": [
        (
            "2.1 表贴式PMSM解析模型",
            [
                "解析模型首先根据永磁体剩磁、磁钢厚度、气隙、槽口宽度和转子轭厚计算"
                "气隙磁密。为描述磁路工作点，采用简化磁路表达：",
            ],
        ),
        (
            "2.2 随机森林代理模型",
            [
                "设电机设计向量为X，性能目标为Y=[T，Tr，η]。直接使用公式时，非线性"
                "设计关系需要逐项计算；随机森林则学习输入特征到三个目标的映射。每棵"
                "决策树在训练样本中随机抽样，并在节点分裂时随机选择部分特征，最终"
                "预测值是全部回归树叶节点结果的平均值。该机制能够降低单棵树对局部"
                "样本的敏感性，适合当前以参数、拓扑和物理量为特征的表格数据。",
                "模型输入共28维：16个原始设计参数、5个槽极拓扑one-hot特征以及7个"
                "物理派生量。7个派生量包括气隙磁密、永磁磁链、电频率、机械角速度、"
                "转子直径、转子质量与电压利用率。转矩、转矩脉动和效率分别训练一个"
                "随机森林回归器，以输出字典统一管理，并固定feature_names保证训练与"
                "推理顺序一致。模型采用独立测试集的R²、平均绝对误差MAE和均方根误差"
                "RMSE评价，R²越接近1、MAE与RMSE越小表示对当前生成器的拟合越好。",
                "随机森林的优势在于非线性表达、对异常值较稳健、无需GPU且可输出特征"
                "重要性；但它不会自动外推训练范围，预测结果也不能超出数据覆盖的物理"
                "边界。因此软件在轴功率超出300—3500 W时将AI点标记为不可用，并用"
                "解析公式维持趋势参考。",
            ],
        ),
        (
            "2.3 合成数据与FEA校准框架",
            [
                "数据生成采用拉丁超立方采样，在每种拓扑的参数下界和上界之间均匀覆盖"
                "设计空间，再依次执行几何约束、功率范围、整数参数和拓扑合法性检查。"
                "每种拓扑生成5000条，共25000条样本，按拓扑分层划分为训练集、验证集"
                "和测试集。数据标签来自解析公式，因此当前R²只说明随机森林对合成生成"
                "器的拟合能力，不能直接解释为真实电机精度。",
                "为提升可信度，项目建立了Maxwell/PyAEDT自动化、断点续跑、失败日志"
                "和校准接口，并生成100点参考计划，其中每拓扑20点，75点为校准集、"
                "25点为独立保留集。只有有效样本全部满足三相电流平衡、转矩稳定和损耗"
                "数量级合理后，才能用于训练修正和保留集验证。由于当前参数化模板尚未"
                "全部通过质量检查，正式参考库尚未完成，界面和论文均明确保留“未FEA"
                "校准”的状态标识。",
            ],
        ),
    ],
    "3 Python实现方案": [
        (
            "3.1 开发环境与模块架构",
            [
                "项目采用Python 3.11环境，核心依赖包括NumPy、pandas、SciPy、"
                "scikit-learn、Matplotlib、PyQt6和joblib；打包阶段使用PyInstaller。"
                "NumPy支持数组与机器学习输入，pandas负责表格数据，scikit-learn负责"
                "分层划分、随机森林和误差指标，PyQt6完成图形界面，Matplotlib绘制公式"
                "与AI曲线。相关工具库的设计分别见NumPy和Matplotlib文献[5][6]。",
                "代码按照层次拆分：domain.py定义PMSMDesign及参数校验；analytical.py"
                "负责解析公式和物理派生特征；dataset.py生成数据；surrogate.py训练、"
                "保存和调用随机森林；service.py组织公式与AI服务；ui目录实现主窗口、"
                "结果卡片和趋势图；paths.py区分源码与冻结便携版的资源路径。该结构将"
                "界面、规则、算法和文件路径分开，便于测试和后续扩展。",
            ],
        ),
        (
            "3.2 主流程与图形界面",
            [
                "__main__.py作为模块入口调用app.main，后者创建QApplication和"
                "MainWindow并进入事件循环。界面将参数划分为基础参数和高级参数：基础"
                "页包含拓扑、定子内外径、铁芯长度、气隙、磁钢厚度、每相匝数和电流、"
                "转速；高级页进一步包含电流角、剩磁、相电阻、相电感、母线电压及机械"
                "结构参数。每个输入行同时显示数值范围，拓扑和转速变化时自动计算电"
                "频率fe=p×n/60。",
                "点击预测后，current_design()读取Qt输入控件，以字典values组织参数，"
                "通过**values创建PMSMDesign并调用validate()。校验过程同时收集多个"
                "错误，包括参数范围、定子内外径差、转轴与转子轭的可用空间、整数类型"
                "以及拓扑名称。合法对象随后进入PredictionService.predict，界面同时"
                "显示随机森林预测和解析公式基准。",
                "参数扫描固定其他输入，只改变一个参数，并通过TrendPlotCanvas绘制"
                "公式实线和AI虚线。模型训练放在TrainingWorker与QThread中，使用进度、"
                "完成和失败信号反馈主线程，避免长时间训练使窗口失去响应。趋势图以"
                "NaN保留不可行断点，纵轴从零开始，并在主要刻度节点标注AI数值。",
            ],
        ),
        (
            "3.3 核心预测实现",
            [
                "下列代码展示了ModelBundle.predict的核心过程。模型首先构造物理派生"
                "特征，将字典转换为按feature_names排序的二维数组，再分别调用三个"
                "随机森林，最后返回统一的PerformancePrediction对象。",
            ],
        ),
    ],
    "4 仿真实验与结果分析": [
        (
            "4.1 实验设置",
            [
                "实验使用五种槽极拓扑各5000条，总计25000条合成样本。特征为16个"
                "原始参数、5个拓扑one-hot编码和7个派生量，共28维；目标为平均转矩、"
                "转矩脉动和效率。数据按拓扑分层进行70%/15%/15%划分。随机森林使用"
                "200棵回归树，最大深度18，叶节点最小样本数3，随机种子42，并固定"
                "特征顺序保存为本地模型包。",
                "模型评估使用独立测试集。R²用于衡量解释目标波动的能力，MAE表示"
                "平均绝对偏差，RMSE会放大大误差的影响。由于目标单位和量级不同，转矩"
                "误差以N·m表示，转矩脉动和效率误差以百分点表示。",
            ],
        ),
        (
            "4.2 结果与讨论",
            [
                "表1列出各拓扑的独立测试集R²。五种拓扑的转矩R²约为0.9713—0.9871，"
                "转矩脉动R²为0.9645—0.9670，效率R²为0.9655—0.9811；总体MAE分别"
                "为0.1051 N·m、0.0843个百分点和0.9542个百分点。结果表明随机森林"
                "能够较稳定地学习解析生成器的非线性关系，固定随机种子也使结果可以"
                "复现。",
                "图1展示了软件主界面、参数范围、电频率以及效率随转速变化的公式—AI"
                "对照曲线。在1000—4000 rpm范围内，解析曲线从约78%上升至92%附近，"
                "AI曲线在训练功率覆盖区内与公式保持相近趋势；低转速时轴功率低于"
                "300 W，AI点不显示，体现了训练域约束。参数扫描中出现断点时，界面"
                "不会把不可行区间误连为连续曲线。",
                "需要强调，R²较高并不等于达到实际电机或Maxwell软件的工程精度。当前"
                "样本标签全部来自合成解析公式，模型只能证明数据处理、特征构建、"
                "训练与部署链条是自洽的。项目已完成41项自动化测试、便携版隔离启动"
                "测试和模型缺失/损坏恢复测试，但真正的精度提升仍取决于完整Maxwell"
                "参考库和样机实测。",
                "参数扫描进一步说明了解释原则的重要性。单参数扫描程序固定其他输入，"
                "只改变用户选择的一项参数，并把几何不可行点和超出训练功率范围的点"
                "保留为空值。若直接把无效点删除，绘图程序可能跨越不可行区间连接"
                "两侧结果，造成虚假的连续变化；使用断点后，客户可以同时看到解析"
                "趋势、AI覆盖范围及其差异。该处理虽然不提高单点模型精度，却能避免"
                "把代理模型误差误解为电机物理规律，也体现了软件结果的可追溯性。",
            ],
        ),
    ],
    "5 结论与展望": [
        (
            "",
            [
                "本文围绕表贴式永磁同步电机前期方案筛选问题，完成了一套Python图形"
                "化快速设计助手。系统实现了五种拓扑的参数输入、统一校验、解析公式"
                "计算、随机森林三目标预测、参数扫描、后台训练、模型指标展示和"
                "Windows便携化；解析模型与AI结果并列显示，使预测既快速又具有物理"
                "参照。当前随机森林对合成解析生成器的拟合较好，验证了从数据生成到"
                "客户端部署的完整技术路线。",
                "本作品仍存在数据和模型边界：尚未完成有效Maxwell参考库与样机实测，"
                "解析公式对饱和、温度、谐波、端部效应和逆变器损耗进行了简化，参数"
                "范围之外也不能外推。后续将先打通三相平衡的参数化Maxwell模板，执行"
                "100点FEA采样并利用75点校准、25点独立保留完成校准验证；再结合实测"
                "数据和多目标优化，把当前快速筛选工具发展为可追溯、可比较的电机"
                "代理设计平台。",
            ],
        ),
    ],
}

REFERENCES = [
    "Breiman L. Random forests[J]. Machine Learning, 2001, 45(1): 5-32.",
    (
        "Pedregosa F, Varoquaux G, Gramfort A, et al. Scikit-learn: Machine "
        "learning in Python[J]. Journal of Machine Learning Research, 2011, "
        "12: 2825-2830."
    ),
    "唐任远. 现代永磁电机理论与设计[M]. 北京: 机械工业出版社, 2016.",
    (
        "Krishnan R. Permanent Magnet Synchronous and Brushless DC Motor "
        "Drives[M]. Boca Raton: CRC Press, 2010."
    ),
    (
        "Harris C R, Millman K J, van der Walt S J, et al. Array programming "
        "with NumPy[J]. Nature, 2020, 585(7825): 357-362."
    ),
    (
        "Hunter J D. Matplotlib: A 2D graphics environment[J]. Computing in "
        "Science & Engineering, 2007, 9(3): 90-95."
    ),
]

CODE_LINES = [
    "def predict(self, design: PMSMDesign) -> PerformancePrediction:",
    "    analytical = AnalyticalPMSMModel()",
    "    features = analytical.feature_dict(design)",
    "    vector = np.array(",
    "        [[features[name] for name in self.feature_names]],",
    "        dtype=float,",
    "    )",
    "    predictions = {",
    "        target: float(self.models[target].predict(vector)[0])",
    "        for target in OUTPUT_COLUMNS",
    "    }",
    "    return PerformancePrediction(",
    '        torque_nm=predictions["torque_nm"],',
    '        torque_ripple_pct=predictions["torque_ripple_pct"],',
    '        efficiency_pct=predictions["efficiency_pct"],',
    "    )",
]


def _set_run_font(
    run: object,
    *,
    east_asia: str = "宋体",
    western: str = "Times New Roman",
    size: float = 14,
    bold: bool = False,
    color: RGBColor = BLACK,
) -> None:
    run.font.name = western
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    r_pr = run._r.get_or_add_rPr()
    fonts = r_pr.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, fonts)
    fonts.set(qn("w:ascii"), western)
    fonts.set(qn("w:hAnsi"), western)
    fonts.set(qn("w:eastAsia"), east_asia)


def _remove_run_color_and_set_size(text_node: object, size_half_points: int) -> None:
    run = text_node.getparent()
    while run is not None and run.tag != qn("w:r"):
        run = run.getparent()
    if run is None:
        return
    r_pr = run.get_or_add_rPr()
    color = r_pr.find(qn("w:color"))
    if color is None:
        color = OxmlElement("w:color")
        r_pr.append(color)
    color.set(qn("w:val"), "000000")
    for tag in ("w:sz", "w:szCs"):
        element = r_pr.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            r_pr.append(element)
        element.set(qn("w:val"), str(size_half_points))


def _fill_cover_fields(doc: Document) -> None:
    for textbox in doc.element.body.iter(qn("w:txbxContent")):
        nodes = list(textbox.iter(qn("w:t")))
        if len(nodes) < 90 or "上海电机学院" not in (nodes[0].text or ""):
            continue
        nodes[21].text = ""
        nodes[22].text = ""
        nodes[23].text = TITLE
        nodes[24].text = ""
        _remove_run_color_and_set_size(nodes[23], 18)
        nodes[37].text = "  电气工程"
        nodes[46].text = "  永磁同步电机设计"
        nodes[53].text = "   徐瑞宏"
        nodes[61].text = "   刘老师"
        for index in (38, 39, 40, 41, 42, 43, 44, 47, 48, 49, 50, 54, 55, 56, 57, 58):
            nodes[index].text = ""
        nodes[62].text = ""
        nodes[63].text = ""
        nodes[64].text = ""
        nodes[65].text = ""
        nodes[66].text = ""
        nodes[71].text = "12"
        nodes[73].text = "1"
        nodes[78].text = "12"
        nodes[80].text = "31"
        nodes[86].text = "12"
        nodes[88].text = "26"


def _replace_cell_text(cell: object, text: str, size: float = 11) -> None:
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if paragraph.runs:
        run = paragraph.runs[0]
        for extra in paragraph.runs[1:]:
            extra._r.getparent().remove(extra._r)
    else:
        run = paragraph.add_run()
    run.text = text
    _set_run_font(run, size=size, bold=False)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def _fill_taskbook_table(doc: Document) -> None:
    table = doc.tables[0]
    for row_index, text in (
        (1, TITLE),
        (2, "2026年12月1日—2026年12月31日"),
    ):
        unique_cells = []
        seen = set()
        for cell in table.rows[row_index].cells:
            key = id(cell._tc)
            if key not in seen:
                seen.add(key)
                unique_cells.append(cell)
        target = unique_cells[-1]
        _replace_cell_text(target, text, size=10.5 if row_index == 1 else 10)


def _remove_template_body(doc: Document) -> None:
    body = doc.element.body
    taskbook_table = doc.tables[0]._element
    children = list(body)
    table_index = children.index(taskbook_table)
    for child in children[table_index + 1 :]:
        if child.tag == qn("w:sectPr"):
            continue
        body.remove(child)


def _format_paragraph(
    paragraph: object,
    *,
    first_line_indent: bool = True,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_after: float = 6,
) -> None:
    paragraph.alignment = align
    fmt = paragraph.paragraph_format
    fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    fmt.line_spacing = 1.25
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(space_after)
    fmt.first_line_indent = Cm(0.99) if first_line_indent else Cm(0)


def _add_body_paragraph(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    _format_paragraph(paragraph)
    run = paragraph.add_run(text)
    _set_run_font(run)


def _add_heading(doc: Document, text: str, level: int) -> None:
    paragraph = doc.add_paragraph(style=f"Heading {level}")
    paragraph.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    )
    fmt = paragraph.paragraph_format
    fmt.keep_with_next = True
    fmt.space_before = Pt(11 if level == 1 else 6)
    fmt.space_after = Pt(8 if level == 1 else 3)
    run = paragraph.add_run(text)
    _set_run_font(
        run,
        east_asia="宋体",
        size=18 if level == 1 else 15,
        bold=True,
    )


def _add_centered_title(doc: Document, text: str, size: float = 18) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(12)
    run = paragraph.add_run(text)
    _set_run_font(run, size=size)


def _add_abstract(doc: Document) -> None:
    _add_centered_title(doc, "摘 要", 18)
    paragraph = doc.add_paragraph()
    _format_paragraph(paragraph)
    run = paragraph.add_run(ABSTRACT)
    _set_run_font(run)
    keywords = doc.add_paragraph()
    _format_paragraph(keywords, first_line_indent=False)
    label = keywords.add_run("关键词：")
    _set_run_font(label, bold=True)
    content = keywords.add_run(KEYWORDS)
    _set_run_font(content)


def _add_toc_entry(doc: Document, text: str, page: int, level: int) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(0 if level == 1 else 0.74)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.line_spacing = 1.1
    tab_stops = paragraph.paragraph_format.tab_stops
    tab_stops.add_tab_stop(
        Inches(6.05),
        WD_TAB_ALIGNMENT.RIGHT,
        WD_TAB_LEADER.DOTS,
    )
    run = paragraph.add_run(f"{text}\t{page}")
    _set_run_font(run, size=11.5, bold=level == 1)


def _add_toc(doc: Document) -> None:
    _add_centered_title(doc, "目 录", 18)
    for text, page in TOC_PAGES.items():
        level = 1 if re.match(r"^\d+\s|^参考文献$", text) else 2
        _add_toc_entry(doc, text, page, level)


def _math_run(text: str) -> str:
    return f"<m:r><m:t>{text}</m:t></m:r>"


def _math_sub(base: str, subscript: str) -> str:
    return (
        "<m:sSub><m:e>"
        + _math_run(base)
        + "</m:e><m:sub>"
        + _math_run(subscript)
        + "</m:sub></m:sSub>"
    )


def _math_frac(numerator: str, denominator: str) -> str:
    return f"<m:f><m:num>{numerator}</m:num><m:den>{denominator}</m:den></m:f>"


def _add_equation(doc: Document, body_xml: str, number: int) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(4)
    math = parse_xml(
        '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/'
        '2006/math">'
        + body_xml
        + "</m:oMath>"
    )
    paragraph._p.append(math)
    label = paragraph.add_run(f"    ({number})")
    _set_run_font(label)


def _add_body(doc: Document) -> None:
    for chapter, subsections in BODY.items():
        _add_heading(doc, chapter, 1)
        for subsection, paragraphs in subsections:
            if subsection:
                _add_heading(doc, subsection, 2)
            for paragraph in paragraphs:
                _add_body_paragraph(doc, paragraph)
                if subsection == "2.1 表贴式PMSM解析模型" and paragraph.startswith(
                    "解析模型首先"
                ):
                    b_sub = _math_sub("B", "δ")
                    br_sub = _math_sub("B", "r")
                    hm_sub = _math_sub("h", "m")
                    mur_sub = _math_sub("μ", "r")
                    ks_sub = _math_sub("k", "s")
                    _add_equation(
                        doc,
                        b_sub
                        + _math_run("=")
                        + _math_frac(
                            br_sub + hm_sub,
                            hm_sub
                            + _math_run("+")
                            + mur_sub
                            + _math_run("g")
                            + ks_sub,
                        ),
                        1,
                    )
                    _add_body_paragraph(
                        doc,
                        "其中，Bδ为气隙磁密，Br为永磁体剩磁，hm为磁钢厚度，g为"
                        "气隙长度，μr为相对磁导率，ks为饱和修正和卡特系数形成的"
                        "等效系数。每极面积与极距、铁芯长度相关，永磁磁链可写成：",
                    )
                    _add_equation(
                        doc,
                        _math_sub("ψ", "f")
                        + _math_run("=")
                        + _math_sub("k", "w")
                        + _math_run("N")
                        + b_sub
                        + _math_sub("A", "p")
                        + _math_sub("K", "stack"),
                        2,
                    )
                    _add_body_paragraph(
                        doc,
                        "对于表贴式PMSM，忽略凸极转矩后的平均转矩与电频率为：",
                    )
                    _add_equation(
                        doc,
                        _math_sub("T", "e")
                        + _math_run("=1.5p")
                        + _math_sub("ψ", "f")
                        + _math_sub("I", "s")
                        + _math_run("cosβ"),
                        3,
                    )
                    _add_equation(
                        doc,
                        _math_sub("f", "e")
                        + _math_run("=")
                        + _math_frac(_math_run("pn"), _math_run("60")),
                        4,
                    )
                    _add_body_paragraph(
                        doc,
                        "其中p为极对数，Is为额定相电流有效值，β为电流超前角。损耗分别"
                        "考虑铜耗、简化铁耗和机械损耗，效率定义为：",
                    )
                    _add_equation(
                        doc,
                        _math_run("η=")
                        + _math_frac(
                            _math_sub("P", "out"),
                            _math_sub("P", "out")
                            + _math_run("+")
                            + _math_sub("P", "Cu")
                            + _math_run("+")
                            + _math_sub("P", "Fe")
                            + _math_run("+")
                            + _math_sub("P", "mech"),
                        ),
                        5,
                    )
                if chapter == "3 Python实现方案" and paragraph.startswith(
                    "下列代码展示"
                ):
                    _add_code_block(doc)
                    _add_body_paragraph(
                        doc,
                        "该实现先用同一套解析模型构造原始特征、拓扑特征和物理派生"
                        "特征，再保证28维顺序稳定。三个随机森林分别输出标量预测，"
                        "最终包装为PerformancePrediction。模型的save方法与"
                        "feature_names、评估指标和训练元数据一起持久化，避免部署时"
                        "出现特征错位。",
                    )
                if chapter == "4 仿真实验与结果分析" and paragraph.startswith(
                    "表1列出各拓扑"
                ):
                    _add_metrics_table(doc)
                    _add_body_paragraph(
                        doc,
                        "进一步比较总体测试误差，随机森林在平均转矩上的MAE为0.1051 "
                        "N·m、RMSE为0.1725 N·m；转矩脉动的MAE和RMSE分别为0.0843和"
                        "0.1109个百分点；效率的MAE和RMSE分别为0.9542和1.3144个"
                        "百分点。误差水平说明模型能够复现合成生成器的主要规律，但"
                        "效率与脉动误差仍提示其只适合前期排序。",
                    )
                if chapter == "4 仿真实验与结果分析" and paragraph.startswith(
                    "图1展示了"
                ):
                    _add_figure(doc)


def _add_code_block(doc: Document) -> None:
    label = doc.add_paragraph()
    label.paragraph_format.space_after = Pt(2)
    run = label.add_run("Python")
    _set_run_font(run, east_asia="宋体", size=10.5, bold=True)
    for line in CODE_LINES:
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Cm(0.25)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        run = paragraph.add_run(line)
        _set_run_font(
            run,
            east_asia="Consolas",
            western="Consolas",
            size=8.5,
        )


def _set_cell_border(cell: object, color: str = "808080") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def _set_cell_shading(cell: object, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = tc_pr.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        tc_pr.append(shading)
    shading.set(qn("w:fill"), fill)


def _set_cell_text(cell: object, text: str, bold: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    run = paragraph.add_run(text)
    _set_run_font(run, size=10.5, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    _set_cell_border(cell)


def _add_metrics_table(doc: Document) -> None:
    caption = doc.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(3)
    run = caption.add_run("表1 各拓扑独立测试集决定系数R²")
    _set_run_font(run, size=10.5, bold=True)
    rows = [
        ("拓扑", "转矩R²", "转矩脉动R²", "效率R²"),
        ("4极6槽", "0.9713", "0.9645", "0.9655"),
        ("6极9槽", "0.9737", "0.9670", "0.9775"),
        ("8极12槽", "0.9871", "0.9669", "0.9811"),
        ("8极18槽", "0.9714", "0.9660", "0.9811"),
        ("10极12槽", "0.9763", "0.9661", "0.9735"),
    ]
    table = doc.add_table(rows=len(rows), cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = (Cm(3.0), Cm(3.3), Cm(3.3), Cm(3.3))
    for row_index, values in enumerate(rows):
        for column_index, value in enumerate(values):
            cell = table.cell(row_index, column_index)
            cell.width = widths[column_index]
            _set_cell_text(cell, value, bold=row_index == 0)
            if row_index == 0:
                _set_cell_shading(cell, "D9EAF7")


def _add_figure(doc: Document) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(5)
    paragraph.paragraph_format.space_after = Pt(3)
    run = paragraph.add_run()
    run.add_picture(str(FIGURE_PATH), width=Inches(5.7))
    caption = doc.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_before = Pt(0)
    caption.paragraph_format.space_after = Pt(7)
    run = caption.add_run("图1 软件主界面与公式—AI效率趋势对照")
    _set_run_font(run, size=10.5, bold=True)


def _add_references(doc: Document) -> None:
    _add_heading(doc, "参考文献", 1)
    for index, reference in enumerate(REFERENCES, 1):
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        fmt = paragraph.paragraph_format
        fmt.left_indent = Cm(0.74)
        fmt.first_line_indent = Cm(-0.74)
        fmt.line_spacing = 1.15
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(3)
        run = paragraph.add_run(f"[{index}] {reference}")
        _set_run_font(run, size=10.5)


def _report_body_character_count() -> int:
    texts = [ABSTRACT]
    for subsections in BODY.values():
        for _, paragraphs in subsections:
            texts.extend(paragraphs)
    return sum(len(re.findall(r"[\u4e00-\u9fff]", text)) for text in texts)


def main() -> int:
    if not TEMPLATE_PATH.is_file():
        raise FileNotFoundError(TEMPLATE_PATH)
    if not FIGURE_PATH.is_file():
        raise FileNotFoundError(FIGURE_PATH)

    doc = Document(str(TEMPLATE_PATH))
    _fill_cover_fields(doc)
    _fill_taskbook_table(doc)
    _remove_template_body(doc)
    doc.add_page_break()
    _add_abstract(doc)
    doc.add_page_break()
    _add_toc(doc)
    doc.add_page_break()
    _add_body(doc)
    _add_references(doc)

    doc.core_properties.title = TITLE
    doc.core_properties.author = "徐瑞宏"
    doc.core_properties.subject = "Python程序设计期末课程论文报告"
    doc.save(OUTPUT_PATH)

    chinese_count = _report_body_character_count()
    print(f"DOCX: {OUTPUT_PATH}")
    print(f"正文汉字数: {chinese_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
