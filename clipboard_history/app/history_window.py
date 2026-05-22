"""历史面板主窗口 — 搜索栏 + 卡片列表 + 底部栏"""

from PySide6.QtCore import Qt, QTimer, QPoint, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, QLabel, QPushButton,
    QApplication, QMessageBox,
)

from app.database import get_items, delete_item
from app.card_widget import CardWidget
from app.search_bar import SearchBar
from app.settings_dialog import SettingsDialog, load_settings
from app.styles import (
    COLOR_BG, COLOR_PRIMARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_EMPTY_TEXT,
    FONT_FAMILY, FONT_SIZE_BODY,
    WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_RADIUS,
    CARD_GAP,
)


class HistoryWindow(QWidget):
    """剪贴板历史面板"""

    closed = Signal()
    copy_triggered = Signal(str)        # 文字复制请求 (content)
    copy_image_triggered = Signal(str)  # 图片复制请求 (image_path)

    def __init__(self, monitor=None, parent=None):
        super().__init__(parent)
        self._monitor = monitor  # ClipboardMonitor 引用，用于 mark_ignore_next
        self._settings = load_settings()
        self._cards: list[CardWidget] = []
        self._setup_ui()
        self._setup_window_flags()

        # 连接 monitor 信号
        if self._monitor:
            self._monitor.new_item_added.connect(self.refresh_list)

    def _setup_window_flags(self):
        self.setWindowTitle("剪贴板历史")
        self.setFixedSize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setStyleSheet(f"""
            HistoryWindow {{
                background: {COLOR_BG};
                border: 1px solid {COLOR_PRIMARY};
                border-radius: {WINDOW_RADIUS}px;
            }}
        """)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(10)

        # 顶部栏：标题 + 关闭按钮
        top_bar = QHBoxLayout()
        title_label = QLabel("📋 剪贴板历史")
        title_label.setStyleSheet(f"""
            font-family: "{FONT_FAMILY}";
            font-size: {FONT_SIZE_BODY}px;
            font-weight: bold;
            color: {COLOR_TEXT_PRIMARY};
            background: transparent;
        """)
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(28, 28)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self._close_panel)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLOR_TEXT_SECONDARY};
                border: none;
                border-radius: 14px;
                font-size: 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: #E8E0EC;
                color: {COLOR_TEXT_PRIMARY};
            }}
        """)
        top_bar.addWidget(title_label)
        top_bar.addStretch()
        top_bar.addWidget(close_btn)
        layout.addLayout(top_bar)

        # 搜索栏
        self._search_bar = SearchBar()
        self._search_bar.search_changed.connect(self.refresh_list)
        layout.addWidget(self._search_bar)

        # 卡片列表滚动区域
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self._card_container = QWidget()
        self._card_container.setStyleSheet("background: transparent;")
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(0, 0, 0, 0)
        self._card_layout.setSpacing(CARD_GAP)
        self._card_layout.addStretch()

        self._scroll_area.setWidget(self._card_container)
        layout.addWidget(self._scroll_area, 1)

        # 空状态提示
        self._empty_label = QLabel("暂无剪贴板记录\n复制文字或图片即可自动保存")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setStyleSheet(f"""
            font-family: "{FONT_FAMILY}";
            font-size: {FONT_SIZE_BODY}px;
            color: {COLOR_EMPTY_TEXT};
        """)
        self._empty_label.hide()
        layout.addWidget(self._empty_label)

        # 底部栏
        bottom_layout = QHBoxLayout()

        self._count_label = QLabel()
        self._count_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY}; font-size: 11px;")

        settings_btn = QPushButton("⚙ 设置")
        settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        settings_btn.clicked.connect(self._open_settings)
        settings_btn.setStyleSheet(self._bottom_btn_style())

        bottom_layout.addWidget(self._count_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(settings_btn)
        layout.addLayout(bottom_layout)

    def show_at_cursor(self):
        """在鼠标所在屏幕中央弹出窗口"""
        pos = QCursor.pos()
        screen = QApplication.screenAt(pos)
        if screen is None:
            screen = QApplication.primaryScreen()
        screen_geom = screen.availableGeometry()
        x = screen_geom.x() + (screen_geom.width() - WINDOW_WIDTH) // 2
        y = screen_geom.y() + (screen_geom.height() - WINDOW_HEIGHT) // 2
        self.move(x, y)
        self.refresh_list()
        self.show()
        self.activateWindow()
        self._search_bar.setFocus()

    def refresh_list(self):
        """刷新卡片列表"""
        # 清除旧卡片
        for card in self._cards:
            card.deleteLater()
        self._cards.clear()

        # 移除 stretch
        while self._card_layout.count():
            item = self._card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        search_text = self._search_bar.text().strip()
        items = get_items(search_text)

        if not items:
            self._empty_label.show()
            self._scroll_area.hide()
            self._count_label.setText("0 条记录")
        else:
            self._empty_label.hide()
            self._scroll_area.show()
            for item in items:
                card = CardWidget(item)
                card.card_clicked.connect(self._on_card_clicked)
                card.delete_clicked.connect(self._on_delete)
                card.pin_toggled.connect(self._on_pin_toggled)
                self._card_layout.addWidget(card)
                self._cards.append(card)
            self._card_layout.addStretch()
            self._count_label.setText(f"{len(items)} 条记录")

    def _on_card_clicked(self, item_id: int):
        """点击卡片 → 复制到剪贴板"""
        items = get_items()
        target = next((i for i in items if i["id"] == item_id), None)
        if target is None:
            return

        clipboard = QApplication.clipboard()
        if self._monitor:
            self._monitor.mark_ignore_next()

        if target["type"] == "text":
            clipboard.setText(target["content"])
            self.copy_triggered.emit(target["content"])
        else:
            from PySide6.QtGui import QPixmap
            pixmap = QPixmap(target["image_path"])
            if not pixmap.isNull():
                clipboard.setPixmap(pixmap)
                self.copy_image_triggered.emit(target["image_path"])

        self._show_toast("✅ 已复制到剪贴板")

    def _on_delete(self, item_id: int):
        """删除确认 → 删除记录"""
        reply = QMessageBox.question(
            self, "确认删除", "确定要删除这条记录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_item(item_id)
            self.refresh_list()

    def _on_pin_toggled(self, item_id: int, new_state: bool):
        """置顶状态改变后刷新列表排序"""
        self.refresh_list()

    def _open_settings(self):
        """打开设置对话框"""
        dlg = SettingsDialog(self)
        if dlg.exec() == SettingsDialog.DialogCode.Accepted:
            self._settings = load_settings()
            # 可以触发清理
            from app.database import clean_expired
            clean_expired(self._settings.get("retention_days", 7))

    def _show_toast(self, message: str):
        """显示短暂提示"""
        toast = QLabel(message, self)
        toast.setAlignment(Qt.AlignmentFlag.AlignCenter)
        toast.setStyleSheet(f"""
            QLabel {{
                background: #333333CC;
                color: white;
                border-radius: 8px;
                padding: 8px 20px;
                font-size: 13px;
            }}
        """)
        toast.adjustSize()
        toast.move(
            (self.width() - toast.width()) // 2,
            self.height() - toast.height() - 30
        )
        toast.show()
        QTimer.singleShot(1500, toast.deleteLater)

    def _close_panel(self):
        """关闭面板"""
        self.hide()
        self.closed.emit()

    def focusOutEvent(self, event):
        """失去焦点时自动隐藏"""
        self._close_panel()
        super().focusOutEvent(event)

    def keyPressEvent(self, event):
        """按 Esc 隐藏窗口"""
        if event.key() == Qt.Key.Key_Escape:
            self._close_panel()
        super().keyPressEvent(event)

    @staticmethod
    def _bottom_btn_style() -> str:
        return f"""
            QPushButton {{
                background: transparent;
                color: {COLOR_TEXT_SECONDARY};
                border: none;
                padding: 4px 8px;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background: {COLOR_PRIMARY}33;
                color: #2D2D2D;
            }}
        """
