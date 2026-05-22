# Clipboard History Manager

Windows 剪贴板历史管理器 — 自动记录复制过的文字和图片，随时查找和再次粘贴。

## 功能

- **自动记录** — 后台监听剪贴板，复制文字或图片自动保存
- **历史浏览** — 卡片形式展示，按时间倒序排列
- **搜索查找** — 输入关键词快速定位历史记录
- **置顶 & 删除** — 重要内容置顶，无用内容一键删除
- **保留期限** — 可设置 1天/3天/5天/7天/永久 自动清理
- **系统托盘** — 最小化到任务栏，不占桌面空间
- **全局热键** — `Ctrl+Shift+V` 一键弹出历史面板

## 系统要求

- Windows 10 / Windows 11
- Python 3.10 或更高版本

## 运行方式

### 方式一：直接下载 exe

在 [Releases](https://github.com/LeeKyo1/clipboard-history-manager/releases) 页面下载最新的 `ClipboardHistory.exe`，双击即可运行。

### 方式二：从源码运行

```bash
# 1. 克隆仓库
git clone https://github.com/LeeKyo1/clipboard-history-manager.git

# 2. 进入目录
cd clipboard-history-manager/clipboard_history

# 3. 安装依赖
pip install -r requirements.txt

# 4. 运行
python main.py
```

## 使用说明

| 操作 | 方式 |
|------|------|
| 打开历史面板 | 双击托盘图标 / 按 `Ctrl+Shift+V` |
| 关闭面板 | 点右上角 ✕ / 按 `Esc` / 点面板外部 |
| 复制内容 | 点击任意卡片即可复制到剪贴板 |
| 置顶/取消置顶 | 点击卡片右侧 📌 按钮 |
| 删除记录 | 点击卡片右侧 🗑 按钮 |
| 搜索 | 在搜索框输入关键词 |
| 修改设置 | 在托盘右键菜单 / 面板底部点"设置" |

## 数据存储

所有数据存储在 `%APPDATA%\ClipboardHistory\`：
- `data.db` — 剪贴板记录
- `images\` — 原始图片
- `thumbnails\` — 缩略图
- `settings.json` — 用户设置

## 技术栈

Python 3 + PySide6 + SQLite + Pillow + keyboard

## 许可证

MIT License
