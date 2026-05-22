"""图片工具 — 压缩、缩略图、hash 计算"""

import hashlib
import os
import uuid
from io import BytesIO
from PIL import Image

IMAGE_MAX_SIZE = 1920  # 原图最大边长
THUMBNAIL_WIDTH = 200  # 缩略图宽度

# 导入 database 模块中的路径常量
from app.database import IMAGES_DIR, THUMBNAILS_DIR


def compute_hash(data: bytes) -> str:
    """计算数据的 MD5 hash"""
    return hashlib.md5(data).hexdigest()


def text_hash(text: str) -> str:
    """计算文字内容的 hash（用于去重）"""
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def image_hash(image: Image.Image) -> str:
    """计算图片内容的 hash（基于像素数据）"""
    raw = image.tobytes()
    return hashlib.md5(raw).hexdigest()


def save_image(image: Image.Image) -> tuple[str, str]:
    """
    保存原图和缩略图。
    返回 (原图路径, 缩略图路径)。
    """
    os.makedirs(IMAGES_DIR, exist_ok=True)
    os.makedirs(THUMBNAILS_DIR, exist_ok=True)

    filename = f"{uuid.uuid4().hex}.png"
    image_path = os.path.join(IMAGES_DIR, filename)
    thumb_path = os.path.join(THUMBNAILS_DIR, filename)

    # 原图：限制最大尺寸 + PNG 压缩
    img = image.copy()
    _resize_if_needed(img, IMAGE_MAX_SIZE)
    img.save(image_path, "PNG", optimize=True)

    # 缩略图：固定宽度 200px
    thumb = image.copy()
    _resize_if_needed(thumb, IMAGE_MAX_SIZE)  # 先缩到合理范围
    w, h = thumb.size
    if w > THUMBNAIL_WIDTH:
        ratio = THUMBNAIL_WIDTH / w
        new_h = int(h * ratio)
        thumb = thumb.resize((THUMBNAIL_WIDTH, new_h), Image.LANCZOS)
    thumb.save(thumb_path, "PNG", optimize=True)

    return image_path, thumb_path


def _resize_if_needed(img: Image.Image, max_size: int):
    """如果图片边长超过 max_size，等比缩放"""
    w, h = img.size
    if w <= max_size and h <= max_size:
        return
    ratio = max_size / max(w, h)
    new_size = (int(w * ratio), int(h * ratio))
    img.thumbnail(new_size, Image.LANCZOS)
