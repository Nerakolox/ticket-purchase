"""Web / 移动端配置表单。"""

import re

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QFormLayout, QLineEdit, QSpinBox, QWidget,
)

from .widgets import OptionalDateEdit, UserListWidget, hint


class WebConfigForm(QWidget):
    """Web 端配置表单。"""

    def __init__(self):
        super().__init__()
        form = QFormLayout(self)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignTop)
        form.setContentsMargins(24, 20, 24, 20)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(12)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

        self.target_url = QLineEdit()
        self.target_url.setPlaceholderText("https://detail.damai.cn/item.htm?id=xxx")
        form.addRow("演出 URL *", self.target_url)

        self.users = UserListWidget()
        form.addRow("观演人员 *", self.users)

        self.city = QLineEdit()
        self.city.setPlaceholderText("杭州（不带\"市\"，可空）")
        form.addRow("城市", self.city)

        self.date = OptionalDateEdit("yyyy-MM-dd")
        form.addRow("日期", self.date)

        self.price = QLineEdit()
        self.price.setPlaceholderText("680（纯数字，可空）")
        form.addRow("票价", self.price)

        self.max_retries = QSpinBox()
        self.max_retries.setRange(1, 100000)
        self.max_retries.setValue(1000)
        self.max_retries.setMinimumWidth(140)
        form.addRow("最大重试", self.max_retries)

        self.commit_order = QCheckBox("自动提交订单（首次建议关闭）")
        self.commit_order.setChecked(False)
        form.addRow("", self.commit_order)

        self.fast_mode = QCheckBox("快速模式")
        self.fast_mode.setChecked(True)
        form.addRow("", self.fast_mode)

    def to_config(self):
        url = self.target_url.text().strip()
        users = self.users.names()
        if not url:
            raise ValueError("请填写演出 URL")
        if not users:
            raise ValueError("请至少填写一位观演人")

        date = self.date.value("yyyy-MM-dd")

        price_raw = self.price.text().strip()
        m = re.search(r"\d+", price_raw) if price_raw else None
        price = m.group() if m else ""

        cfg = {
            "index_url": "https://www.damai.cn/",
            "login_url": "https://passport.damai.cn/login",
            "target_url": url,
            "users": users,
            "if_listen": True,
            "if_commit_order": self.commit_order.isChecked(),
            "max_retries": self.max_retries.value(),
            "fast_mode": self.fast_mode.isChecked(),
            "page_load_delay": 2,
        }
        city = self.city.text().strip().removesuffix("市")
        if city:
            cfg["city"] = city
        if date:
            cfg["dates"] = [date]
        if price:
            cfg["prices"] = [price]
        return cfg

    def from_config(self, cfg: dict):
        self.target_url.setText(cfg.get("target_url", ""))
        self.users.set_names(cfg.get("users", []))
        self.city.setText(cfg.get("city", ""))
        self.date.set_value((cfg.get("dates") or [""])[0], "yyyy-MM-dd")
        self.price.setText((cfg.get("prices") or [""])[0])
        self.max_retries.setValue(cfg.get("max_retries", 1000))
        self.commit_order.setChecked(cfg.get("if_commit_order", False))
        self.fast_mode.setChecked(cfg.get("fast_mode", True))


class MobileConfigForm(QWidget):
    """移动端配置表单。"""

    def __init__(self):
        super().__init__()
        form = QFormLayout(self)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignTop)
        form.setContentsMargins(24, 20, 24, 20)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(12)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

        self.keyword = QLineEdit()
        self.keyword.setPlaceholderText("周深（演出/艺人关键词）")
        form.addRow("搜索关键词 *", self.keyword)

        self.users = UserListWidget()
        form.addRow("观演人员 *", self.users)

        self.city = QLineEdit()
        self.city.setPlaceholderText("深圳（不带\"市\"）")
        form.addRow("城市", self.city)

        self.date = OptionalDateEdit("MM.dd")
        form.addRow("日期", self.date)

        self.price = QLineEdit()
        self.price.setPlaceholderText("内场1199元（与 APP 显示文字一致）")
        form.addRow("票价描述", self.price)

        self.price_index = QSpinBox()
        self.price_index.setRange(0, 50)
        self.price_index.setMinimumWidth(140)
        form.addRow("票价索引", self.price_index)
        form.addRow("", hint("第一个票价填 0，第二个填 1，以此类推"))

        self.server_url = QLineEdit("http://127.0.0.1:4723")
        form.addRow("Appium 地址", self.server_url)

        self.commit_order = QCheckBox("自动提交订单（首次建议关闭）")
        form.addRow("", self.commit_order)

    def to_config(self):
        keyword = self.keyword.text().strip()
        users = self.users.names()
        if not keyword:
            raise ValueError("请填写搜索关键词")
        if not users:
            raise ValueError("请至少填写一位观演人")

        return {
            "server_url": self.server_url.text().strip() or "http://127.0.0.1:4723",
            "keyword": keyword,
            "users": users,
            "city": self.city.text().strip().removesuffix("市"),
            "date": self.date.value("MM.dd"),
            "price": self.price.text().strip(),
            "price_index": self.price_index.value(),
            "if_commit_order": self.commit_order.isChecked(),
        }

    def from_config(self, cfg: dict):
        self.keyword.setText(cfg.get("keyword", ""))
        self.users.set_names(cfg.get("users", []))
        self.city.setText(cfg.get("city", ""))
        self.date.set_value(cfg.get("date", ""), "MM.dd")
        self.price.setText(cfg.get("price", ""))
        self.price_index.setValue(cfg.get("price_index", 0))
        self.server_url.setText(cfg.get("server_url", "http://127.0.0.1:4723"))
        self.commit_order.setChecked(cfg.get("if_commit_order", False))
