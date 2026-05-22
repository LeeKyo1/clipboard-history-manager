# 实施步骤

## 阶段 1：环境搭建

- [x] 1.1 创建项目目录结构
- [x] 1.2 编写 requirements.txt
- [x] 1.3 安装 Python 依赖
- [x] 1.4 创建 app/__init__.py

## 阶段 2：数据层

- [x] 2.1 实现 database.py — 数据库初始化、CRUD、过期清理
- [x] 2.2 实现 image_utils.py — 图片压缩、缩略图生成、hash 计算

## 阶段 3：样式与基础设施

- [x] 3.1 实现 styles.py — 统一颜色、字体、尺寸常量

## 阶段 4：剪贴板监听

- [x] 4.1 实现 clipboard_monitor.py — 轮询、类型识别、去重、入库

## 阶段 5：UI 组件

- [x] 5.1 实现 card_widget.py — 文字卡片和图片卡片
- [x] 5.2 实现 search_bar.py — 搜索输入框
- [x] 5.3 实现 history_window.py — 历史面板主窗口
- [x] 5.4 实现 settings_dialog.py — 设置对话框

## 阶段 6：系统集成

- [x] 6.1 实现 hotkey.py — 全局热键注册
- [x] 6.2 实现 tray_icon.py — 系统托盘图标和菜单

## 阶段 7：入口与整合

- [x] 7.1 实现 main.py — 应用启动入口，串联所有模块
- [x] 7.2 整合测试 — 数据库测试通过，启动验证通过

## 阶段 8：打包交付

- [ ] 8.1 生成应用图标
- [ ] 8.2 PyInstaller 打包配置与打包
- [ ] 8.3 编写用户使用说明
