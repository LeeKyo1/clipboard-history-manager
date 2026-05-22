"""搜索栏组件"""

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLineEdit

from app.styles import (
    COLOR_PRIMARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    FONT_FAMILY, FONT_SIZE_SEARCH,
    SEARCH_HEIGHT, SEARCH_RADIUS, SEARCH_PADDING_H,
)


class SearchBar(QLineEdit):
    """搜索输入框，带 200ms 防抖"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("🔍  搜索历史记录...")
        self.setFixedHeight(SEARCH_HEIGHT)
        self.setClearButtonEnabled(True)
        self.setCursor(Qt.CursorShape.IBeamCursor)

        # 200ms 防抖定时器
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.timeout.connect(self._on_debounce)
        self.textChanged.connect(self._on_text_changed)

        self.search_changed = self._debounce.timeout  # 对外暴露为同一信号

        self.setStyleSheet(f"""
            QLineEdit {{
                font-family: "{FONT_FAMILY}";
                font-size: {FONT_SIZE_SEARCH}px;
                color: {COLOR_TEXT_PRIMARY};
                background: #F5F0F7;
                border: 1.5px solid {COLOR_PRIMARY};
                border-radius: {SEARCH_RADIUS}px;
                padding: 0 {SEARCH_PADDING_H}px;
            }}
            QLineEdit:focus {{
                border-color: #B8A0C8;
                background: #FBF8FC;
            }}
        """)

    def _on_text_changed(self):
        self._debounce.start(200)

    def _on_debounce(self):
        pass  # 信号通过 search_changed 传递，由外部连接
