"""Shorten the current final report from about 4700 to about 4300 words."""

from __future__ import annotations

from pathlib import Path

from docx import Document

SOURCE_PATH = Path(
    r"D:\CODES\表贴式永磁同步电机 AI 快速设计助手-期末课程论文报告.docx"
)
OUTPUT_PATH = Path(
    r"D:\CODES\表贴式永磁同步电机 AI 快速设计助手-期末课程论文报告-4300字版.docx"
)

REPLACEMENTS = (
    (
        "针对表贴式永磁同步电机在前期方案筛选中依赖Maxwell",
        "针对表贴式永磁同步电机方案筛选依赖Maxwell、JMAG等有限元软件、"
        "建模求解周期较长的问题，本文设计一套基于Python的AI快速设计助手。"
        "系统支持五种表贴式槽极拓扑，将基础与高级参数分层输入；以降阶解析"
        "模型计算气隙磁密、永磁磁链、转矩、损耗和效率，生成25000条受几何"
        "与功率约束的合成样本；用16个原始参数、5个拓扑特征和7个派生量构成"
        "28维输入，分别训练转矩、脉动和效率随机森林。软件基于Python 3.11和"
        "PyQt6实现校验、预测、公式对照、参数扫描、后台训练和趋势显示。结果"
        "表明模型能较好拟合合成解析生成器，但尚无完整FEA库和实测验证，结果"
        "仅用于方案筛选。",
    ),
    (
        "永磁同步电机具有转矩密度高",
        "永磁同步电机转矩密度高、效率高，广泛用于伺服、新能源汽车和工业"
        "自动化。表贴式电机的永磁体位于转子表面，其性能受拓扑、尺寸、气隙、"
        "磁钢、匝数、电流和转速共同影响，设计空间具有多变量、非线性特征。",
    ),
    (
        "Maxwell、JMAG等有限元软件能够较细致地求解电磁场",
        "Maxwell、JMAG能较细致求解电磁场，但参数化建模、网格划分和迭代求解"
        "耗时，难以及时比较多个概念方案。本文不在客户端复现完整有限元，而是"
        "在离线阶段生成数据并训练代理模型，使客户端只加载本地模型即可快速预测"
        "转矩、脉动和效率，为后续引入FEA样本保留统一接口。",
    ),
    (
        "从工程应用看，现有研究并非缺少高精度工具",
        "工程应用需要面向早期沟通的轻量入口。客户常只掌握拓扑、主要尺寸和"
        "工作点，难以一次提供完整槽型、材料曲线和绕组排布。本作品采用“先快速"
        "筛选、再精细仿真”的流程，先完成合法性检查、数量级估计和趋势判断，"
        "再对候选方案开展FEA验证。",
    ),
    (
        "设电机设计向量为X",
        "设设计向量为X，目标为Y=[T，Tr，η]。随机森林学习输入到三个目标的"
        "映射。每棵树对样本和特征随机抽样，在节点处选择部分特征分裂，最终"
        "预测取所有回归树叶节点结果的平均值，以降低单棵树对局部样本的敏感性。",
    ),
    (
        "模型输入共28维",
        "模型输入共28维：16个原始参数、5个拓扑one-hot特征和7个物理派生量。"
        "派生量含气隙磁密、永磁磁链、电频率、机械角速度、转子直径、转子质量"
        "与电压利用率。三个目标分别训练随机森林，并固定feature_names保证训练"
        "与推理顺序一致；采用独立测试集R²、MAE和RMSE评价。",
    ),
    (
        "数据生成采用拉丁超立方采样",
        "模型采用拉丁超立方采样，在各拓扑参数上下界内覆盖设计空间，再执行"
        "几何、功率、整数及拓扑合法性检查。每拓扑5000条，共25000条，按拓扑"
        "分层划分训练、验证和测试集。标签来自解析公式，因此R²只表示对合成"
        "生成器的拟合能力。",
    ),
    (
        "为提升可信度，项目建立了Maxwell/PyAEDT自动化",
        "为提升可信度，项目建立Maxwell/PyAEDT自动化、断点续跑、失败日志和"
        "校准接口，并生成100点计划：每拓扑20点，75校准、25独立保留。有效样本"
        "须满足三相电流平衡、转矩稳定和损耗合理。当前参数化模板尚未全部通过"
        "检查，正式参考库未完成，因此界面明确标注“未FEA校准”。",
    ),
    (
        "需要强调，R²较高并不等于达到实际电机或Maxwell软件的工程精度",
        "需要强调，R²较高并不等于达到实际电机或Maxwell精度。当前标签全部"
        "来自合成解析公式，模型只能证明数据处理、特征构建、训练和部署链条"
        "自洽。项目已通过41项自动化测试和便携版启动测试，但真正精度提升仍"
        "取决于完整FEA参考库和样机实测。",
    ),
    (
        "参数扫描进一步说明了解释原则的重要性",
        "参数扫描固定其他输入，只改变一个参数，并把几何不可行和训练范围外"
        "的点保留为空值。若直接删除无效点，绘图程序可能跨越不可行区连接两侧"
        "结果，造成虚假连续变化；使用断点后，客户可同时比较解析趋势、AI覆盖"
        "范围和差异。该处理不提高单点精度，却使结果更可追溯。",
    ),
    (
        "本文围绕表贴式永磁同步电机前期方案筛选问题",
        "本文围绕表贴式永磁同步电机前期筛选，完成了Python图形化快速设计"
        "助手，实现五种拓扑输入、统一校验、解析计算、随机森林三目标预测、"
        "参数扫描、后台训练、指标展示和Windows便携化。公式与AI并列显示，"
        "使结果兼具速度和物理解释。",
    ),
    (
        "本作品仍存在数据和模型边界",
        "作品仍受数据与模型边界限制：尚无完整Maxwell参考库和样机实测，"
        "公式简化了饱和、温度、谐波、端部效应和逆变器损耗，参数范围外不可"
        "外推。后续将打通三相平衡Maxwell模板，执行100点FEA采样，用75点校准、"
        "25点保留验证，并结合实测和多目标优化扩展应用。",
    ),
)

