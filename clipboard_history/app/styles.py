"""UI 样式定义 — 颜色、字体、尺寸常量"""

# ===== 颜色 =====
COLOR_PRIMARY = "#D6CADD"          # 主色调（淡紫）
COLOR_PRIMARY_DARK = "#C0B0CC"     # 主色加深（悬停/选中）
COLOR_PINNED_BG = "#F3EDF5"        # 置顶卡片背景
COLOR_BG = "#FFFFFF"               # 窗口背景
COLOR_CARD_BG = "#FBFBFB"          # 卡片默认背景
COLOR_CARD_HOVER = "#F5F5F5"       # 卡片悬停背景
COLOR_TEXT_PRIMARY = "#2D2D2D"     # 主文字
COLOR_TEXT_SECONDARY = "#888888"   # 次要文字（时间戳等）
COLOR_DIVIDER = "#E8E8E8"          # 分割线
COLOR_DELETE = "#E05555"           # 删除按钮
COLOR_SUCCESS = "#4CAF50"          # 复制成功提示
COLOR_EMPTY_TEXT = "#AAAAAA"       # 空状态文字

# ===== 字体 =====
FONT_FAMILY = "Microsoft YaHei"
FONT_SIZE_TITLE = 14
FONT_SIZE_BODY = 13
FONT_SIZE_SMALL = 11
FONT_SIZE_SEARCH = 13

# ===== 窗口 =====
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 600
WINDOW_RADIUS = 12

# ===== 卡片 =====
CARD_PADDING = 12
CARD_GAP = 8
CARD_RADIUS = 8
CARD_TEXT_MAX_LINES = 3
CARD_THUMB_HEIGHT = 120

# ===== 搜索栏 =====
SEARCH_HEIGHT = 40
SEARCH_RADIUS = 20
SEARCH_PADDING_H = 12
SEARCH_PADDING_V = 8

# ===== 设置窗口 =====
SETTINGS_WIDTH = 380
SETTINGS_RADIUS = 10


def get_stylesheet() -> str:
    """生成全局 QSS 样式表"""
    return f"""
        QWidget {{
            font-family: "{FONT_FAMILY}";
            font-size: {FONT_SIZE_BODY}px;
            color: {COLOR_TEXT_PRIMARY};
        }}

        QScrollBar:vertical {{
            background: transparent;
            width: 6px;
            margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background: #D0D0D0;
            border-radius: 3px;
            min-height: 30px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: #B0B0B0;
        }}
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {{
            background: transparent;
        }}
    """
