"""集中放全局样式与共享常量。"""

ROW_H = 34  # 观演人单行高度，保证嵌在 QFormLayout 里也不会被压扁

APP_QSS = """
* {
    font-family: "PingFang SC", "Helvetica Neue", sans-serif;
    font-size: 13px;
}
QMainWindow, QWidget#central {
    background: #f8fafc;
}

/* ---- 页签 ---- */
QTabWidget::pane {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    background: #ffffff;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: #64748b;
    padding: 8px 20px;
    margin-right: 4px;
    border: 1px solid transparent;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #e2e8f0;
    border-bottom-color: #ffffff;
}
QTabBar::tab:hover:!selected {
    color: #0f172a;
}

/* ---- 表单 ---- */
QLabel {
    color: #334155;
}
QLineEdit, QSpinBox, QDateEdit {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 7px 10px;
    color: #0f172a;
    selection-background-color: #3b82f6;
}
QLineEdit:focus, QSpinBox:focus, QDateEdit:focus {
    border: 1.5px solid #3b82f6;
}
QLineEdit:disabled, QDateEdit:disabled {
    background: #f8fafc;
    color: #94a3b8;
}
QLineEdit::placeholder {
    color: #94a3b8;
}
QDateEdit::drop-down {
    width: 24px;
    border: none;
}
QCalendarWidget QWidget {
    alternate-background-color: #f1f5f9;
}
QCalendarWidget QAbstractItemView:enabled {
    selection-background-color: #3b82f6;
    selection-color: #ffffff;
}
QSpinBox::up-button, QSpinBox::down-button {
    width: 18px;
    border: none;
    background: transparent;
}
QCheckBox {
    color: #334155;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1.5px solid #cbd5e1;
    border-radius: 4px;
    background: #ffffff;
}
QCheckBox::indicator:checked {
    background: #0f172a;
    border-color: #0f172a;
    image: url(none);
}

/* ---- 按钮 ---- */
QPushButton {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 8px 18px;
    font-weight: 500;
}
QPushButton:hover {
    background: #f1f5f9;
}
QPushButton:pressed {
    background: #e2e8f0;
}
QPushButton:disabled {
    color: #94a3b8;
    background: #f8fafc;
}
QPushButton#startBtn {
    background: #dc2626;
    color: #ffffff;
    border: none;
    font-weight: 600;
    padding: 9px 28px;
}
QPushButton#startBtn:hover {
    background: #b91c1c;
}
QPushButton#startBtn:disabled {
    background: #fca5a5;
}
QPushButton#stopBtn:enabled {
    color: #dc2626;
    border-color: #fca5a5;
}
QPushButton#stopBtn:enabled:hover {
    background: #fef2f2;
}

/* ---- 日志区 ---- */
QPlainTextEdit#logView {
    background: #0f172a;
    color: #cbd5e1;
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 10px;
}
QPlainTextEdit#logView QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 2px;
}
QPlainTextEdit#logView QScrollBar::handle:vertical {
    background: #334155;
    border-radius: 4px;
    min-height: 30px;
}
QPlainTextEdit#logView QScrollBar::add-line:vertical,
QPlainTextEdit#logView QScrollBar::sub-line:vertical {
    height: 0;
}

/* ---- 滚动条(通用) ---- */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
"""
