"""系统托盘图标与菜单"""

from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction
from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication

from app.styles import COLOR_PRIMARY


def _generate_icon() -> QIcon:
    """生成一个简单的淡紫色方形图标（用于系统托盘）"""
    pixmap = QPixmap(32, 32)
    pixmap.fill(QColor(0, 0, 0, 0))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor(COLOR_PRIMARY))
    painter.setPen(QColor("#B0A0BC"))
    painter.drawRoundedRect(4, 4, 24, 24, 6, 6)
    # 中间画一个小对勾
    painter.setPen(QColor("#FFFFFF"))
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawText(8, 22, "C")
    painter.end()
    return QIcon(pixmap)


class TrayIcon(QSystemTrayIcon):
    """系统托盘图标"""

    def __init__(self, history_window, settings_dialog_class, parent=None):
        super().__init__(parent)
        self._history_window = history_window
        self._settings_dialog_class = settings_dialog_class

        icon = _generate_icon()
        self.setIcon(icon)
        self.setToolTip("剪贴板历史管理器 — Ctrl+Shift+V 打开")

        # 右键菜单
        menu = QMenu()

        open_action = QAction("📋 打开历史面板", menu)
        open_action.triggered.connect(self._show_history)
        menu.addAction(open_action)

        menu.addSeparator()

        settings_action = QAction("⚙ 设置", menu)
        settings_action.triggered.connect(self._open_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(self._quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)

        # 左键双击打开历史
        self.activated.connect(self._on_activated)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_history()

    def _show_history(self):
        self._history_window.show_at_cursor()

    def _open_settings(self):
        dlg = self._settings_dialog_class()
        dlg.exec()

    def _quit(self):
        QApplication.instance().quit()
