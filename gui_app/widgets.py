"""通用小控件。"""

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QCheckBox, QDateEdit, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QSizePolicy, QToolButton, QVBoxLayout, QWidget,
)

from .styles import ROW_H


def hint(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setStyleSheet("color: #94a3b8; font-size: 11px;")
    return lab


ROW_SPACING = 6


class UserListWidget(QWidget):
    """观演人列表：每人一行输入框 + 删除按钮，可动态添加。

    嵌套在 QFormLayout 里时不能依赖 sizeHint 缓存，需显式 setMinimumHeight
    (n+1) * ROW_H + n * ROW_SPACING，其中 +1 是“添加观演人”按钮。
    """

    def __init__(self):
        super().__init__()
        self._rows = []
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(ROW_SPACING)

        self.rows_box = QVBoxLayout()
        self.rows_box.setSpacing(ROW_SPACING)
        outer.addLayout(self.rows_box)

        self.add_btn = QPushButton("＋ 添加观演人")
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.setFixedHeight(ROW_H)
        self.add_btn.setStyleSheet(
            "QPushButton{border:1px dashed #cbd5e1; color:#64748b; background:transparent;"
            "padding:6px; border-radius:6px; font-size:12px;}"
            "QPushButton:hover{border-color:#3b82f6; color:#3b82f6;}")
        self.add_btn.clicked.connect(lambda: self.add_row())
        outer.addWidget(self.add_btn)

        self.add_row()

    def _reflow_height(self):
        """按当前行数强制刷新 minimumHeight，避免父 QFormLayout 用旧 sizeHint 挤压输入框。"""
        n = max(1, len(self._rows))
        h = (n + 1) * ROW_H + n * ROW_SPACING
        self.setMinimumHeight(h)
        self.setMaximumHeight(h)
        self.updateGeometry()

    def add_row(self, name: str = ""):
        row = QWidget()
        row.setFixedHeight(ROW_H)
        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        edit = QLineEdit(name)
        edit.setPlaceholderText(f"观演人 {len(self._rows) + 1}（与实名认证一致）")
        edit.setFixedHeight(ROW_H)
        lay.addWidget(edit)

        del_btn = QToolButton()
        del_btn.setText("✕")
        del_btn.setCursor(Qt.PointingHandCursor)
        del_btn.setFixedSize(ROW_H, ROW_H)
        del_btn.setStyleSheet(
            "QToolButton{border:none; color:#94a3b8; font-size:14px; padding:0;}"
            "QToolButton:hover{color:#dc2626;}")
        del_btn.clicked.connect(lambda: self.remove_row(row))
        lay.addWidget(del_btn)

        self.rows_box.addWidget(row)
        self._rows.append((row, edit))
        edit.setFocus()
        self._reflow_height()

    def remove_row(self, row: QWidget):
        if len(self._rows) <= 1:
            self._rows[0][1].clear()
            return
        for i, (w, _e) in enumerate(self._rows):
            if w is row:
                self._rows.pop(i)
                w.setParent(None)
                w.deleteLater()
                break
        self._reflow_height()

    def names(self) -> list:
        return [e.text().strip() for _w, e in self._rows if e.text().strip()]

    def set_names(self, names: list):
        for w, _e in self._rows:
            w.setParent(None)
            w.deleteLater()
        self._rows.clear()
        if not names:
            self.add_row()
        else:
            for n in names:
                self.add_row(n)
        self._reflow_height()


class OptionalDateEdit(QWidget):
    """日历日期选择器 + 「指定日期」复选框（不勾选则不按日期过滤）。"""

    def __init__(self, display_format: str = "yyyy-MM-dd"):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        self.enabled_cb = QCheckBox("指定日期")
        self.enabled_cb.setChecked(False)
        lay.addWidget(self.enabled_cb)

        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat(display_format)
        self.date_edit.setEnabled(False)
        self.date_edit.setMinimumWidth(140)
        lay.addWidget(self.date_edit)
        lay.addStretch()

        self.enabled_cb.toggled.connect(self.date_edit.setEnabled)

    def value(self, fmt: str) -> str:
        if not self.enabled_cb.isChecked():
            return ""
        return self.date_edit.date().toString(fmt)

    def set_value(self, text: str, qt_parse_fmt: str):
        if not text:
            self.enabled_cb.setChecked(False)
            return
        d = QDate.fromString(text, qt_parse_fmt)
        if d.isValid():
            self.enabled_cb.setChecked(True)
            self.date_edit.setDate(d)
        else:
            self.enabled_cb.setChecked(False)
