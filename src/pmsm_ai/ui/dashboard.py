"""Interactive PMSM design workbench."""

from __future__ import annotations

from pathlib import Path
from time import perf_counter

from PyQt6.QtCore import QObject, Qt, QThread, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QCloseEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from pmsm_ai.domain import (
    DEFAULT_DESIGN,
    PARAMETER_SPECS,
    SPM_TOPOLOGIES,
    PMSMDesign,
)
from pmsm_ai.environment import EnvironmentCheck, all_checks_passed, collect_environment_checks
from pmsm_ai.paths import (
    DEFAULT_DATASET_PATH,
    DEFAULT_METRICS_PATH,
    DEFAULT_MODEL_PATH,
)
from pmsm_ai.service import PredictionReport, PredictionService, TrendSeries
from pmsm_ai.surrogate import TARGET_LABELS, ModelBundle
from pmsm_ai.training import train_and_save
from pmsm_ai.ui.charts import ImportancePlotCanvas, TrendPlotCanvas
from pmsm_ai.ui.widgets import MetricCard

BASIC_PARAMETER_NAMES = (
    "stator_outer_diameter_mm",
    "stator_inner_diameter_mm",
    "stack_length_mm",
    "air_gap_mm",
    "magnet_thickness_mm",
    "turns_per_phase",
    "rated_current_a",
    "speed_rpm",
)
ADVANCED_ELECTRICAL_NAMES = (
    "current_angle_deg",
    "magnet_remanence_t",
    "phase_resistance_ohm",
    "phase_inductance_mh",
    "dc_bus_voltage_v",
)
ADVANCED_MECHANICAL_NAMES = (
    "slot_opening_mm",
    "rotor_yoke_thickness_mm",
    "shaft_diameter_mm",
)

PARAMETER_TOOLTIPS = {
    "stator_outer_diameter_mm": "决定定子铁芯外径；外径与内径之差应不小于 30 mm。",
    "stator_inner_diameter_mm": "与气隙共同决定转子外径，并通过极距面积影响永磁磁链和转矩。",
    "stack_length_mm": "铁芯越长，永磁磁链和输出功率通常越大，同时铁芯质量也会增加。",
    "air_gap_mm": "气隙增大会降低气隙磁密和转矩；转子外径按“定子内径−2×气隙”计算。",
    "magnet_thickness_mm": "磁钢厚度影响工作点磁密、永磁磁链和转矩脉动经验项。",
    "turns_per_phase": "每相串联匝数通过永磁磁链影响转矩。修改绕组后，应同步核对相电阻和相电感。",
    "rated_current_a": "稳态 dq 模型中的电流幅值；转矩近似与电流成正比，铜耗与电流平方成正比。",
    "speed_rpm": "电频率 fe=p×n/60；转速改变机械角速度、铁耗和机械耗。",
    "current_angle_deg": "电流超前角 β 使转矩包含 cosβ，并改变 dq 电压和脉动经验项。",
    "magnet_remanence_t": "永磁材料剩磁，是气隙磁密和永磁磁链的磁源参数。",
    "phase_resistance_ohm": "相电阻决定铜耗 3I²R，并通过 dq 电压方程影响电压利用率。",
    "phase_inductance_mh": "相电感主要影响 dq 电压需求；当前降阶模型不据此改变平均转矩。",
    "dc_bus_voltage_v": "母线电压只用于相电压可行性和电压利用率检查，不直接改变平均转矩。",
    "slot_opening_mm": "槽口宽改变等效气隙与漏磁修正，并影响转矩脉动经验项。",
    "rotor_yoke_thickness_mm": "轭厚用于漏磁修正和机械空间校验；过厚会挤压转子可用径向空间。",
    "shaft_diameter_mm": "轴径影响转子质量与机械损耗；不参与平均转矩公式。",
}

PARAMETER_RELATION_HELP = (
    "基础参数→高级参数的公式链：\n"
    "1. 拓扑决定极对数 p、槽数和绕组/脉动修正系数；电频率 fe=p×n/60。\n"
    "2. 转子外径 D_r=D_si−2g；机械约束为 D_shaft+2h_yoke<D_r；"
    "定子径向厚度 (D_so−D_si)/2 至少为 15 mm。\n"
    "3. 气隙磁密 Bδ由剩磁 Br、磁钢厚度 hm、气隙 g、槽口宽和轭厚修正共同决定。\n"
    "4. 永磁磁链 ψf由 Bδ、定子内径、铁芯长度、每相匝数、绕组系数和叠片系数计算。\n"
    "5. 平均转矩 T≈1.5pψfI cosβ；机械功率 P=Tω；"
    "效率 η=P/(P+P铜+P铁+P机械)。\n"
    "6. 相电阻 R 影响铜耗；相电感 L、母线电压 Vdc 与 R、ψf、β、转速共同决定 dq 电压需求。\n"
    "提醒：相电阻和相电感是当前设计点的独立高级输入，不会仅凭匝数自动重算；"
    "更换绕组或尺寸后，应根据样品、供应商数据或 FEA 同步更新。"
)


