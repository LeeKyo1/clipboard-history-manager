"""数据库模块 — SQLite 数据存储与操作"""

import os
import sqlite3
import datetime

# 数据存储根目录: %APPDATA%\ClipboardHistory
DATA_DIR = os.path.join(os.environ["APPDATA"], "ClipboardHistory")
DB_PATH = os.path.join(DATA_DIR, "data.db")
IMAGES_DIR = os.path.join(DATA_DIR, "images")
THUMBNAILS_DIR = os.path.join(DATA_DIR, "thumbnails")


def _ensure_dirs():
    """确保数据目录存在"""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(IMAGES_DIR, exist_ok=True)
    os.makedirs(THUMBNAILS_DIR, exist_ok=True)


def get_connection():
    """获取数据库连接"""
    _ensure_dirs()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """初始化数据库，创建表结构"""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS clipboard_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            content TEXT,
            image_path TEXT,
            thumbnail_path TEXT,
            is_pinned INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            hash TEXT UNIQUE
        )
    """)
    conn.commit()
    conn.close()


def add_item(item_type: str, content: str | None, image_path: str | None,
             thumbnail_path: str | None, item_hash: str) -> int | None:
    """
    添加一条剪贴板记录。
    如果 hash 已存在，更新其时间戳并返回已有 id。
    返回记录的 id，失败返回 None。
    """
    conn = get_connection()
    try:
        existing = conn.execute(
            "SELECT id FROM clipboard_history WHERE hash = ?", (item_hash,)
        ).fetchone()
        if existing:
            # 相同内容再次复制，更新时间戳
            conn.execute(
                "UPDATE clipboard_history SET created_at = ? WHERE id = ?",
                (datetime.datetime.now().isoformat(), existing[0])
            )
            conn.commit()
            return existing[0]

        cursor = conn.execute(
            """INSERT INTO clipboard_history (type, content, image_path, thumbnail_path, hash)
               VALUES (?, ?, ?, ?, ?)""",
            (item_type, content, image_path, thumbnail_path, item_hash)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_items(search_text: str = "", limit: int = 200) -> list[dict]:
    """
    获取剪贴板记录列表。
    置顶的排在前面，同组内按时间降序。
    支持搜索文字内容。
    """
    conn = get_connection()
    if search_text:
        rows = conn.execute(
            """SELECT id, type, content, image_path, thumbnail_path, is_pinned, created_at
               FROM clipboard_history
               WHERE type = 'text' AND content LIKE ?
               ORDER BY is_pinned DESC, created_at DESC
               LIMIT ?""",
            (f"%{search_text}%", limit)
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT id, type, content, image_path, thumbnail_path, is_pinned, created_at
               FROM clipboard_history
               ORDER BY is_pinned DESC, created_at DESC
               LIMIT ?""",
            (limit,)
        ).fetchall()
    conn.close()

    return [
        {
            "id": r[0], "type": r[1], "content": r[2],
            "image_path": r[3], "thumbnail_path": r[4],
            "is_pinned": bool(r[5]), "created_at": r[6]
        }
        for r in rows
    ]


def toggle_pin(item_id: int) -> bool:
    """切换置顶状态，返回新状态"""
    conn = get_connection()
    current = conn.execute(
        "SELECT is_pinned FROM clipboard_history WHERE id = ?", (item_id,)
    ).fetchone()
    if current is None:
        conn.close()
        return False
    new_state = 0 if current[0] else 1
    conn.execute(
        "UPDATE clipboard_history SET is_pinned = ? WHERE id = ?",
        (new_state, item_id)
    )
    conn.commit()
    conn.close()
    return bool(new_state)


def delete_item(item_id: int):
    """删除记录，同时删除关联的图片文件"""
    conn = get_connection()
    row = conn.execute(
        "SELECT image_path, thumbnail_path FROM clipboard_history WHERE id = ?",
        (item_id,)
    ).fetchone()
    if row:
        for path in (row[0], row[1]):
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
    conn.execute("DELETE FROM clipboard_history WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


def clean_expired(days: int):
    """清理超过指定天数的非置顶记录"""
    if days <= 0:
        return  # 永久保留

    conn = get_connection()
    cutoff = (datetime.datetime.now() - datetime.timedelta(days=days)).isoformat()
    rows = conn.execute(
        "SELECT image_path, thumbnail_path FROM clipboard_history "
        "WHERE is_pinned = 0 AND created_at < ?",
        (cutoff,)
    ).fetchall()
    for row in rows:
        for path in (row[0], row[1]):
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
    conn.execute(
        "DELETE FROM clipboard_history WHERE is_pinned = 0 AND created_at < ?",
        (cutoff,)
    )
    conn.commit()
    conn.close()


def get_stats() -> dict:
    """获取统计信息：记录总数、占用空间(MB)"""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM clipboard_history").fetchone()[0]
    conn.close()

    total_size = 0
    for directory in (IMAGES_DIR, THUMBNAILS_DIR):
        if os.path.exists(directory):
            for f in os.listdir(directory):
                fp = os.path.join(directory, f)
                if os.path.isfile(fp):
                    total_size += os.path.getsize(fp)

    return {
        "count": count,
        "size_mb": round(total_size / (1024 * 1024), 2)
    }
