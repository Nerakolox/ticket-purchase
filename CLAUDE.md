# CLAUDE.md

This file contains project-specific context and instructions for Claude.

## Project Overview
Python project for ticket purchasing automation on Damai.com

## Testing Commands
- Run tests: `poetry run test` or `poetry run tests`
- Run with coverage: `poetry run pytest --cov`

## Development Guidelines
- Use Poetry for dependency management
- Follow pytest conventions for test organization
- Maintain 80% test coverage threshold

---

# 桌面 GUI (gui.py + gui_app/)

在 `damai/` 和 `damai_appium/` 之上叠加的 PySide6 桌面界面。用户接入见 `DESKTOP.md`；下面是给 Claude 的开发约定。

> 历史：v0 基于 Tauri + Rust + HTML/JS，因维护成本和打包体积权衡，v1 起重写为纯 Python + PySide6。**不要再引入 Tauri / Cargo / npm 相关流程或 `damai-app/` 目录。**

## 架构

- **GUI**: PySide6 (Qt for Python)
- **进程模型**: GUI 用 `QProcess` 以子进程方式启动 `damai/damai.py` 或 `damai_appium/damai_app_v2.py`，`MergedChannels` 合并 stdout/stderr 逐行推送到日志区。不要引入 IPC / socket。

## 目录（GUI 相关）

```
ticket-purchase/
├── gui.py                     # 精简入口，仅 from gui_app import run
└── gui_app/
    ├── __init__.py            # 暴露 run() / MainWindow
    ├── main_window.py         # 主窗口、按钮行、子进程管理、日志
    ├── forms.py               # WebConfigForm / MobileConfigForm
    ├── widgets.py             # UserListWidget / OptionalDateEdit / hint
    ├── deps.py                # probe_module / DEP_ITEMS / DepsDialog
    ├── styles.py              # APP_QSS + ROW_H
    └── paths.py               # BASE_DIR / WEB_DIR / MOBILE_DIR / SAVED_CONFIG
```

## 运行命令
- **启动 GUI**: `python3 gui.py`
- **单独跑 Web 抢票脚本**: `cd damai && python3 -u damai.py`
- **单独跑移动端脚本**: `cd damai_appium && python3 -u damai_app_v2.py`
- **运行 Python 测试**: `poetry run pytest`

## 代码约定

1. **GUI 组件**
   - 拆分见上表；单个模块不重回单文件
   - 样式集中在 `gui_app/styles.py` (`APP_QSS`)，遵循现有 Shadcn 风格配色
   - 表单类实现 `to_config()` / `from_config()` 双向映射，`to_config()` 中做输入校验并抛 `ValueError`
   - 与脚本通信：写 `damai/config.json` 或 `damai_appium/config.jsonc` 后启动子进程，不要引入 IPC / socket
2. **Python 核心**
   - 保持 `damai/` 与 `damai_appium/` 现有配置字段和读取方式，改动前先看 GUI 的 `to_config()` 是否兼容
   - 脚本必须能通过 `python3 -u <script>` 直接跑（无缓冲），日志走 stdout
3. **配置文件**
   - `gui_config.json` 结构：`{"web": {...WebConfig}, "mobile": {...MobileConfig}}`
   - Web 用 `damai/config.json`，移动端用 `damai_appium/config.jsonc`（脚本本身允许 JSONC）
   - 全部含个人信息，禁止提交（`.gitignore` 中已忽略）

## 关键实现要点

### 1. 子进程调用 (`main_window.py`)
- `QProcess.setWorkingDirectory(work_dir)`：脚本按“工作目录 = 脚本所在目录”读 `config.json`
- `setProcessChannelMode(MergedChannels)`：stderr 合流，方便逐行着色
- 启动参数固定 `["-u", str(script)]`，确保实时日志
- `closeEvent` 里 `proc.kill()`，避免关窗后残留子进程

### 2. 依赖 & 环境预检 (`deps.py` + `main_window.check_deps`)
- `probe_module(mod)`：用 `subprocess.run([sys.executable, "-c", f"import {mod}"])` 探测模块
- 移动端还要 `socket.create_connection` 探测 Appium Server 端口，未通就阻断启动
- `DepsDialog` 按当前系统输出 macOS/Windows 双份 `pip` 安装命令，可一键复制

### 3. 观演人动态列表 (`widgets.UserListWidget`)
- 至少保留一行；删除最后一行时改为清空而非移除
- **必须显式重算 `minimumHeight = (n+1)*ROW_H + n*6` 并同步 `maximumHeight`**，否则嵌在 `QFormLayout` 里会被 sizeHint 缓存卡住高度，导致新加的行挤压已有输入框。改动此控件时不要移除 `_reflow_height()` 调用。
- `names()` 过滤空字符串

### 4. 可选日期 (`widgets.OptionalDateEdit`)
- 未勾选“指定日期”时 `value()` 返回空串；`to_config()` 里以此决定要不要写 `dates` / `date` 字段

## 打包
PyInstaller：
```bash
pyinstaller --windowed --name "大麦抢票助手" gui.py
```
产物在 `dist/`。macOS 签名/公证按需处理。

## GUI 手测清单
- [ ] Web 端表单校验（缺 URL、缺观演人）
- [ ] 移动端表单校验（缺关键词、缺观演人）
- [ ] 观演人加到 5+ 行时输入框高度不被压扁
- [ ] 保存/加载 `gui_config.json`（两个页签互不覆盖）
- [ ] 启动子进程后日志实时刷新、退出码正确
- [ ] 停止按钮能优雅 terminate，超时后 kill
- [ ] 关窗时子进程被清理
- [ ] 依赖检测对话框在 mac/win 各显示对应命令

## 安全
1. `gui_config.json` 与脚本 `config.json` / `config.jsonc` 含真实观演人、URL、票档，不能进 Git
2. 不在 GUI 中存储大麦账号密码；登录一律走浏览器 / APP 本身
3. 子进程一律使用 `sys.executable`，不要拼字符串命令，避免注入

## 已知限制
1. 移动端仅支持 Android，iOS 需自行接入 Appium + Xcode
2. 需要手动在浏览器 / APP 完成登录
3. Chromedriver 版本随 Chrome 升级可能失配，`chromedriver-autoinstaller` 覆盖大多数情况

---

**维护者**: @nerakolo
**最后更新**: 2026-07-20