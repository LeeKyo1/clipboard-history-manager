"""全局热键管理 — 使用 keyboard 库注册 Ctrl+Shift+V"""

import threading

from PySide6.QtCore import QObject, Signal
import keyboard


class HotkeyManager(QObject):
    """全局热键管理器，在后台线程中监听键盘事件"""

    triggered = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._registered = False

    def register(self):
        """注册 Ctrl+Shift+V 全局热键"""
        if self._registered:
            return
        try:
            keyboard.add_hotkey("ctrl+shift+v", self._on_hotkey)
            self._registered = True
        except Exception:
            pass

    def unregister(self):
        """注销所有热键"""
        if not self._registered:
            return
        try:
            keyboard.unhook_all()
        except Exception:
            pass
        self._registered = False

    def _on_hotkey(self):
        """热键触发回调（在 keyboard 的线程中执行，需要用信号传递到主线程）"""
        self.triggered.emit()
