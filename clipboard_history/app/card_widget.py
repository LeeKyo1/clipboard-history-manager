"""卡片组件 — 展示单条剪贴板记录"""

import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QFont
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QSizePolicy,
)

from app.styles import (
    COLOR_CARD_BG, COLOR_CARD_HOVER, COLOR_PINNED_BG,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_DELETE,
    COLOR_PRIMARY, COLOR_DIVIDER,
    FONT_FAMILY, FONT_SIZE_BODY, FONT_SIZE_SMALL,
    CARD_PADDING, CARD_RADIUS, CARD_TEXT_MAX_LINES, CARD_THUMB_HEIGHT,
)


class CardWidget(QFrame):
    """剪贴板记录卡片"""

    pin_toggled = Signal(int, bool)   # item_id, new_pin_state
    delete_clicked = Signal(int)      # item_id
    card_clicked = Signal(int)        # item_id (复制到剪贴板)

    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self._item = item
        self._setup_ui()
        self._apply_style()

    def _setup_ui(self):
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(self._calc_height())

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(CARD_PADDING, CARD_PADDING, CARD_PADDING, CARD_PADDING)
        main_layout.setSpacing(10)

        # 左侧：内容区域
        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)

        if self._item["type"] == "text":
            self._build_text_card(content_layout)
        else:
            self._build_image_card(content_layout)

        main_layout.addLayout(content_layout, 1)

        # 右侧：操作按钮
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(4)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self._pin_btn = QPushButton("📌" if self._item["is_pinned"] else "📍")
        self._pin_btn.setToolTip("置顶" if not self._item["is_pinned"] else "取消置顶")
        self._pin_btn.setFixedSize(28, 28)
        self._pin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pin_btn.clicked.connect(self._on_pin)
        self._pin_btn.setStyleSheet(self._pin_style())

        self._del_btn = QPushButton("🗑")
        self._del_btn.setToolTip("删除")
        self._del_btn.setFixedSize(28, 28)
        self._del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._del_btn.clicked.connect(lambda: self.delete_clicked.emit(self._item["id"]))
        self._del_btn.setStyleSheet(self._del_style())

        btn_layout.addWidget(self._pin_btn)
        btn_layout.addWidget(self._del_btn)
        main_layout.addLayout(btn_layout)

    def _build_text_card(self, layout: QVBoxLayout):
        # 时间戳
        time_label = QLabel(self._format_time())
        time_label.setFont(self._small_font())
        time_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY}; background: transparent;")
        layout.addWidget(time_label)

        # 文字预览
        text = self._item["content"] or ""
        # 单行显示，超长省略
        display_text = text.replace("\n", " ")[:200]
        self._text_label = QLabel(display_text)
        self._text_label.setFont(self._body_font())
        self._text_label.setWordWrap(True)
        self._text_label.setMaximumHeight(self._line_height() * CARD_TEXT_MAX_LINES)
        self._text_label.setStyleSheet(f"color: {COLOR_TEXT_PRIMARY}; background: transparent;")
        layout.addWidget(self._text_label)

    def _build_image_card(self, layout: QVBoxLayout):
        # 时间戳
        time_label = QLabel(self._format_time())
        time_label.setFont(self._small_font())
        time_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY}; background: transparent;")
        layout.addWidget(time_label)

        # 缩略图
        thumb = QLabel()
        thumb.setAlignment(Qt.AlignmentFlag.AlignLeft)
        thumb_path = self._item["thumbnail_path"]
        if thumb_path and os.path.exists(thumb_path):
            pixmap = QPixmap(thumb_path)
            if not pixmap.isNull():
                # 按高度缩放到卡片缩略图高度
                scaled = pixmap.scaledToHeight(
                    CARD_THUMB_HEIGHT, Qt.TransformationMode.SmoothTransformation
                )
                thumb.setPixmap(scaled)
        thumb.setStyleSheet("background: transparent; border-radius: 4px;")
        layout.addWidget(thumb)

        # 图片标签
        img_label = QLabel("🖼 图片")
        img_label.setFont(self._small_font())
        img_label.setStyleSheet(f"color: {COLOR_TEXT_SECONDARY}; background: transparent;")
        layout.addWidget(img_label)

    def _format_time(self) -> str:
        raw = self._item["created_at"]
        # 根据格式尝试美观显示
        try:
            from datetime import datetime
            if "T" in raw:
                dt = datetime.fromisoformat(raw)
            else:
                dt = datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            diff = now - dt
            if diff.days == 0:
                return f"今天 {dt.strftime('%H:%M')}"
            elif diff.days == 1:
                return f"昨天 {dt.strftime('%H:%M')}"
            elif diff.days < 7:
                return f"{diff.days}天前 {dt.strftime('%H:%M')}"
            else:
                return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return raw

    def _calc_height(self) -> int:
        if self._item["type"] == "image":
            return CARD_PADDING * 2 + CARD_THUMB_HEIGHT + 50
        return CARD_PADDING * 2 + 72

    def _line_height(self) -> int:
        return int(FONT_SIZE_BODY * 1.6)

    def _body_font(self) -> QFont:
        font = QFont(FONT_FAMILY, FONT_SIZE_BODY)
        return font

    def _small_font(self) -> QFont:
        font = QFont(FONT_FAMILY, FONT_SIZE_SMALL)
        return font

    def _apply_style(self):
        bg = COLOR_PINNED_BG if self._item["is_pinned"] else COLOR_CARD_BG
        border_color = COLOR_PRIMARY if self._item["is_pinned"] else COLOR_DIVIDER
        self.setStyleSheet(f"""
            CardWidget {{
                background: {bg};
                border: 1px solid {border_color};
                border-radius: {CARD_RADIUS}px;
            }}
            CardWidget:hover {{
                background: {COLOR_CARD_HOVER};
            }}
        """)

    def _pin_style(self) -> str:
        return """
            QPushButton {
                border: none; background: transparent; font-size: 14px;
            }
            QPushButton:hover {
                background: #E8E0EC; border-radius: 4px;
            }
        """

    def _del_style(self) -> str:
        return f"""
            QPushButton {{
                border: none; background: transparent; font-size: 14px;
            }}
            QPushButton:hover {{
                background: {COLOR_DELETE}22; border-radius: 4px;
            }}
        """

    def _on_pin(self):
        from app.database import toggle_pin
        new_state = toggle_pin(self._item["id"])
        self._item["is_pinned"] = new_state
        self._pin_btn.setText("📌" if new_state else "📍")
        self._pin_btn.setToolTip("取消置顶" if new_state else "置顶")
        self._apply_style()
        self.pin_toggled.emit(self._item["id"], new_state)

    def mousePressEvent(self, event):
        # 点击卡片主体 = 复制到剪贴板
        if event.button() == Qt.MouseButton.LeftButton:
            self.card_clicked.emit(self._item["id"])
        super().mousePressEvent(event)

    @property
    def item_id(self) -> int:
        return self._item["id"]
