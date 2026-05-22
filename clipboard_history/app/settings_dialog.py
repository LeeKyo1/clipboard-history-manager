"""设置对话框"""

import json
import os
import sys
import winreg

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox,
    QPushButton, QGroupBox, QFormLayout,
)

from app.database import DATA_DIR, get_stats
from app.styles import (
    COLOR_BG, COLOR_PRIMARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    FONT_FAMILY, FONT_SIZE_BODY,
    SETTINGS_WIDTH, SETTINGS_RADIUS,
)

SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
APP_NAME = "ClipboardHistory"
RETENTION_OPTIONS = {"1天": 1, "3天": 3, "5天": 5, "7天": 7, "永久": 0}


def load_settings() -> dict:
    """加载设置，返回默认值如果文件不存在"""
    defaults = {"retention_days": 7, "auto_start": False}
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            defaults.update(loaded)
        except Exception:
            pass
    return defaults


def save_settings(settings: dict):
    """保存设置到文件"""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)


def get_auto_start() -> bool:
    """读取注册表，检查是否设置了开机自启"""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_READ
        )
        value, _ = winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        return True
    except FileNotFoundError:
        return False


def set_auto_start(enable: bool):
    """设置或取消开机自启（写入/删除注册表项）"""
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0, winreg.KEY_SET_VALUE
    )
    if enable:
        exe_path = sys.executable
        # 如果是从打包后的 exe 运行
        if getattr(sys, 'frozen', False):
            exe_path = sys.argv[0]
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}"')
    else:
        try:
            winreg.DeleteValue(key, APP_NAME)
        except FileNotFoundError:
            pass
    winreg.CloseKey(key)


class SettingsDialog(QDialog):
    """设置对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._settings = load_settings()
        self._setup_ui()
        self._load_to_ui()

    def _setup_ui(self):
        self.setWindowTitle("设置")
        self.setFixedWidth(SETTINGS_WIDTH)
        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setStyleSheet(f"""
            QDialog {{
                background: {COLOR_BG};
                border: 1px solid {COLOR_PRIMARY};
                border-radius: {SETTINGS_RADIUS}px;
            }}
            QLabel {{
                font-family: "{FONT_FAMILY}";
                font-size: {FONT_SIZE_BODY}px;
                color: {COLOR_TEXT_PRIMARY};
            }}
            QGroupBox {{
                font-family: "{FONT_FAMILY}";
                font-size: {FONT_SIZE_BODY}px;
                font-weight: bold;
                color: {COLOR_TEXT_PRIMARY};
                border: 1px solid #E8E8E8;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 18px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }}
            QComboBox {{
                font-family: "{FONT_FAMILY}";
                font-size: {FONT_SIZE_BODY}px;
                padding: 6px 10px;
                border: 1px solid #D0D0D0;
                border-radius: 6px;
                background: #FAFAFA;
            }}
            QComboBox:hover {{
                border-color: {COLOR_PRIMARY};
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 8px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # 标题
        title = QLabel("⚙️  设置")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLOR_TEXT_PRIMARY};")
        layout.addWidget(title)

        # 保留时长
        retention_group = QGroupBox("数据保留")
        retention_form = QFormLayout(retention_group)
        self._retention_combo = QComboBox()
        self._retention_combo.addItems(list(RETENTION_OPTIONS.keys()))
        retention_form.addRow("保留时长：", self._retention_combo)
        layout.addWidget(retention_group)

        # 开机自启
        startup_group = QGroupBox("系统")
        startup_form = QFormLayout(startup_group)
        self._auto_start_cb = QCheckBox("开机自动启动")
        self._auto_start_cb.setStyleSheet(f"""
            QCheckBox {{
                font-family: "{FONT_FAMILY}";
                font-size: {FONT_SIZE_BODY}px;
                color: {COLOR_TEXT_PRIMARY};
            }}
        """)
        startup_form.addRow(self._auto_start_cb)
        layout.addWidget(startup_group)

        # 统计信息
        stats_group = QGroupBox("数据统计")
        stats_layout = QVBoxLayout(stats_group)
        self._stats_label = QLabel("加载中...")
        self._stats_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY};")
        stats_layout.addWidget(self._stats_label)
        layout.addWidget(stats_group)

        layout.addStretch()

        # 底部按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet(self._btn_style(primary=False))

        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self._on_save)
        save_btn.setStyleSheet(self._btn_style(primary=True))

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def _load_to_ui(self):
        # 保留时长
        days = self._settings.get("retention_days", 7)
        text = {v: k for k, v in RETENTION_OPTIONS.items()}.get(days, "7天")
        index = self._retention_combo.findText(text)
        if index >= 0:
            self._retention_combo.setCurrentIndex(index)

        # 开机自启
        self._auto_start_cb.setChecked(get_auto_start())

        # 统计
        self._update_stats()

    def _update_stats(self):
        stats = get_stats()
        self._stats_label.setText(f"已记录 {stats['count']} 条，占用约 {stats['size_mb']} MB")

    def _on_save(self):
        retention_text = self._retention_combo.currentText()
        self._settings["retention_days"] = RETENTION_OPTIONS[retention_text]
        save_settings(self._settings)
        set_auto_start(self._auto_start_cb.isChecked())
        self.accept()

    @property
    def retention_days(self) -> int:
        return self._settings.get("retention_days", 7)

    @staticmethod
    def _btn_style(primary: bool) -> str:
        if primary:
            return f"""
                QPushButton {{
                    background: {COLOR_PRIMARY};
                    color: {COLOR_TEXT_PRIMARY};
                    border: none;
                    border-radius: 6px;
                    padding: 8px 24px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background: #C0B0CC;
                }}
            """
        return f"""
            QPushButton {{
                background: #F0F0F0;
                color: {COLOR_TEXT_PRIMARY};
                border: none;
                border-radius: 6px;
                padding: 8px 24px;
            }}
            QPushButton:hover {{
                background: #E0E0E0;
            }}
        """
