"""Side panels: scale settings, measurement result, measurement history."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from drawingscale.core.calibration import PRESET_SCALES, ScaleStatus
from drawingscale.core.present import ResultText

STATUS_COLORS = {
    ScaleStatus.UNSET: "#b00020",
    ScaleStatus.NOT_TO_SCALE: "#6a1b9a",
    ScaleStatus.NOMINAL: "#b26a00",
    ScaleStatus.VERIFIED: "#1b5e20",
    ScaleStatus.INVALID: "#b00020",
}


def parse_scale(text: str) -> float | None:
    """'1:250', '1/250', '250' -> 250.0 ; invalid -> None."""
    t = text.strip().replace("：", ":").replace(" ", "")
    for sep in (":", "/"):
        if sep in t:
            left, right = t.split(sep, 1)
            try:
                l, r = float(left), float(right)
            except ValueError:
                return None
            return r / l if l > 0 and r > 0 else None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if v > 0 else None


def _wrap_label(text: str = "") -> QLabel:
    lab = QLabel(text)
    lab.setWordWrap(True)
    lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return lab


class ScalePanel(QGroupBox):
    def __init__(self, parent=None) -> None:
        super().__init__("比例", parent)
        lay = QVBoxLayout(self)

        row = QHBoxLayout()
        row.addWidget(QLabel("作用范围"))
        self.zone_combo = QComboBox()
        row.addWidget(self.zone_combo, 1)
        lay.addLayout(row)

        self.status_label = _wrap_label()
        self.status_label.setStyleSheet("font-weight: bold;")
        lay.addWidget(self.status_label)
        self.message_label = _wrap_label()
        lay.addWidget(self.message_label)

        row = QHBoxLayout()
        self.scale_combo = QComboBox()
        self.scale_combo.setEditable(True)
        self.scale_combo.addItems([f"1:{n}" for n in PRESET_SCALES])
        self.scale_combo.setCurrentText("1:100")
        self.scale_combo.setToolTip("图签上标注的比例；也可直接输入，如 1:125")
        row.addWidget(self.scale_combo, 1)
        self.apply_btn = QPushButton("设为图签比例")
        row.addWidget(self.apply_btn)
        lay.addLayout(row)

        row = QHBoxLayout()
        self.nts_btn = QPushButton("不按比例（NTS）")
        self.clear_btn = QPushButton("清除")
        row.addWidget(self.nts_btn)
        row.addWidget(self.clear_btn)
        lay.addLayout(row)

        self.calibrate_btn = QPushButton("已知距离校准…")
        self.calibrate_btn.setToolTip("在图上点两点（如轴线 1→14），输入真实距离（如 113100 mm）")
        self.verify_btn = QPushButton("用已知距离核对图签比例…")
        self.reconfirm_btn = QPushButton("重新确认原比例")
        self.reconfirm_btn.setVisible(False)
        lay.addWidget(self.calibrate_btn)
        lay.addWidget(self.verify_btn)
        lay.addWidget(self.reconfirm_btn)

        row = QHBoxLayout()
        self.region_btn = QPushButton("画比例区域…")
        self.region_btn.setToolTip("同一页内有不同比例的图（如 NTS 位置图 + 1:300 总图）时使用")
        self.delete_region_btn = QPushButton("删除区域")
        row.addWidget(self.region_btn)
        row.addWidget(self.delete_region_btn)
        lay.addLayout(row)

    def show_status(self, text: str, status: ScaleStatus, message: str = "") -> None:
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"font-weight: bold; color: {STATUS_COLORS[status]};")
        self.message_label.setText(message)


class ResultPanel(QGroupBox):
    FIELDS = (
        ("paper", "图纸长度"),
        ("paper_dx", "图纸 ΔX"),
        ("paper_dy", "图纸 ΔY"),
        ("scale", "比例"),
        ("status", "比例状态"),
        ("real", "真实长度"),
        ("real_dx", "真实 ΔX"),
        ("real_dy", "真实 ΔY"),
        ("tolerance", "精度"),
        ("note", "说明"),
    )

    def __init__(self, parent=None) -> None:
        super().__init__("测量结果", parent)
        lay = QVBoxLayout(self)
        self.title = QLabel("还没有测量。选择“测量”工具，点 A 再点 B（或按住拖动）。")
        self.title.setWordWrap(True)
        lay.addWidget(self.title)
        form = QFormLayout()
        self.labels: dict[str, QLabel] = {}
        for key, name in self.FIELDS:
            lab = _wrap_label("—")
            if key == "real":
                lab.setStyleSheet("font-size: 15pt; font-weight: bold;")
            elif key == "paper":
                lab.setStyleSheet("font-size: 12pt; font-weight: bold;")
            self.labels[key] = lab
            form.addRow(name, lab)
        lay.addLayout(form)

    def show_result(self, title: str, t: ResultText | None) -> None:
        self.title.setText(title)
        d = t.as_dict() if t is not None else {}
        for key, lab in self.labels.items():
            lab.setText(d.get(key, "—") or "—")

    def texts(self) -> dict[str, str]:
        return {k: lab.text() for k, lab in self.labels.items()} | {"title": self.title.text()}


class HistoryPanel(QWidget):
    deleteRequested = Signal(list)  # measurement ids
    exportRequested = Signal()
    noteEdited = Signal(str, str)  # id, note
    rowActivated = Signal(str)  # id

    COLUMNS = ("#", "页", "区域", "图纸长度", "真实长度", "比例", "状态", "备注")

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        row = QHBoxLayout()
        self.page_only = QCheckBox("只显示本页")
        self.delete_btn = QPushButton("删除所选")
        self.export_btn = QPushButton("导出 CSV…")
        row.addWidget(self.page_only)
        row.addStretch(1)
        row.addWidget(self.delete_btn)
        row.addWidget(self.export_btn)
        lay.addLayout(row)
        self.table = QTableWidget(0, len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        lay.addWidget(self.table)
        self._ids: list[str] = []
        self._filling = False
        self.delete_btn.clicked.connect(self._delete)
        self.export_btn.clicked.connect(self.exportRequested.emit)
        self.table.itemChanged.connect(self._item_changed)
        self.table.itemDoubleClicked.connect(self._double)

    def set_rows(self, rows: list[tuple[str, list[str], str]]) -> None:
        """rows: (id, [cells without note], note)."""
        self._filling = True
        self.table.setRowCount(len(rows))
        self._ids = []
        for i, (mid, cells, note) in enumerate(rows):
            self._ids.append(mid)
            for j, c in enumerate(cells):
                it = QTableWidgetItem(c)
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                if j >= 3:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.table.setItem(i, j, it)
            it = QTableWidgetItem(note)
            it.setToolTip("双击编辑备注")
            self.table.setItem(i, len(cells), it)
        self._filling = False
        if rows:
            self.table.scrollToBottom()

    def cell_texts(self) -> list[list[str]]:
        out = []
        for i in range(self.table.rowCount()):
            out.append([self.table.item(i, j).text() for j in range(self.table.columnCount())])
        return out

    def _delete(self) -> None:
        rows = sorted({i.row() for i in self.table.selectedIndexes()})
        ids = [self._ids[r] for r in rows if r < len(self._ids)]
        if ids:
            self.deleteRequested.emit(ids)

    def _item_changed(self, item: QTableWidgetItem) -> None:
        if self._filling or item.column() != len(self.COLUMNS) - 1:
            return
        self.noteEdited.emit(self._ids[item.row()], item.text())

    def _double(self, item: QTableWidgetItem) -> None:
        if item.column() != len(self.COLUMNS) - 1:
            self.rowActivated.emit(self._ids[item.row()])


def colored(text: str, color: str) -> str:
    return f'<span style="color:{color}">{text}</span>'


__all__ = ["ScalePanel", "ResultPanel", "HistoryPanel", "parse_scale", "STATUS_COLORS", "colored", "QColor"]
