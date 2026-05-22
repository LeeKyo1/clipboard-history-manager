"""剪贴板历史管理器 — 程序入口"""

import sys
import os

# 确保 app 包可导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from app.database import init_db, clean_expired
from app.clipboard_monitor import ClipboardMonitor
from app.history_window import HistoryWindow
from app.settings_dialog import SettingsDialog, load_settings, set_auto_start
from app.hotkey import HotkeyManager
from app.tray_icon import TrayIcon
from app.styles import get_stylesheet


def main():
    # 防止多实例运行
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(get_stylesheet())

    # 初始化数据库
    init_db()

    # 清理过期数据
    settings = load_settings()
    clean_expired(settings.get("retention_days", 7))

    # 开启开机自启（根据上次设置）
    if settings.get("auto_start", True):
        try:
            set_auto_start(True)
        except Exception:
            pass

    # 剪贴板监听器
    monitor = ClipboardMonitor()

    # 历史面板窗口
    history_window = HistoryWindow(monitor=monitor)

    # 全局热键 Ctrl+Shift+V
    hotkey = HotkeyManager()
    hotkey.triggered.connect(lambda: _toggle_window(history_window))

    # 系统托盘
    tray = TrayIcon(history_window, SettingsDialog)

    # 启动监听
    monitor.start()

    # 注册热键（放在 monitor.start 之后，确保 Qt 事件循环已就绪）
    hotkey.register()

    # 显示托盘图标
    tray.show()

    print("剪贴板历史管理器已启动")
    print("  - 系统托盘图标已显示")
    print("  - Ctrl+Shift+V 打开历史面板")
    print("  - 右键托盘图标查看更多选项")

    sys.exit(app.exec())


def _toggle_window(window: HistoryWindow):
    """切换历史面板显示/隐藏"""
    if window.isVisible():
        window.hide()
        window.closed.emit()
    else:
        window.show_at_cursor()


if __name__ == "__main__":
    main()
