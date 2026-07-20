from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "damai"
MOBILE_DIR = BASE_DIR / "damai_appium"
# GUI 自己的配置存档（与脚本读取的 config.json 分开，避免互相覆盖）
SAVED_CONFIG = BASE_DIR / "gui_config.json"
