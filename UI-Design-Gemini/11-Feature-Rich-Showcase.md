# 11 · Feature-Rich Showcase（功能矩阵大赏与全能极客工作台风格）

> **设计风格定义**：专为追求极限效率的硬核高级开发者（Power User）与系统架构师打造的全能型展示风格（Feature-Rich Showcase）。借鉴现代专业 IDE（JetBrains Fleet / VS Code Pro）的紧凑架构，通过**多维快充功能带（Capability Ribbons）**、**可折叠微型工具栏（Micro-Toolbars）**、**全景生态市场（MCP Ecosystem Marketplace）** 与 **全量上下文检视器**，将 Agent 的每一个齿轮与参数毫无保留地呈现在指尖。

---

## 一、视觉哲学与排版规则（严格对齐 15.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 15 页（`15.png`）所示规范：
  - **核心动作（Primary Move）**：`feature-rich`（多维特性大赏）
  - **表面行为（Surface Behavior）**：`scannable depth`（可扫视深度）
  - **视觉特征（Visual Signature）**：`modular density`（模块化密度）
  - **AI 关键词（AI Keywords）**：`feature-packed, scannable layout, value-forward, structured density`
- **[FACT]** 通过结构化的卡片与模块同时呈现多个功能特性。布局极易扫视、价值感直观突出，为那些希望在深度投入前看到完整能力的开发者提供了极强确定性。
- **[FACT]** 界面采用纯净明快的浅色基底（`#FAF8F5`），搭配结构化多网格卡片（`#FFFFFF`，边框 `1.5px solid rgba(0,0,0,0.07)`），通过蓝紫色系点缀（`#2563EB`、`#7C3AED`），形成层次分明、整齐划一的功能矩阵。
- **[INFERENCE]** 在 PiPocket 中，Feature-Rich Showcase 将引擎规格、MCP 协议扩展、终端直通、Git 操作、模型热切换等能力以结构化矩阵呈现在首屏，直观彰显专业工程深度。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Structured Scannable Palette from 15.png）
- **Canvas 背景**：`#FAF8F5`（温润浅米白工作台基底）
- **Card 面板背景**：`#FFFFFF`（纯白模块卡片）
- **Card 次级背景**：`#F8FAFC`（浅冷灰对比舱）
- **边框规范**：`1.5px solid rgba(0, 0, 0, 0.07)`（细致结构分割线）
- **Primary Feature Blue**：`#2563EB`（专业深海蓝）
- **Secondary Feature Purple**：`#7C3AED`（智慧电光紫）
- **Feature Green（在线指示）**：`#10B981`（成功翠绿）
- **Feature Gold（高阶能力）**：`#F59E0B`（活力琥珀金）
- **主文字颜色**：`#1F2937`（深炭黑，高辨识度）与 `#6B7280`（模块次级描述灰）
- **卡片阴影**：`0 4px 14px rgba(0, 0, 0, 0.04)`（轻量悬浮质感）
- **文字主色**：`#F3F4F6`，次级文本 `#9CA3AF`，三级微标 `#6B7280`

### 2. 字体与排版
- **界面字体**：Inter / SF Pro Display / Noto Sans SC，字重严格使用 `w500` 与 `w600`
- **等宽数据字体**：JetBrains Mono，`11.5pt`，字符间距 `0.2px`，紧凑型行距 `1.45`
- **微型标签（Micro-Badges）**：字号 `9pt`，全大写，内边距 `2px 6px`，带彩色实心圆点

### 3. 按钮特效与微交互（Split Action & Micro-Toggle Snap）
- **默认态**：紧凑型微倒角矩形（Radius 6px），带有暗调拉丝金属质感边框与彩色小图标。
- **悬停态（Hover）**：浮现局部高光，上方弹出快捷键与参数说明 Tooltip。
- **按压态（Pressed）**：触发 **微幅下压反馈（Micro-Press Depth）** `transform: scale(0.97)`，边框点亮为功能专属亮色，伴随轻快清脆的机械回弹。
- **交互动作特效**：
  - 分体按钮（Split Buttons）：左侧主动作区与右侧下拉箭头区分点击热区，支持长按拖出二级参数菜单。
  - 多标签页切换（Tabs）：活动标签底部滑过一条平滑的金色光柱指示轨。

