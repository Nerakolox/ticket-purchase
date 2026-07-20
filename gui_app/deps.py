"""依赖检测：模块探测 + 弹窗 UI。"""

import subprocess
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QVBoxLayout, QWidget,
)

from .styles import ROW_H

# 顺序即显示顺序: (import 名, pip 包名, 用途, 是否必需)
DEP_ITEMS = [
    ("PySide6", "PySide6", "GUI 本体", True),
    ("selenium", "selenium", "Web 端抢票", True),
    ("chromedriver_autoinstaller", "chromedriver-autoinstaller", "Web 端自动下载 driver", True),
    ("appium", "Appium-Python-Client", "移动端抢票（可选）", False),
]


def probe_module(mod: str) -> bool:
    r = subprocess.run([sys.executable, "-c", f"import {mod}"], capture_output=True)
    return r.returncode == 0


class DepsDialog(QDialog):
    """依赖检测对话框：列出各模块状态，附 Win/Mac 一键复制的安装命令。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("依赖检测")
        self.resize(560, 520)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 16)
        layout.setSpacing(12)

        title = QLabel("Python 依赖状态")
        title.setStyleSheet("font-size:15px; font-weight:600; color:#0f172a;")
        layout.addWidget(title)

        py_info = QLabel(
            f"当前解释器: <code>{sys.executable}</code>  ｜  Python {sys.version.split()[0]}")
        py_info.setStyleSheet("color:#64748b; font-size:12px;")
        py_info.setTextFormat(Qt.RichText)
        py_info.setWordWrap(True)
        layout.addWidget(py_info)

        list_box = QVBoxLayout()
        list_box.setSpacing(6)
        missing_required = []
        missing_optional = []
        for mod, pip_name, purpose, required in DEP_ITEMS:
            ok = probe_module(mod)
            if not ok:
                (missing_required if required else missing_optional).append(pip_name)
            list_box.addWidget(self._row(mod, pip_name, purpose, required, ok))
        layout.addLayout(list_box)

        hint_lbl = QLabel("安装命令（复制到对应系统的终端执行）")
        hint_lbl.setStyleSheet("color:#334155; font-weight:500; margin-top:4px;")
        layout.addWidget(hint_lbl)

        if not missing_required and not missing_optional:
            done = QLabel("✓ 所有依赖已就绪")
            done.setStyleSheet("color:#16a34a; font-weight:500;")
            layout.addWidget(done)
        else:
            layout.addWidget(self._install_block(
                "macOS / Linux", missing_required, missing_optional, mac=True))
            layout.addWidget(self._install_block(
                "Windows (PowerShell / CMD)", missing_required, missing_optional, mac=False))

        appium_tip = QLabel(
            "移动端还需运行 Appium Server：<br>"
            "&nbsp;&nbsp;macOS: <code>brew install node && npm i -g appium && appium driver install uiautomator2</code><br>"
            "&nbsp;&nbsp;Windows: 先装 <a href='https://nodejs.org/'>Node.js</a>，再执行 <code>npm i -g appium</code><br>"
            "&nbsp;&nbsp;启动: <code>appium --port 4723</code>")
        appium_tip.setTextFormat(Qt.RichText)
        appium_tip.setOpenExternalLinks(True)
        appium_tip.setWordWrap(True)
        appium_tip.setStyleSheet(
            "color:#475569; background:#f8fafc; border:1px solid #e2e8f0;"
            "border-radius:8px; padding:10px; font-size:12px;")
        layout.addWidget(appium_tip)

        btns = QDialogButtonBox(QDialogButtonBox.Close)
        btns.rejected.connect(self.reject)
        btns.accepted.connect(self.accept)
        layout.addWidget(btns)

    def _row(self, mod: str, pip_name: str, purpose: str, required: bool, ok: bool) -> QWidget:
        w = QWidget()
        w.setFixedHeight(ROW_H)
        lay = QHBoxLayout(w)
        lay.setContentsMargins(10, 0, 10, 0)
        lay.setSpacing(10)

        badge = QLabel("✓ 已安装" if ok else "✗ 未安装")
        badge.setFixedWidth(80)
        badge.setAlignment(Qt.AlignCenter)
        badge.setStyleSheet(
            f"color:{'#16a34a' if ok else '#dc2626'};"
            f"background:{'#f0fdf4' if ok else '#fef2f2'};"
            f"border:1px solid {'#bbf7d0' if ok else '#fecaca'};"
            "border-radius:10px; padding:2px 6px; font-size:11px; font-weight:500;")
        lay.addWidget(badge)

        name = QLabel(f"<b>{pip_name}</b>  <span style='color:#94a3b8;'>({mod})</span>")
        name.setTextFormat(Qt.RichText)
        lay.addWidget(name)
        lay.addStretch()

        tag = QLabel(purpose + ("" if required else "  · 可选"))
        tag.setStyleSheet("color:#64748b; font-size:12px;")
        lay.addWidget(tag)

        w.setStyleSheet("QWidget{background:#ffffff; border:1px solid #e2e8f0; border-radius:8px;}")
        return w

    def _install_block(self, title: str, required: list, optional: list, mac: bool) -> QWidget:
        pip_cmd = "pip3 install" if mac else "pip install"
        lines = []
        if required:
            lines.append(f"{pip_cmd} {' '.join(required)}")
        if optional:
            lines.append(f"# 可选（移动端）\n{pip_cmd} {' '.join(optional)}")

        wrap = QWidget()
        v = QVBoxLayout(wrap)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(4)

        head = QHBoxLayout()
        head.setSpacing(8)
        lbl = QLabel(title)
        lbl.setStyleSheet("color:#475569; font-size:12px; font-weight:500;")
        head.addWidget(lbl)
        head.addStretch()
        copy_btn = QPushButton("复制")
        copy_btn.setCursor(Qt.PointingHandCursor)
        copy_btn.setFixedHeight(26)
        copy_btn.setStyleSheet("QPushButton{padding:2px 12px; font-size:11px;}")
        head.addWidget(copy_btn)
        v.addLayout(head)

        box = QTextEdit()
        box.setReadOnly(True)
        box.setPlainText("\n".join(lines))
        box.setFixedHeight(64 if optional else 40)
        box.setStyleSheet(
            "QTextEdit{background:#0f172a; color:#e2e8f0; border-radius:6px;"
            "padding:8px; font-family:'Menlo','Consolas',monospace; font-size:12px;}")
        v.addWidget(box)

        def do_copy():
            QApplication.clipboard().setText(box.toPlainText())
            copy_btn.setText("已复制")
            QApplication.processEvents()

        copy_btn.clicked.connect(do_copy)
        return wrap
