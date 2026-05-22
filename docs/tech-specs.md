# 技术规范

## 技术栈

| 层面 | 选择 | 版本要求 |
|------|------|----------|
| 语言 | Python 3 | >= 3.10 |
| UI 框架 | PySide6 | >= 6.5 |
| 数据库 | SQLite | 内置 |
| 图片处理 | Pillow | >= 10.0 |
| 全局热键 | keyboard | >= 0.13 |
| 打包 | PyInstaller | >= 6.0 |

## 项目结构

```
clipboard_history/
├── main.py                    # 程序入口
├── app/
│   ├── __init__.py
│   ├── clipboard_monitor.py   # 剪贴板后台监听
│   ├── tray_icon.py           # 系统托盘图标与菜单
│   ├── history_window.py      # 历史记录主面板 UI
│   ├── card_widget.py         # 单条记录的卡片组件
│   ├── search_bar.py          # 搜索栏组件
│   ├── settings_dialog.py     # 设置对话框
│   ├── styles.py              # UI 样式定义
│   ├── database.py            # SQLite 数据库操作
│   ├── image_utils.py         # 图片压缩/缩略图
│   └── hotkey.py              # 全局快捷键管理
├── assets/
│   └── icon.png               # 应用图标
└── requirements.txt
```

## 数据库设计

### 表: clipboard_history

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK AUTOINCREMENT | 主键 |
| type | TEXT NOT NULL | 'text' 或 'image' |
| content | TEXT | 文字内容 (type=text) |
| image_path | TEXT | 原图路径 (type=image) |
| thumbnail_path | TEXT | 缩略图路径 (type=image) |
| is_pinned | INTEGER DEFAULT 0 | 1=置顶 |
| created_at | TIMESTAMP DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| hash | TEXT UNIQUE | 内容hash值用于去重 |

### 数据存储路径

- 数据库文件：`%APPDATA%\ClipboardHistory\data.db`
- 图片存储目录：`%APPDATA%\ClipboardHistory\images\`
- 缩略图目录：`%APPDATA%\ClipboardHistory\thumbnails\`
- 设置文件：`%APPDATA%\ClipboardHistory\settings.json`

## 核心机制

### 剪贴板监听
- 轮询间隔：500ms
- 使用 PySide6 QClipboard 或 win32clipboard
- 去重方式：MD5 hash（文字） / 图片数据 hash

### 图片压缩
- 原图：保持 PNG 格式，质量 85%
- 缩略图：宽度固定 200px，等比缩放
- 最大原图尺寸限制：1920×1920（超限等比缩放）

### 快捷键
- 使用 keyboard 库注册全局热键
- Ctrl+Shift+V：切换历史面板显示/隐藏

### 开机自启
- 写入注册表：`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
- 键名：`ClipboardHistory`
- 键值：指向打包后的 exe 路径
