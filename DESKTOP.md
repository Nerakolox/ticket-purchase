# 大麦抢票桌面应用 (Damai Desktop GUI)

基于 PySide6 的可视化抢票界面，直接调用本仓库的 `damai/` (Web 端) 和 `damai_appium/` (移动端) 脚本。

> 早期版本基于 Tauri + Rust，因维护成本与打包复杂度较高，已重写为纯 Python + PySide6 方案。

## GUI 目录结构

```
ticket-purchase/
├── gui.py                     # PySide6 主程序（入口）
├── gui_app/                   # GUI 组件包
│   ├── __init__.py            # 暴露 run() / MainWindow
│   ├── main_window.py         # 主窗口、子进程管理
│   ├── forms.py               # Web / 移动端配置表单
│   ├── widgets.py             # UserListWidget / OptionalDateEdit
│   ├── deps.py                # 依赖检测对话框
│   ├── styles.py              # QSS + ROW_H 等常量
│   └── paths.py               # 配置路径
├── damai/                     # Web 端抢票 (Selenium)
│   ├── damai.py               # 脚本入口
│   └── config.json            # GUI 生成的配置
├── damai_appium/              # 移动端抢票 (Appium)
│   ├── damai_app_v2.py        # 脚本入口
│   └── config.jsonc           # GUI 生成的配置
├── gui_config.json            # GUI 自身配置存档（Web/移动端各一份）
└── pyproject.toml
```

GUI 通过 `QProcess` 直接以子进程方式调用 `damai/damai.py` 或 `damai_appium/damai_app_v2.py`，实时把 stdout/stderr 显示到日志区。

## 功能特性

- 可视化配置：无需手编 JSON，通过表单配置抢票参数
- 双端支持：Web 端 (Selenium) + 移动端 (Appium)
- 跨平台：macOS / Windows / Linux 均可运行（依赖 Python + Qt）
- 实时日志：捕获脚本 stdout/stderr，等级着色显示
- 配置存档：`gui_config.json` 保存 Web/移动端各自的最近一次配置
- 依赖预检：启动前检查 `selenium` / `chromedriver-autoinstaller` / `appium` 与 Appium 服务器可达性

## 快速开始

### 前置要求

- **Python**: 3.9+
- **Chrome 浏览器**：Web 端抢票需要
- **Android 设备/模拟器 + Appium Server + Android SDK**：移动端抢票需要（可选）

### 安装依赖（macOS）

```bash
# 1. 装 Python（如已有 3.9+ 可跳过）
brew install python@3.11

# 2. 装 Python 侧依赖
pip3 install PySide6 selenium chromedriver-autoinstaller

# 3. 移动端还需要（可选）
pip3 install Appium-Python-Client
brew install node
npm install -g appium
appium driver install uiautomator2
```

启动 GUI：

```bash
python3 gui.py
```

启动 Appium Server（仅移动端）：

```bash
appium --port 4723
```

### 安装依赖（Windows）

```powershell
# 1. 装 Python 3.11
#    去 https://www.python.org/downloads/windows/ 下载安装
#    安装时勾选 "Add Python to PATH"

# 2. 装 Python 侧依赖
pip install PySide6 selenium chromedriver-autoinstaller

# 3. 移动端还需要（可选）
pip install Appium-Python-Client
#    再去 https://nodejs.org/ 装 Node.js LTS
npm install -g appium
appium driver install uiautomator2
```

启动 GUI：

```powershell
python gui.py
```

启动 Appium Server（仅移动端）：

```powershell
appium --port 4723
```

### 使用 Poetry（可选）

如果习惯 Poetry 管理依赖，`pyproject.toml` 里也定义了 Python 侧依赖：

```bash
poetry install
poetry run python gui.py
```

### 依赖检测

GUI 启动后点右下角 **“依赖检测”** 按钮，会列出各模块安装状态，并按当前系统给出可一键复制的 `pip` 安装命令。缺什么装什么，不用记 pip 包名。

## 使用说明

### Web 端

1. 在 GUI 中切到 “🌐 Web 端” 页签
2. 填写演出详情页 URL、观演人（可多个）、可选的城市/日期/票价
3. 首次建议 **关闭“自动提交订单”**，先跑通流程
4. 点击 “开始抢票”，在弹出的浏览器中完成登录
5. 脚本自动轮询开票、下单

### 移动端

1. 连接 Android 设备并启动 Appium：`appium --port 4723`
2. 确认 `adb devices` 能看到设备，且大麦 APP 已登录
3. GUI 切到 “📱 移动端” 页签，填写关键词/城市/日期/票价/票价索引
4. 点击 “开始抢票”

### 配置存取

- **保存配置**：把当前页签的表单写入 `gui_config.json`
- **加载配置**：GUI 启动时会自动加载；也可手动点击按钮重新载入
- 每次“开始抢票”会同步把配置写到脚本读取的 `damai/config.json` 或 `damai_appium/config.jsonc`

## 打包分发（可选）

推荐使用 PyInstaller：

```bash
pip3 install pyinstaller
pyinstaller --windowed --name "大麦抢票助手" gui.py
# 产物: dist/大麦抢票助手/
```

macOS 下如需签名/公证，参考 Apple Developer 文档。

## 注意事项

1. **合法使用**：仅供学习研究，请遵守大麦网使用条款
2. **敏感信息**：`gui_config.json` 与脚本 `config.json` 已在 `.gitignore` 中忽略，不要提交
3. **首次运行**：建议关闭“自动提交订单”，跑通链路后再打开
4. **移动端限制**：目前仅支持 Android；iOS 需自行接入 Appium + Xcode
5. **网络环境**：抢票对网络稳定性敏感，提前打开应用

## 故障排除

| 现象 | 处理 |
| --- | --- |
| `ModuleNotFoundError: PySide6` | `pip3 install PySide6` |
| Web 端启动即报 selenium 错 | `pip3 install selenium chromedriver-autoinstaller` |
| 移动端提示 “无法连接 Appium 服务器” | 终端跑 `appium --port 4723`，再确认 `adb devices` |
| 中文乱码 / 界面字体奇怪 | 系统需安装 PingFang / 苹方 / 微软雅黑 之一 |

## 许可证

本项目仅供学习和研究使用，请勿用于商业用途。

---

**维护者**: @nerakolo
**最后更新**: 2026-07-20