PRESERVE_ORIGINAL_PREFIXES = {
    "针对表贴式永磁同步电机在前期方案筛选中依赖Maxwell",
    "永磁同步电机具有转矩密度高",
    "Maxwell、JMAG等有限元软件能够较细致地求解电磁场",
    "从工程应用看，现有研究并非缺少高精度工具",
}

TOC_PAGES = {
    "1 引言": 4,
    "1.1 研究背景与意义": 4,
    "1.2 国内外研究现状": 5,
    "2 算法原理与数学模型": 6,
    "2.1 表贴式PMSM解析模型": 6,
    "2.2 随机森林代理模型": 7,
    "2.3 合成数据与FEA校准框架": 8,
    "3 Python实现方案": 8,
    "3.1 开发环境与模块架构": 8,
    "3.2 主流程与图形界面": 9,
    "3.3 核心预测实现": 10,
    "4 仿真实验与结果分析": 11,
    "4.1 实验设置": 11,
    "4.2 结果与讨论": 12,
    "5 结论与展望": 13,
    "参考文献": 14,
}


def _replace_paragraph_text(paragraph: object, text: str) -> None:
    runs = paragraph.runs
    if not runs:
        run = paragraph.add_run()
    else:
        run = runs[0]
        for extra in runs[1:]:
            extra._r.getparent().remove(extra._r)
    run.text = text


def main() -> int:
    if not SOURCE_PATH.is_file():
        raise FileNotFoundError(SOURCE_PATH)
    doc = Document(str(SOURCE_PATH))
    for prefix, replacement in REPLACEMENTS:
        if prefix in PRESERVE_ORIGINAL_PREFIXES:
            continue
        matches = [p for p in doc.paragraphs if p.text.strip().startswith(prefix)]
        if len(matches) != 1:
            raise RuntimeError(
                f"Expected one paragraph starting with {prefix!r}, found {len(matches)}"
            )
        _replace_paragraph_text(matches[0], replacement)
    for heading, page in TOC_PAGES.items():
        matches = [
            paragraph
            for paragraph in doc.paragraphs
            if "\t" in paragraph.text and paragraph.text.startswith(heading)
        ]
        if len(matches) != 1:
            raise RuntimeError(
                f"Expected one TOC entry for {heading!r}, found {len(matches)}"
            )
        _replace_paragraph_text(matches[0], f"{heading}\t{page}")
    doc.save(OUTPUT_PATH)
    print(f"DOCX: {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
