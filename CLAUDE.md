# CLAUDE.md — 剪贴板历史管理器 项目指引

## 项目概述

这是一个 Windows 剪贴板历史管理器。后台监听剪贴板，记录文字和图片，
用户可通过 Ctrl+Shift+V 快捷键或系统托盘打开历史面板，浏览、搜索、置顶、删除记录。

## 标准文件路径

| 文件/目录 | 路径 | 用途 |
|-----------|------|------|
| 需求文档 | `docs/requirements.md` | 用户需求与确认记录 |
| 技术规范 | `docs/tech-specs.md` | 技术栈、数据库设计、存储路径 |
| 设计规范 | `docs/design-specs.md` | UI 颜色、字体、尺寸、交互行为 |
| 实施步骤 | `docs/implementation-steps.md` | 分阶段开发清单，勾选进度 |
| 开发日志 | `docs/dev-log.md` | 每日完成与待办记录 |
| 源码目录 | `clipboard_history/app/` | 所有 Python 模块 |
| 资源目录 | `clipboard_history/assets/` | 图标、字体等静态资源 |
| 入口文件 | `clipboard_history/main.py` | 程序启动入口 |

## 工作说明

1. **开发前**：阅读 `docs/requirements.md` 了解用户需求，阅读 `docs/implementation-steps.md` 确认当前进度
2. **开发中**：遵循 `docs/tech-specs.md` 的技术约定和 `docs/design-specs.md` 的 UI 规范
3. **每个阶段完成后**：更新 `docs/implementation-steps.md` 勾选已完成项，同步更新 `docs/dev-log.md`
4. **每完成一个功能模块**：运行测试确认功能正常后再进入下一模块
5. **用户不懂代码**：所有交互使用中文，解释用通俗语言，不做技术假设
6. **变更追踪**：任何需求、设计或技术方案的变更都要同步更新对应文档

## 关键约定

- 用户是小白用户，所有输出用中文，代码注释用中文
- 数据存储在 `%APPDATA%\ClipboardHistory\` 下
- 主色调 `#D6CADD`，窗口 480×600px，圆角无边框
- 保留时长选项：1天 / 3天 / 5天 / 7天 / 永久
- 快捷键：Ctrl+Shift+V 唤起面板
- 一次只推进一个模块，稳扎稳打