---

## 三、各界面排版与要素规格

### 1. 引擎与中枢界面（Power Control Center）
- **顶部功能快充带（Capability Horizontal Ribbon）**：
  - 横向滚动的微型功能胶囊序列：`[Home]`、`[Git]`、`[Testing]`、`[Terminal]`、`[MCP]`、`[Marketplace]`、`[History]`。
- **AI Reasoning 模块卡**：
  - 顶部显示琥珀金 `Active` 徽章，展开折叠思维链摘要，右侧带快捷操作按键。
- **Git 状态卡片（Git Status Pod）**：
  - 实时显示当前分支 `pocket_app`、改动文件数（`93 changes`），并附带三个横排快捷芯片：`[Branches]`、`[Remotes]`、`[Changes v]`。
- **快捷动作工具栏（Quick Action Toolbar）**：
  - 底部三联分立按钮：`[ Commit ]`（带分支图标）、`[ Debug ]`（带齿轮图标）、`[ Pull ]`（带拉取箭头）。

### 2. 会话与历史时间线（Session Interactive Timeline）
- **会话时间轴谱系（Session History Timeline）**：
  - 屏幕下方配备多色分段进度条，分别标注推理（Thought）、提交（Commit）、测试（Test）与报错（Error）事件节点，点击节点可跨时空穿越回滚。

### 3. 聊天与执行界面（Pro Code Workspace）
- **平板四栏全能视窗（Wide Layout）**：
  - **列 1（Live Inspector）**：项目文件目录树（`src/`、`package.json`），带折叠展开小箭头与新建文件 `+` 按钮。
  - **列 2（Code Editor）**：全功能多标签代码编辑器，高亮展示 `ProductCard.jsx`，底部紧贴悬浮终端控制台。
  - **列 3（MCP Ecosystem Marketplace）**：展示可扩展的连接器市场。
  - **列 4（History & Timeline）**：全量交互事件日志。

### 4. ★ MCP UI 体系（MCP Ecosystem Marketplace）
- **MCP 生态市场与管理器（MCP Marketplace & Hub）**：
  - 搜索栏：快速检索官方与社区 MCP 连接器。
  - 推荐连接器九宫格大赏：GitHub、Jira、AWS、Slack 等知名生态一键展示，带有官方彩色徽标与 `[ Install ]` 琥珀色按钮。
  - 已安装服务器活跃矩阵：显示运行中的所有服务器列表、延迟毫秒数与连接健康度（绿点/黄点）。
- **stdio / HTTP 配置向导**：
  - 类似专业开发工具的属性检视器（Property Inspector），分为 General、Environment Variables、Tool Permissions 三个 Tab 切换。
- **OAuth 设备认证流**：
  - 弹出集成式授权控制台，带有一键打开浏览器、查看原始 OAuth Token 文本与刷新密钥的功能矩阵。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 带有完整的入参展开表格与原始 JSON 视图切换按钮，右上角带 `[ Re-run ]`、`[ Copy Curl ]` 与参数重放快捷键。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Feature-Rich Showcase（全能大赏与专业开发者控制台）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Feature-Rich Showcase 概念视觉全景](renders/feature_showcase_ui_1791341593494.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Pro IDE Four-Panes Central）
高密度信息展示、多功能切换 Tab、全量工具链四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Feature-Rich Showcase 平板横屏四栏全景](renders/feature_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Developer Ecosystem Hub）
高分辨率平板竖屏下的全量 MCP 生态卡片与多维参数检视器：
![Feature-Rich Showcase 平板竖屏工作台](renders/feature_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Pro Console Horizon）
移动端横屏适配的专业控制台问答与代码参数重放流：
![Feature-Rich Showcase 手机横屏执行流](renders/feature_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/feature_phone_portrait_chat.png) | 完整入参表格、JSON 原始视图切换、重放快捷键与高亮状态 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/feature_phone_portrait_mcp_hub.png) | 官方商城卡片、社区推荐生态、连接延迟毫秒数与健康度指示 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/feature_phone_portrait_mcp_drawer.png) | 属性检视器式多 Tab 表单、环境变量与权限细粒度配置 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/feature_phone_portrait_mcp_oauth.png) | 集成式授权控制台、代码一键复制、Token 刷新与日志回溯 |