class GuideCard(QFrame):
    """Numbered instruction card used by the built-in user guide."""

    def __init__(
        self,
        step: str,
        title: str,
        body: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("guide-card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(7)
        badge = QLabel(step)
        badge.setObjectName("step-badge")
        heading = QLabel(title)
        heading.setObjectName("guide-card-title")
        text = QLabel(body)
        text.setObjectName("guide-card-body")
        text.setWordWrap(True)
        layout.addWidget(badge)
        layout.addWidget(heading)
        layout.addWidget(text)


class TrainingWorker(QObject):
    """Run model training outside the GUI thread."""

    progress = pyqtSignal(int, str)
    finished = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(
        self,
        dataset_path: Path = DEFAULT_DATASET_PATH,
        model_path: Path = DEFAULT_MODEL_PATH,
        metrics_path: Path = DEFAULT_METRICS_PATH,
    ) -> None:
        super().__init__()
        self.dataset_path = dataset_path
        self.model_path = model_path
        self.metrics_path = metrics_path

    @pyqtSlot()
    def run(self) -> None:
        try:
            bundle = train_and_save(
                dataset_path=self.dataset_path,
                model_path=self.model_path,
                metrics_path=self.metrics_path,
                progress=lambda percent, message: self.progress.emit(percent, message),
            )
        except Exception as exc:  # User-facing recovery must cover model/data failures.
            self.failed.emit(str(exc))
            return
        self.finished.emit(bundle)


class MainWindow(QMainWindow):
    """Main workbench for inputs, predictions, trends and model status."""

    def __init__(
        self,
        prediction_service: PredictionService | None = None,
        model_path: Path = DEFAULT_MODEL_PATH,
        dataset_path: Path = DEFAULT_DATASET_PATH,
        metrics_path: Path = DEFAULT_METRICS_PATH,
        auto_load_model: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("永磁同步电机 AI 设计助手")
        self.setMinimumSize(1040, 760)
        self.resize(1220, 900)

        self.model_path = model_path
        self.dataset_path = dataset_path
        self.metrics_path = metrics_path
        self.prediction_service = prediction_service
        self.load_error = ""
        self._training_thread: QThread | None = None
        self._training_worker: TrainingWorker | None = None
        if self.prediction_service is None and auto_load_model:
            self._try_load_default_model()

        self.inputs: dict[str, QDoubleSpinBox | QSpinBox] = {}
        self.range_labels: dict[str, QLabel] = {}
        self._build_interface()
        self._refresh_model_state()

    def _try_load_default_model(self) -> None:
        if not self.model_path.is_file():
            self.load_error = "模型尚未训练"
            return
        try:
            bundle = ModelBundle.load(self.model_path)
        except Exception as exc:  # A corrupt local artifact must be recoverable in the UI.
            self.load_error = f"模型加载失败：{exc}"
            return
        self.prediction_service = PredictionService(bundle)

    def _build_interface(self) -> None:
        page = QWidget()
        page.setObjectName("page")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 22, 24, 18)
        layout.setSpacing(14)
        layout.addWidget(self._build_hero())

        disclaimer = QLabel(
            "教学原型：预测由合成数据训练的随机森林给出。结果用于展示参数趋势，"
            "不能替代有限元计算、样机测试或正式工程设计结论。"
        )
        disclaimer.setObjectName("disclaimer")
        disclaimer.setWordWrap(True)
        layout.addWidget(disclaimer)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_design_tab(), "设计分析")
        self.tabs.addTab(self._build_help_tab(), "使用说明")
        self.tabs.addTab(self._build_model_tab(), "模型评估")
        self.tabs.addTab(self._build_environment_tab(), "开发环境")
        layout.addWidget(self.tabs, 1)

        footer = QLabel("Python · PyQt6 · OOP · Random Forest · 五种表贴式拓扑")
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(footer)
        self.setCentralWidget(page)

    def _build_hero(self) -> QFrame:
        hero = QFrame()
        hero.setObjectName("hero")
        layout = QHBoxLayout(hero)
        layout.setContentsMargins(24, 18, 24, 18)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        eyebrow = QLabel("PMSM DESIGN WORKBENCH")
        eyebrow.setObjectName("eyebrow")
        title = QLabel("永磁同步电机 AI 设计助手")
        title.setObjectName("title")
        subtitle = QLabel("五种表贴式拓扑 · 客户参数快速性能预测")
        subtitle.setObjectName("subtitle")
        text_layout.addWidget(eyebrow)
        text_layout.addWidget(title)
        text_layout.addWidget(subtitle)

        self.stage_label = QLabel("模型待训练")
        self.stage_label.setObjectName("stage")
        layout.addLayout(text_layout, 1)
        layout.addWidget(self.stage_label, 0, Qt.AlignmentFlag.AlignTop)
        return hero

    def _build_design_tab(self) -> QWidget:
        tab = QWidget()
        layout = QHBoxLayout(tab)
        layout.setContentsMargins(4, 10, 4, 4)
        layout.setSpacing(12)
        layout.addWidget(self._build_input_panel())

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        metrics = QHBoxLayout()
        metrics.setSpacing(10)
        self.torque_card = MetricCard("平均转矩", "N·m")
        self.ripple_card = MetricCard("转矩脉动估计", "%")
        self.efficiency_card = MetricCard("效率", "%")
        metrics.addWidget(self.torque_card)
        metrics.addWidget(self.ripple_card)
        metrics.addWidget(self.efficiency_card)
        right_layout.addLayout(metrics)

        self.prediction_message = QLabel("加载或训练模型后开始预测。")
        self.prediction_message.setObjectName("prediction-message")
        self.prediction_message.setWordWrap(True)
        right_layout.addWidget(self.prediction_message)

        trend_panel = QFrame()
        trend_panel.setObjectName("panel")
        trend_layout = QVBoxLayout(trend_panel)
        trend_layout.setContentsMargins(12, 9, 12, 9)
        trend_layout.setSpacing(5)
        trend_header = QHBoxLayout()
        trend_title = QLabel("参数扫描趋势")
        trend_title.setObjectName("section-title")
        trend_title.setToolTip(
            "实线为解析公式趋势，虚线为 AI 代理预测；"
            "断点表示几何不可行或超出训练功率范围。"
        )
        trend_header.addWidget(trend_title)
        trend_header.addStretch(1)

        self.trend_parameter_combo = QComboBox()
        for spec in PARAMETER_SPECS:
            self.trend_parameter_combo.addItem(spec.label, spec.name)
        self.trend_parameter_combo.setCurrentIndex(
            self.trend_parameter_combo.findData("rated_current_a")
        )
        self.trend_output_combo = QComboBox()
        self.trend_output_combo.addItem("平均转矩", "torque_nm")
        self.trend_output_combo.addItem("转矩脉动", "torque_ripple_pct")
        self.trend_output_combo.addItem("效率", "efficiency_pct")
        self.trend_button = QPushButton("更新趋势")
        self.trend_button.clicked.connect(self.update_trend)
        trend_header.addWidget(self.trend_parameter_combo)
        trend_header.addWidget(self.trend_output_combo)
        trend_header.addWidget(self.trend_button)
        trend_layout.addLayout(trend_header)

        self.trend_canvas = TrendPlotCanvas()
        trend_layout.addWidget(self.trend_canvas)
        self.trend_status_label = QLabel("生成趋势后会显示有效点和训练覆盖情况。")
        self.trend_status_label.setObjectName("trend-status")
        self.trend_status_label.setWordWrap(True)
        trend_layout.addWidget(self.trend_status_label)
        right_layout.addWidget(trend_panel, 1)
        layout.addWidget(right, 1)
        return tab

    def _build_help_tab(self) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(10, 12, 10, 12)
        layout.setSpacing(12)

        intro = QFrame()
        intro.setObjectName("guide-intro")
        intro_layout = QVBoxLayout(intro)
        intro_layout.setContentsMargins(20, 17, 20, 17)
        intro_layout.setSpacing(6)
        self.usage_title = QLabel("五步完成一次快速预测")
        self.usage_title.setObjectName("guide-intro-title")
        intro_text = QLabel(
            "选择电机拓扑并填写客户参数，确认模型已就绪，然后点击“预测当前设计”。"
            "右侧结果区会同时给出 AI 预测和解析公式基准。"
        )
        intro_text.setObjectName("guide-intro-text")
        intro_text.setWordWrap(True)
        intro_layout.addWidget(self.usage_title)
        intro_layout.addWidget(intro_text)
        layout.addWidget(intro)

        steps = QGridLayout()
        steps.setHorizontalSpacing(12)
        steps.setVerticalSpacing(12)
        self.guide_cards = [
            GuideCard(
                "STEP 01",
                "选择电机拓扑",
                "在“基础参数”上方选择 4极6槽、6极9槽、8极12槽、"
                "8极18槽或10极12槽。拓扑决定极对数、槽数和绕组修正。",
            ),
            GuideCard(
                "STEP 02",
                "填写客户参数",
                "基础页填写定子尺寸、气隙、磁钢、匝数、电流和转速。"
                "点击“高级参数”可补充电流角、剩磁、电感、母线电压及机械结构。",
            ),
            GuideCard(
                "STEP 03",
                "确认模型状态",
                "首次使用点击“一键训练模型”。训练在后台运行，完成后状态显示"
                "“合成基线模型”或“FEA 校准模型”。",
            ),
            GuideCard(
                "STEP 04",
                "预测与查看趋势",
                "点击“预测当前设计”查看转矩、脉动、效率及电压利用率；"
                "在参数扫描区选择变量和目标，查看变化趋势。",
            ),
            GuideCard(
                "STEP 05",
                "检查结果可信度",
                "模型评估页展示测试集误差。若提示超出训练功率或电压不可行，"
                "仅可作为趋势参考，不应作为最终设计结论。",
            ),
            GuideCard(
                "提示",
                "便捷使用建议",
                "客户通常只需修改基础页参数；高级参数保持推荐默认值即可快速完成"
                "首轮方案筛选，再针对关注工况调整。",
            ),
        ]
        for index, card in enumerate(self.guide_cards):
            steps.addWidget(card, index // 2, index % 2)
        layout.addLayout(steps)

        relations = QFrame()
        relations.setObjectName("guide-intro")
        relations_layout = QVBoxLayout(relations)
        relations_layout.setContentsMargins(20, 16, 20, 16)
        relations_layout.setSpacing(7)
        relations_title = QLabel("基础参数与高级参数的公式联系")
        relations_title.setObjectName("guide-intro-title")
        relations_text = QLabel(PARAMETER_RELATION_HELP)
        relations_text.setObjectName("relation-text")
        relations_text.setWordWrap(True)
        relations_layout.addWidget(relations_title)
        relations_layout.addWidget(relations_text)
        layout.addWidget(relations)

        notice = QLabel(
            "数据边界：Maxwell/FEA 校准参考库尚未完成后，界面会明确显示"
            "“合成基线模型”。合成数据用于方法演示和参数趋势，不能替代有限元、"
            "样机测试或正式工程设计结论。"
        )
        notice.setObjectName("disclaimer")
        notice.setWordWrap(True)
        layout.addWidget(notice)
        layout.addStretch(1)
        scroll.setWidget(content)
        return scroll

    def _build_input_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panel")
        panel.setFixedWidth(430)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        input_scroll = QScrollArea()
        input_scroll.setObjectName("input-scroll")
        input_scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        content_layout = QVBoxLayout(scroll_content)
        content_layout.setContentsMargins(0, 0, 4, 0)
        content_layout.setSpacing(8)

        title = QLabel("客户常用参数")
        title.setObjectName("section-title")
        caption = QLabel("先选择拓扑并填写额定设计点，复杂参数放在高级页。")
        caption.setObjectName("section-caption")
        caption.setWordWrap(True)
        content_layout.addWidget(title)
        content_layout.addWidget(caption)

        topology_label = QLabel("电机拓扑")
        topology_label.setObjectName("field-label")
        self.topology_combo = QComboBox()
        for topology in SPM_TOPOLOGIES:
            self.topology_combo.addItem(topology.label, topology.key)
        self.topology_combo.setCurrentIndex(
            self.topology_combo.findData(DEFAULT_DESIGN.topology)
        )
        self.topology_description = QLabel("")
        self.topology_description.setObjectName("section-caption")
        self.topology_description.setWordWrap(True)
        self.topology_combo.currentIndexChanged.connect(self._topology_changed)
        topology_row = QHBoxLayout()
        topology_row.setSpacing(8)
        topology_row.addWidget(topology_label)
        topology_row.addWidget(self.topology_combo, 1)
        content_layout.addLayout(topology_row)
        content_layout.addWidget(self.topology_description)
        self.frequency_label = QLabel("")
        self.frequency_label.setObjectName("derived-value")
        self.frequency_label.setWordWrap(True)
        content_layout.addWidget(self.frequency_label)

        self.input_tabs = QTabWidget()
        self.input_tabs.setObjectName("input-tabs")
        self.input_tabs.setMinimumHeight(300)
        basic_tab = QWidget()
        basic_form = self._build_parameter_form(BASIC_PARAMETER_NAMES)
        self.inputs["speed_rpm"].valueChanged.connect(self._update_frequency)
        basic_tab.setLayout(basic_form)
        advanced_tab = QWidget()
        advanced_layout = QVBoxLayout(advanced_tab)
        advanced_layout.setContentsMargins(4, 6, 4, 6)
        advanced_layout.setSpacing(5)
        electrical_title = QLabel("电气参数")
        electrical_title.setObjectName("field-section-title")
        mechanical_title = QLabel("机械结构参数")
        mechanical_title.setObjectName("field-section-title")
        advanced_layout.addWidget(electrical_title)
        advanced_layout.addLayout(
            self._build_parameter_form(ADVANCED_ELECTRICAL_NAMES)
        )
        advanced_layout.addSpacing(4)
        advanced_layout.addWidget(mechanical_title)
        advanced_layout.addLayout(
            self._build_parameter_form(ADVANCED_MECHANICAL_NAMES)
        )
        advanced_layout.addStretch(1)
        self.input_tabs.addTab(basic_tab, "基础参数")
        self.input_tabs.addTab(advanced_tab, "高级参数")
        content_layout.addWidget(self.input_tabs)

        range_hint = QLabel(
            "“范围”表示当前 AI 模型允许输入的参数范围，并不代表所有真实电机的完整设计空间。"
        )
        range_hint.setObjectName("section-caption")
        range_hint.setWordWrap(True)
        content_layout.addWidget(range_hint)

        advanced_hint = QLabel(
            "高级页用于补充电气与机械结构数据；未修改时使用推荐默认值。"
        )
        advanced_hint.setObjectName("section-caption")
        advanced_hint.setWordWrap(True)
        content_layout.addWidget(advanced_hint)

        self.design_relation_label = QLabel(
            "完成一次预测后，这里会显示当前设计的关键派生量和公式链结果。"
        )
        self.design_relation_label.setObjectName("design-relation")
        self.design_relation_label.setWordWrap(True)
        content_layout.addWidget(self.design_relation_label)
        input_scroll.setWidget(scroll_content)
        layout.addWidget(input_scroll, 1)

        self.validation_label = QLabel("")
        self.validation_label.setObjectName("warning")
        self.validation_label.setWordWrap(True)
        layout.addWidget(self.validation_label)

        self.model_status_label = QLabel("")
        self.model_status_label.setObjectName("model-status")
        self.model_status_label.setWordWrap(True)
        layout.addWidget(self.model_status_label)

        self.training_progress = QProgressBar()
        self.training_progress.setRange(0, 100)
        self.training_progress.setVisible(False)
        layout.addWidget(self.training_progress)

        self.train_button = QPushButton("一键训练模型")
        self.train_button.clicked.connect(self.start_training)
        layout.addWidget(self.train_button)

        self.predict_button = QPushButton("预测当前设计")
        self.predict_button.clicked.connect(self.predict_current_design)
        layout.addWidget(self.predict_button)
        self._topology_changed()
        return panel

    def _build_parameter_form(
        self,
        parameter_names: tuple[str, ...],
    ) -> QGridLayout:
        form = QGridLayout()
        form.setContentsMargins(4, 4, 4, 4)
        form.setHorizontalSpacing(8)
        form.setVerticalSpacing(4)
        specs = {spec.name: spec for spec in PARAMETER_SPECS}
        for column, header_text in enumerate(("参数", "数值", "单位", "范围")):
            header = QLabel(header_text)
            header.setObjectName("field-header")
            form.addWidget(header, 0, column)
        for row, name in enumerate(parameter_names, start=1):
            spec = specs[name]
            label = QLabel(spec.label)
            label.setObjectName("field-label")
            if spec.is_integer:
                control = QSpinBox()
                control.setRange(int(spec.minimum), int(spec.maximum))
                control.setSingleStep(1)
            else:
                control = QDoubleSpinBox()
                control.setDecimals(spec.decimals)
                control.setRange(spec.minimum, spec.maximum)
                control.setSingleStep(spec.step)
            control.setValue(getattr(DEFAULT_DESIGN, spec.name))
            control.setMinimumWidth(110)
            control.setToolTip(PARAMETER_TOOLTIPS[spec.name])
            label.setToolTip(PARAMETER_TOOLTIPS[spec.name])
            self.inputs[spec.name] = control
            unit = QLabel(spec.unit)
            unit.setObjectName("field-unit")
            range_label = QLabel(f"{spec.minimum:g}–{spec.maximum:g}")
            range_label.setObjectName("field-range")
            range_label.setToolTip(
                f"当前模型允许范围：{spec.minimum:g}–{spec.maximum:g} {spec.unit}"
            )
            self.range_labels[spec.name] = range_label
            form.addWidget(label, row, 0)
            form.addWidget(control, row, 1)
            form.addWidget(unit, row, 2)
            form.addWidget(range_label, row, 3)
        form.setRowStretch(len(parameter_names) + 1, 1)
        return form

    def _topology_changed(self) -> None:
        topology_key = str(self.topology_combo.currentData())
        topology = next(item for item in SPM_TOPOLOGIES if item.key == topology_key)
        self.topology_description.setText(
            f"{topology.short_label} · {topology.pole_pairs} 对极。{topology.description}"
        )
        self._update_frequency()
        if hasattr(self, "validation_label"):
            self.validation_label.setText("")

    def _update_frequency(self, *_args: object) -> None:
        """Show electrical frequency as a read-only derived quantity."""

        if not hasattr(self, "frequency_label") or "speed_rpm" not in self.inputs:
            return
        topology_key = str(self.topology_combo.currentData())
        topology = next(item for item in SPM_TOPOLOGIES if item.key == topology_key)
        speed_rpm = int(self.inputs["speed_rpm"].value())
        electrical_frequency_hz = topology.pole_pairs * speed_rpm / 60.0
        self.frequency_label.setText(
            f"自动计算电频率：fe = p×n/60 = {topology.pole_pairs}×{speed_rpm}/60 "
            f"= {electrical_frequency_hz:.1f} Hz"
        )

    def _build_model_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 10, 8, 8)
        layout.setSpacing(10)

        header = QHBoxLayout()
        title = QLabel("随机森林代理模型")
        title.setObjectName("section-title")
        self.model_train_button = QPushButton("重新训练")
        self.model_train_button.clicked.connect(self.start_training)
        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(self.model_train_button)
        layout.addLayout(header)

        self.model_summary_label = QLabel("")
        self.model_summary_label.setObjectName("section-caption")
        self.model_summary_label.setWordWrap(True)
        layout.addWidget(self.model_summary_label)
        self.fea_summary_label = QLabel("")
        self.fea_summary_label.setObjectName("section-caption")
        self.fea_summary_label.setWordWrap(True)
        layout.addWidget(self.fea_summary_label)

        self.metrics_help_label = QLabel(
            "指标说明：R²（拟合优度）越接近 1 越好，表示模型解释测试数据波动的比例；"
            "MAE（平均绝对误差）是预测值与目标值的平均绝对偏差，越小越好；"
            "RMSE（均方根误差）也会放大较大的误差，越小越好。MAE/RMSE 的单位与对应目标相同。"
            "这些指标用于检查随机森林对合成解析基线的拟合质量，"
            "不代表真实电机的制造精度或 FEA 精度。"
        )
        self.metrics_help_label.setObjectName("metrics-help")
        self.metrics_help_label.setWordWrap(True)
        layout.addWidget(self.metrics_help_label)

        content = QHBoxLayout()
        self.metrics_table = QTableWidget(0, 4)
        self.metrics_table.setHorizontalHeaderLabels(
            ["拓扑 / 目标", "拟合优度 R²", "平均绝对误差 MAE", "均方根误差 RMSE"]
        )
        self.metrics_table.horizontalHeader().setStretchLastSection(True)
        self.metrics_table.verticalHeader().setVisible(False)
        self.metrics_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.metrics_table.setMinimumWidth(500)
        self.importance_canvas = ImportancePlotCanvas()
        content.addWidget(self.metrics_table, 1)
        content.addWidget(self.importance_canvas, 2)
        layout.addLayout(content, 1)
        return tab

    def _build_environment_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 10, 8, 8)
        header = QHBoxLayout()
        title = QLabel("开发环境自检")
        title.setObjectName("section-title")
        caption = QLabel("只检查本地依赖，不访问网络")
        caption.setObjectName("section-caption")
        self.check_button = QPushButton("检查开发环境")
        self.check_button.clicked.connect(self.run_environment_check)
        header.addWidget(title)
        header.addWidget(caption)
        header.addStretch(1)
        header.addWidget(self.check_button)
        layout.addLayout(header)
        self.environment_output = QPlainTextEdit()
        self.environment_output.setReadOnly(True)
        self.environment_output.setPlaceholderText("点击“检查开发环境”查看结果。")
        layout.addWidget(self.environment_output)
        return tab

    def current_design(self) -> PMSMDesign:
        """Construct and validate a design from the current controls."""

        values: dict[str, float | int] = {}
        for spec in PARAMETER_SPECS:
            control = self.inputs[spec.name]
            values[spec.name] = int(control.value()) if spec.is_integer else float(control.value())
        design = PMSMDesign(
            topology=str(self.topology_combo.currentData()),
            **values,
        )
        design.validate()
        return design

    def predict_current_design(self) -> None:
        """Run the selected design through the loaded surrogate service."""

        self.validation_label.setText("")
        if self.prediction_service is None:
            self.validation_label.setText("请先训练或加载模型。")
            return
        try:
            design = self.current_design()
        except ValueError as exc:
            self.validation_label.setText(str(exc))
            return

        started = perf_counter()
        report = self.prediction_service.predict(design)
        elapsed_ms = (perf_counter() - started) * 1000.0
        self._display_prediction(report, design, elapsed_ms)
        self.update_trend()

    def _display_prediction(
        self,
        report: PredictionReport,
        design: PMSMDesign,
        elapsed_ms: float,
    ) -> None:
        self.torque_card.update_values(
            report.surrogate.torque_nm,
            report.analytical.torque_nm,
            "N·m",
        )
        self.ripple_card.update_values(
            report.surrogate.torque_ripple_pct,
            report.analytical.torque_ripple_pct,
            "%",
        )
        self.efficiency_card.update_values(
            report.surrogate.efficiency_pct,
            report.analytical.efficiency_pct,
            "%",
        )
        evaluation = self.prediction_service.analytical_model.evaluate(design)
        topology = next(item for item in SPM_TOPOLOGIES if item.key == design.topology)
        available_yoke_mm = (
            evaluation.rotor_diameter_mm - design.shaft_diameter_mm
        ) / 2.0
        self.design_relation_label.setText(
            f"公式链：p={topology.pole_pairs}，fe={evaluation.electrical_frequency_hz:.1f} Hz；"
            f"转子外径={evaluation.rotor_diameter_mm:.1f} mm，"
            f"轭厚空间={available_yoke_mm:.2f} mm；"
            f"Bδ={evaluation.airgap_flux_density_t:.4f} T → "
            f"ψf={evaluation.pm_flux_linkage_wb:.5f} Wb → "
            f"T={report.analytical.torque_nm:.3f} N·m；"
            f"P轴={evaluation.shaft_power_w:.1f} W，"
            f"P铜={evaluation.copper_loss_w:.2f} W，P铁={evaluation.core_loss_w:.2f} W，"
            f"P机械={evaluation.mechanical_loss_w:.2f} W，"
            f"η={report.analytical.efficiency_pct:.2f}%。"
        )
        self.prediction_message.setText(
            self._prediction_summary(report, design, elapsed_ms)
        )

    @staticmethod
    def _prediction_summary(
        report: PredictionReport,
        design: PMSMDesign,
        elapsed_ms: float,
    ) -> str:
        delta_torque = abs(report.surrogate.torque_nm - report.analytical.torque_nm)
        delta_ripple = abs(
            report.surrogate.torque_ripple_pct - report.analytical.torque_ripple_pct
        )
        delta_efficiency = abs(
            report.surrogate.efficiency_pct - report.analytical.efficiency_pct
        )
        summary = (
            f"本次预测耗时 {elapsed_ms:.1f} ms；当前解析输出功率 "
            f"{report.analytical_power_w:.0f} W；"
            f"代理模型与公式差值：转矩 {delta_torque:.3f} N·m、"
            f"脉动 {delta_ripple:.3f} 个百分点、效率 {delta_efficiency:.3f} 个百分点。"
        )
        topology = next(item for item in SPM_TOPOLOGIES if item.key == design.topology)
        voltage_status = "满足" if report.voltage_feasible else "不满足"
        summary = (
            f"{topology.short_label}。"
            + summary
            + f" 相电压需求 {report.required_voltage_v:.1f} V"
            f" / 可用 {report.maximum_phase_voltage_v:.1f} V"
            f"（利用率 {report.voltage_utilization_pct:.1f}%，{voltage_status}）。"
        )
        if report.outside_training_power_range:
            summary += " 当前工况超出 300–3500 W 训练覆盖范围，不建议解释模型结果。"
        return summary

    def update_trend(self) -> None:
        """Refresh the selected parameter-scan chart."""

        if self.prediction_service is None:
            self.validation_label.setText("模型尚未就绪，不能生成趋势。")
            self.trend_status_label.setText("模型尚未就绪，无法判断参数趋势。")
            return
        try:
            design = self.current_design()
            parameter = str(self.trend_parameter_combo.currentData())
            output = str(self.trend_output_combo.currentData())
            series = self.prediction_service.scan(design, parameter, output)
        except ValueError as exc:
            self.validation_label.setText(str(exc))
            self.trend_status_label.setText("当前设计参数不满足几何约束，未生成趋势。")
            return
        self.trend_canvas.plot_series(series)
        self.trend_status_label.setText(self._trend_status(series))

    @staticmethod
    def _trend_status(series: TrendSeries) -> str:
        """Explain how many scan points are physical and AI-covered."""

        total = len(series.x_values)
        valid_count = sum(series.design_valid) if series.design_valid else total
        ai_count = series.ai_point_count
        formula_count = series.formula_point_count
        status = (
            f"扫描 {total} 点｜有效设计 {valid_count}｜公式 {formula_count}｜AI {ai_count}｜"
            "断线=不可行或超出 300–3500 W 训练域"
        )
        if ai_count == 0 and formula_count > 0:
            status += "；当前只能参考公式趋势"
        return status

    def start_training(self) -> None:
        """Start the bundled-data training job in a background QThread."""

        if self._training_thread is not None:
            return
        self._set_training_state(True, "准备训练模型")
        thread = QThread(self)
        worker = TrainingWorker(
            dataset_path=self.dataset_path,
            model_path=self.model_path,
            metrics_path=self.metrics_path,
        )
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.progress.connect(self._training_progressed)
        worker.finished.connect(self._training_finished)
        worker.failed.connect(self._training_failed)
        worker.finished.connect(thread.quit)
        worker.failed.connect(thread.quit)
        thread.finished.connect(worker.deleteLater)
        thread.finished.connect(self._training_thread_finished)
        thread.finished.connect(thread.deleteLater)
        self._training_thread = thread
        self._training_worker = worker
        thread.start()

    def _training_progressed(self, percent: int, message: str) -> None:
        self.training_progress.setValue(percent)
        self.model_status_label.setText(message)

    def _training_finished(self, bundle: object) -> None:
        if isinstance(bundle, ModelBundle):
            self.prediction_service = PredictionService(bundle)
            self.load_error = ""
            self._refresh_model_state()
            self.model_status_label.setText("模型训练完成，可以开始预测。")
        else:
            self._training_failed("训练返回了无效模型")

    def _training_failed(self, message: str) -> None:
        self.load_error = message
        self.model_status_label.setText(f"训练失败：{message}")
        self.prediction_message.setText(f"训练失败：{message}")

    def _training_thread_finished(self) -> None:
        self._training_thread = None
        self._training_worker = None
        self._set_training_state(False, "")

    def _set_training_state(self, training: bool, message: str) -> None:
        self.training_progress.setVisible(training)
        if training:
            self.training_progress.setValue(0)
            self.model_status_label.setText(message)
        for button in (self.train_button, self.model_train_button, self.predict_button):
            button.setEnabled(not training)
        self.predict_button.setEnabled(not training and self.prediction_service is not None)

    def _refresh_model_state(self) -> None:
        ready = self.prediction_service is not None
        self.predict_button.setEnabled(ready)
        self.trend_button.setEnabled(ready)
        if ready:
            bundle = self.prediction_service.bundle
            self.stage_label.setText(
                "FEA 校准模型" if bundle.fea_metrics else "合成基线模型"
            )
            self.model_status_label.setText(
                "随机森林模型已加载，可进行预测与参数扫描。"
                + (
                    " 当前模型已使用 FEA 保留集校准。"
                    if bundle.fea_metrics
                    else " 当前结果仅基于合成解析数据。"
                )
            )
            metadata = bundle.training_metadata
            self.model_summary_label.setText(
                f"{len(SPM_TOPOLOGIES)} 种拓扑共训练 {metadata['rows']} 条样本；"
                f"数据来源：{bundle.data_source}。"
                "以下为各拓扑独立测试集指标；结果只验证对合成解析生成器的拟合。"
            )
            self.fea_summary_label.setText(self._format_fea_metrics(bundle.fea_metrics))
            self._populate_metrics(bundle)
            self.importance_canvas.plot_importance(bundle.feature_importances)
            self.design_relation_label.setText(
                "模型已就绪；点击“预测当前设计”后显示 Bδ、ψf、转矩、损耗和效率的公式链结果。"
            )
            self.trend_status_label.setText(
                "模型已就绪；点击“更新趋势”查看公式趋势和 AI 代理预测。"
            )
        else:
            self.stage_label.setText("模型待训练")
            self.model_status_label.setText(self.load_error or "模型尚未训练")
            self.prediction_message.setText("点击“一键训练模型”构建随机森林代理模型。")
            self.model_summary_label.setText(
                "训练完成后展示独立测试集指标和平均特征重要性。"
            )
            self.fea_summary_label.setText("FEA 校准：尚未训练模型")
            self.metrics_table.setRowCount(0)
            self.importance_canvas.show_placeholder()
            self.torque_card.clear_values("N·m")
            self.ripple_card.clear_values("%")
            self.efficiency_card.clear_values("%")
            self.design_relation_label.setText(
                "模型尚未就绪；填写参数后仍需训练或加载模型才能给出完整公式链结果。"
            )
            self.trend_status_label.setText("模型尚未就绪，不能生成趋势。")

    def _populate_metrics(self, bundle: ModelBundle) -> None:
        rows: list[tuple[str, str, str, str]] = []
        for topology in SPM_TOPOLOGIES:
            metrics = bundle.topology_metrics.get(topology.key, bundle.test_metrics)
            for metric in metrics:
                rows.append(
                    (
                        f"{topology.short_label} / {TARGET_LABELS[metric.target]}",
                        f"{metric.r2:.4f}",
                        f"{metric.mae:.4f}",
                        f"{metric.rmse:.4f}",
                    )
                )
        self.metrics_table.setRowCount(len(rows))
        for row, values in enumerate(rows):
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column > 0:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.metrics_table.setItem(row, column, item)
        self.metrics_table.resizeColumnsToContents()

    @staticmethod
    def _format_fea_metrics(metrics: dict[str, object]) -> str:
        if not metrics:
            return "FEA 独立保留集：当前模型尚未进行 FEA 校准。"
        parts: list[str] = []
        for topology in SPM_TOPOLOGIES:
            topology_metrics = metrics.get(topology.key)
            if not isinstance(topology_metrics, dict):
                continue
            torque = topology_metrics.get("torque_nm", {})
            ripple = topology_metrics.get("torque_ripple_pct", {})
            efficiency = topology_metrics.get("efficiency_pct", {})
            parts.append(
                f"{topology.short_label}：转矩 MAE {torque.get('mae', float('nan')):.3f} "
                f"N·m，脉动 MAE {ripple.get('mae', float('nan')):.3f} 个百分点，"
                f"效率 MAE {efficiency.get('mae', float('nan')):.3f} 个百分点"
            )
        return "FEA 独立保留集：" + "；".join(parts)

    def run_environment_check(self) -> list[EnvironmentCheck]:
        """Run checks and display a local dependency report."""

        checks = collect_environment_checks()
        lines = [
            f"{'PASS' if check.passed else 'FAIL'}  {check.name}: {check.detail}"
            for check in checks
        ]
        passed_count = sum(check.passed for check in checks)
        result = "全部通过" if all_checks_passed(checks) else "存在待处理项"
        lines.extend(("", f"结果：{result}（{passed_count}/{len(checks)}）"))
        self.environment_output.setPlainText("\n".join(lines))
        return checks

    def closeEvent(self, event: QCloseEvent) -> None:
        """Prevent destroying a live training thread."""

        if self._training_thread is not None and self._training_thread.isRunning():
            self.validation_label.setText("模型正在训练，请等待完成后再关闭窗口。")
            event.ignore()
            return
        super().closeEvent(event)
