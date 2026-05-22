"""剪贴板监听器 — 后台轮询剪贴板，识别文字和图片并存入数据库"""

from io import BytesIO

from PIL import Image
from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QApplication

from app.database import add_item
from app.image_utils import compute_hash, text_hash, save_image


class ClipboardMonitor(QObject):
    """剪贴板监听器，每 500ms 检查一次剪贴板内容变化"""

    new_item_added = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_hash: str | None = None
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._check_clipboard)
        self._ignore_next = False  # 应用内部写入剪贴板时设 True，跳过下一次检测

    def mark_ignore_next(self):
        """标记：下一次剪贴板变化由本应用触发，跳过记录"""
        self._ignore_next = True

    def start(self):
        if self._running():
            return
        self._timer.start(500)

    def stop(self):
        self._timer.stop()

    def _running(self) -> bool:
        return self._timer.isActive()

    def _check_clipboard(self):
        clipboard = QApplication.clipboard()
        if clipboard is None:
            return

        if self._ignore_next:
            self._ignore_next = False
            return

        # 检查图片
        image = clipboard.image()
        if not image.isNull():
            raw = self._image_to_bytes(image)
            if raw:
                h = compute_hash(raw)
                if h != self._last_hash:
                    self._last_hash = h
                    self._handle_image(raw, h)
            return

        # 检查文字
        text = clipboard.text()
        if text and text.strip():
            h = text_hash(text)
            if h != self._last_hash:
                self._last_hash = h
                self._handle_text(text, h)

    def _handle_text(self, text: str, h: str):
        content = text[:5000]
        if add_item("text", content, None, None, h):
            self.new_item_added.emit()

    def _handle_image(self, raw_bytes: bytes, h: str):
        try:
            pil_image = Image.open(BytesIO(raw_bytes))
            image_path, thumb_path = save_image(pil_image)
            if add_item("image", None, image_path, thumb_path, h):
                self.new_item_added.emit()
        except Exception:
            pass

    @staticmethod
    def _image_to_bytes(qimage) -> bytes | None:
        if qimage.isNull():
            return None
        from PySide6.QtCore import QBuffer, QByteArray
        byte_array = QByteArray()
        buffer = QBuffer(byte_array)
        buffer.open(QBuffer.OpenModeFlag.WriteOnly)
        qimage.save(buffer, "PNG")
        return byte_array.data()
