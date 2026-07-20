"""主窗口：串起表单、日志、子进程管理与配置存取。"""

import json
import socket
import subprocess
import sys
from datetime import datetime
from html import escape
from urllib.parse import urlparse

from PySide6.QtCore import QProcess, Qt
from PySide6.QtGui import QFont, QTextCursor
from PySide6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QPlainTextEdit, QPushButton, QScrollArea, QTabWidget, QVBoxLayout, QWidget,
)

from .deps import DepsDialog, probe_module
from .forms import MobileConfigForm, WebConfigForm
from .paths import MOBILE_DIR, SAVED_CONFIG, WEB_DIR
from .styles import APP_QSS
from .widgets import hint


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("大麦抢票助手")
        self.resize(900, 720)
        self.setMinimumSize(720, 560)
        self.proc: QProcess | None = None

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        # 顶部标题栏 + 状态徽章
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        title = QLabel("大麦抢票助手")
        title.setStyleSheet("font-size: 20px; font-weight: 700; color: #0f172a;")
        subtitle = QLabel("配置参数后点击开始，日志实时显示在下方")
        subtitle.setStyleSheet("color: #64748b; font-size: 12px;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()
        self.status_badge = QLabel("●  空闲")
        self.status_badge.setStyleSheet(
            "color:#64748b; background:#f1f5f9; border:1px solid #e2e8f0;"
            "border-radius:12px; padding:4px 14px; font-size:12px;")
        header.addWidget(self.status_badge)
        layout.addLayout(header)

        # 模式页签（每个表单套滚动区，观演人多起来也不撑窗）
        self.tabs = QTabWidget()
        self.web_form = WebConfigForm()
        self.mobile_form = MobileConfigForm()
        self.tabs.addTab(self._wrap_scroll(self.web_form), "🌐  Web 端")
        self.tabs.addTab(self._wrap_scroll(self.mobile_form), "📱  移动端")
        layout.addWidget(self.tabs)

        # 按钮行
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.start_btn = QPushButton("开始抢票")
        self.start_btn.setObjectName("startBtn")
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.stop_btn = QPushButton("停止")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.setEnabled(False)
        self.stop_btn.setCursor(Qt.PointingHandCursor)
        self.check_btn = QPushButton("依赖检测")
        self.save_btn = QPushButton("保存配置")
        self.load_btn = QPushButton("加载配置")
        self.clear_btn = QPushButton("清空日志")
        for b in (self.check_btn, self.save_btn, self.load_btn, self.clear_btn):
            b.setCursor(Qt.PointingHandCursor)
        btn_row.addWidget(self.start_btn)
        btn_row.addWidget(self.stop_btn)
        btn_row.addStretch()
        btn_row.addWidget(self.check_btn)
        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.load_btn)
        btn_row.addWidget(self.clear_btn)
        layout.addLayout(btn_row)

        # 日志区
        self.log = QPlainTextEdit()
        self.log.setObjectName("logView")
        self.log.setReadOnly(True)
        self.log.setMaximumBlockCount(5000)
        mono = QFont("Menlo")
        mono.setPointSize(11)
        self.log.setFont(mono)
        layout.addWidget(self.log, stretch=1)

        layout.addWidget(hint(
            "Web 端依赖: pip3 install selenium chromedriver-autoinstaller ｜ "
            "移动端还需: Appium-Python-Client + 运行中的 Appium 服务器 ｜ 仅供学习使用"))

        # 信号
        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.save_btn.clicked.connect(self.save_config)
        self.load_btn.clicked.connect(self.load_config)
        self.clear_btn.clicked.connect(self.log.clear)
        self.check_btn.clicked.connect(self.show_deps_dialog)

        self.load_config(silent=True)
        self.append_log("应用已启动", "ok")

    # ------------------------------------------------------------ 布局辅助

    def _wrap_scroll(self, form: QWidget) -> QScrollArea:
        sa = QScrollArea()
        sa.setWidget(form)
        sa.setWidgetResizable(True)
        sa.setFrameShape(QScrollArea.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        return sa

    # ------------------------------------------------------------ 依赖检测

    def show_deps_dialog(self):
        DepsDialog(self).exec()

    # ------------------------------------------------------------ 状态徽章

    def set_status(self, running: bool):
        if running:
            self.status_badge.setText("●  运行中")
            self.status_badge.setStyleSheet(
                "color:#16a34a; background:#f0fdf4; border:1px solid #bbf7d0;"
                "border-radius:12px; padding:4px 14px; font-size:12px;")
        else:
            self.status_badge.setText("●  空闲")
            self.status_badge.setStyleSheet(
                "color:#64748b; background:#f1f5f9; border:1px solid #e2e8f0;"
                "border-radius:12px; padding:4px 14px; font-size:12px;")

    # ------------------------------------------------------------ 日志

    def append_log(self, text: str, level: str = "info"):
        colors = {"ok": "#4ade80", "err": "#f87171", "info": "#cbd5e1"}
        color = colors.get(level, "#cbd5e1")
        ts = datetime.now().strftime("%H:%M:%S")
        self.log.appendHtml(
            f'<span style="color:#475569">[{ts}]</span> '
            f'<span style="color:{color}">{escape(text)}</span>')
        self.log.moveCursor(QTextCursor.End)

    # ------------------------------------------------------------ 依赖预检（启动前）

    def check_deps(self, mobile: bool) -> bool:
        mods = [("selenium", "selenium")]
        if mobile:
            mods.append(("appium", "Appium-Python-Client"))
        else:
            mods.append(("chromedriver_autoinstaller", "chromedriver-autoinstaller"))

        missing = [pip_name for mod, pip_name in mods if not probe_module(mod)]
        if missing:
            cmd = f"pip3 install {' '.join(missing)}"
            self.append_log(f"缺少依赖: {', '.join(missing)}", "err")
            self.append_log(f"请运行: {cmd}", "err")
            QMessageBox.warning(self, "缺少依赖",
                                f"请先在终端运行:\n\n{cmd}\n\n或点击“依赖检测”查看 Win/Mac 命令")
            return False

        if mobile:
            u = urlparse(self.mobile_form.server_url.text().strip())
            try:
                with socket.create_connection((u.hostname or "127.0.0.1", u.port or 4723), timeout=3):
                    pass
            except OSError:
                self.append_log("无法连接 Appium 服务器，请先运行: appium --port 4723", "err")
                QMessageBox.warning(self, "Appium 未启动",
                                    "无法连接 Appium 服务器。\n\n请先在终端运行:\nappium --port 4723\n\n"
                                    "并确认设备已连接 (adb devices)")
                return False
        return True

    # ------------------------------------------------------------ 启动/停止

    def start(self):
        mobile = self.tabs.currentIndex() == 1
        form = self.mobile_form if mobile else self.web_form

        try:
            cfg = form.to_config()
        except ValueError as e:
            self.append_log(str(e), "err")
            QMessageBox.warning(self, "配置错误", str(e))
            return

        if not self.check_deps(mobile):
            return

        work_dir = MOBILE_DIR if mobile else WEB_DIR
        cfg_file = work_dir / ("config.jsonc" if mobile else "config.json")
        cfg_file.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        script = work_dir / ("damai_app_v2.py" if mobile else "damai.py")

        self.append_log(f"配置已写入: {cfg_file}", "info")
        self.append_log(f"启动脚本: {script}", "info")
        self.append_log("=" * 60, "info")

        self.proc = QProcess(self)
        self.proc.setWorkingDirectory(str(work_dir))
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self.on_output)
        self.proc.finished.connect(self.on_finished)
        self.proc.start(sys.executable, ["-u", str(script)])

        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.set_status(True)

    def on_output(self):
        data = self.proc.readAllStandardOutput().data().decode("utf-8", errors="replace")
        for line in data.splitlines():
            if line.strip():
                level = "err" if ("Error" in line or "✗" in line or "Traceback" in line) else "info"
                self.append_log(line, level)

    def on_finished(self, code, _status):
        self.append_log("=" * 60, "info")
        self.append_log(f"进程已结束 (退出码 {code})", "ok" if code == 0 else "err")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.set_status(False)
        self.proc = None

    def stop(self):
        if self.proc:
            self.append_log("正在停止...", "info")
            self.proc.terminate()
            if not self.proc.waitForFinished(3000):
                self.proc.kill()

    # ------------------------------------------------------------ 配置存取

    def save_config(self):
        data = {}
        if SAVED_CONFIG.exists():
            try:
                data = json.loads(SAVED_CONFIG.read_text(encoding="utf-8"))
            except Exception:
                data = {}
        mobile = self.tabs.currentIndex() == 1
        form = self.mobile_form if mobile else self.web_form
        try:
            data["mobile" if mobile else "web"] = form.to_config()
        except ValueError as e:
            QMessageBox.warning(self, "配置错误", str(e))
            return
        SAVED_CONFIG.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.append_log(f"配置已保存: {SAVED_CONFIG}", "ok")

    def load_config(self, silent=False):
        if not SAVED_CONFIG.exists():
            if not silent:
                self.append_log("尚无已保存的配置", "err")
            return
        try:
            data = json.loads(SAVED_CONFIG.read_text(encoding="utf-8"))
        except Exception as e:
            self.append_log(f"配置读取失败: {e}", "err")
            return
        if "web" in data:
            self.web_form.from_config(data["web"])
        if "mobile" in data:
            self.mobile_form.from_config(data["mobile"])
        if not silent:
            self.append_log("配置加载成功", "ok")

    def closeEvent(self, event):
        if self.proc:
            self.proc.kill()
        event.accept()


def run():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_QSS)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
