# 01 · Bento Box Grid（便当盒网格设计风格）

> **设计风格定义**：源自日本便当盒（Bento Box）的几何分割美学，通过不同长宽比（1×1、2×1、2×2、1×2）的高辨识度圆角容器卡片，将 Agent 复杂的执行流、指标、终端与 MCP 工具解构为高度条理化的视觉模块。

---

## 一、视觉哲学与排版规则（严格对齐 1.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 01 页（`1.png`）所示规范：
  - **核心动作（Primary Move）**：`modular balance`（模块化平衡）
  - **表面行为（Surface Behavior）**：`varied scale`（多尺度变化）
  - **视觉特征（Visual Signature）**：`clear hierarchy`（清晰层级）
  - **AI 关键词（AI Keywords）**：`modular cards, asymmetric grid, varied sizes, clear hierarchy`
  - **用户改进特化**：**用更多高饱和对比配色加强层级感（Multi-Color Hierarchical Accents）**，彻底打破单一双色局限，以钴蓝、珊瑚橙、薄荷绿与明黄色块形成鲜明功能分区。
- **[FACT]** 便当盒网格风格核心特征在于：**不对称但平衡的模块化分割（Asymmetric Balanced Compartments）**。页面不再使用传统单列信息流从上至下平铺，而是以多列弹性网格为基底，不同重要级别的信息占据不同跨度的 Bento Card。
- **[FACT]** 空间栅格采用 12 栏（Tablet）或 2 栏（Phone）响应式系统，固定内间距 `12dp`，外边距 `16dp`，卡片圆角固定为 `20dp`（高圆角率）。
- **[INFERENCE]** 在 PiPocket 中，Bento Box 特别适合将「LLM 思考链路」、「MCP 服务器连接状态」、「代码终端 Diff」、「上下文消耗」同时呈现，使移动端用户一目了然获取全局运行感知。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Multi-Color Hierarchical Bento Palette）
- **Canvas 背景**：`#FAF8F5`（温润米白底）
- **Card 默认背景**：`#FFFFFF`（纯白主卡）
- **Card 核心统领块（Node 26 Engine Core）**：`#1E56D0`（高饱和钴蓝，文字纯白）
- **Card 强调背景 1（MCP Active Nodes）**：`#FF7A59`（活力珊瑚橙，文字纯白）
- **Card 强调背景 2（Context Safety / Tokens）**：`#2EC4B6`（晶莹薄荷青绿，文字纯白）
- **Card 强调背景 3（Hierarchy Accent Banner）**：`#FFD166`（明快阳光黄，文字深黑）
- **Card 强调背景 4（Code & Terminal）**：`#1E2220`（深炭黑绿，语法高亮）
- **Card 柔和背景（Context Stats）**：`#FDF2DC`（沙色浅底）
- **Border 边框**：`1.5px solid rgba(0, 0, 0, 0.06)`
- **Shadow 投影**：`0 8px 24px -4px rgba(60, 50, 30, 0.06), 0 2px 6px -1px rgba(60, 50, 30, 0.04)`

### 2. 字体与排版
- **标题字体**：Plus Jakarta Sans / Noto Sans SC，`FontWeight.w700`，行高 `1.2`
- **正文字体**：Inter / Noto Sans SC，`FontWeight.w400`，字号 `13.5pt`，行高 `1.5`
- **代码字体**：JetBrains Mono，`FontWeight.w500`，字号 `11.5pt`
- **小标与徽章**：`FontWeight.w600`，`10.5pt`，全大写或点缀小圆点

### 3. 按钮特效与微交互（Tactile Clay Press & Border Beam）
- **默认态**：卡片式触感微凸起，内嵌 `1px` 顶部白色高光线条（Bevel Highlight），模拟精致实物便当盒分隔件。
- **悬停/聚焦（Hover）**：`scale(1.015)`，四周浮现 `rgba(95, 130, 109, 0.25)` 柔和晕光。
- **按压态（Pressed）**：`scale(0.97)`，内阴影 `inset 0 3px 6px rgba(0,0,0,0.12)`，带弹簧回弹阻尼（Spring Curve `Curves.easeOutBack`，220ms）。
- **交互动作特效**：
  - 发送与启停按钮：点击触发 **Border-Beam 光流描边**（沿便当盒圆角边缘旋转流动的光束环绕一周）。
  - MCP 连接状态指示：内嵌呼吸式双色微光圆环（Pulse Beacon）。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Bento Dashboard）
- **顶部 Header Bento（跨 2 列）**：PiPocket Logo、运行时架构标识（B1 Local Node 26.4.0）、引擎心跳指示灯。
- **Hero 控制 Bento（2×2 方块，深抹茶绿）**：中央巨型状态指示环、启停大按钮、运行计时器（01:42:15）、一键重启磁贴。
- **MCP 服务摘要 Bento（2×1，陶土红）**：列出当前活跃的 2 个 MCP Server（Local stdio / Remote http），带绿色活跃 Badge。
- **资源与指标 Bento（1×1）**：上下文占比（85% 环形仪表盘）、会话数徽章。
- **终端与日志 Bento（2×2，深炭灰）**：可滚动直接查看最近 10 行日志，右上角带「脱敏导出」图标。

### 2. 会话管理界面（Sessions Bento Board）
- **顶部检索 Bento**：集成 250ms 防抖搜索框与工作区快速选择 Chip。
- **会话磁贴流（2×1 矩形块）**：每个会话为一个独立的 Bento 小盒，左侧显示首句摘要与最后交互时间，右侧以微型饼图显示 Token 占比。
- **新建会话 Floating Box**：右下角悬浮圆角正方形，触按产生挤压形变（Squish Effect）。

### 3. 聊天与执行界面（Chat & Agent Bento）
- **顶部标头栏**：左侧展示当前会话标题与工作区路径，下嵌模型芯片（`● deepseek-v4-pro`）与思考控制胶囊；右端**严格右对齐方式放置复制图标（📋）与三点设置图标（⋮）**。
- **对话与执行流**：去除中间遮挡，对话流直接置顶展开。
- **思考链路 Bento（墨黑/深色卡片）**：顶部带闪烁光芒图标（✦），卡内实时展开思维链阶段。
- **执行终端 Bento（深黑卡片）**：内嵌语法高亮与终端执行行，直接显示 `bash $ git diff`。
- **底部 Composer Bento**：悬浮在视口底部的椭圆/圆角药丸盒，左侧为附件托盘，中间为输入框，右侧为圆形发送光束键，底部保留 `Enter 发送 · Shift+Enter 换行 · 「/」本地命令零费用，永不发送给模型` 提示行。
- **右侧引擎栏专属 Bento 展板**：将非对称多色 Bento 组合模块（Node 26 Engine Core、MCP Active、Context 64% Safe 等）优雅置于右侧引擎栏工作区卡片与底部操作按钮之间的空白处，完美消除界面留白。

### 4. ★ MCP UI 体系（MCP Bento Control Center）
- **MCP 服务器卡片（2×2 模块）**：
  - 左上：服务器名称与协议药丸标签（`stdio` 琥珀色 / `http` 天蓝色）。
  - 右上：启用开关（高对比度切换滑块）。
  - 中部：连接地址或执行命令（如 `node mcp-server.js` 或 `https://api.pipocket.io`）。
  - 底部状态栏：连接时长、已暴露工具计数（如 `4 tools exposed (direct)`）。
- **stdio / HTTP 配置抽屉（Bento Modal Sheet）**：
  - 表单划分为 4 个嵌套子盒：Command 参数盒、环境变量 Key-Value 盒、工作目录盒、暴露权限单选盒。
- **OAuth 认证卡片（Device Code Bento）**：
  - 巨型高亮卡片居中呈现设备码（如 `WDJB-72KP`），右侧为两颗平级按钮「复制授权码」与「打开系统浏览器」。
- **聊天中 MCP 工具调用卡（`mcp__<server>__<tool>`）**：
  - 顶部显式标注 `[MCP : Filesystem]` 独立命名空间药丸；
  - 破坏性操作卡片整体带有橙红色安全警示条带，参数以扁平键值对整齐嵌于盒内。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Bento Box Grid 风格在全设备规格（手机横竖屏、平板横竖屏）以及各级核心页面与 MCP 菜单的完整像素级实景渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Bento Box Grid 概念视觉全景](renders/bento_grid_ui_1791340807115.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Four-Panes Enterprise Central）
涵盖侧轨 PiRail (76dp) + 会话列表 SessionsPane (280dp) + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane (320dp)：
![Bento Box Grid 平板横屏四栏全景](renders/bento_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - MCP Hub & System Status）
高分辨率平板竖屏下的 MCP 服务器状态与生态拓扑：
![Bento Box Grid 平板竖屏工作台](renders/bento_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Wide Chat & Tool Invocations）
针对移动端横屏适配的对话与工具执行全景：
![Bento Box Grid 手机横屏执行流](renders/bento_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/bento_phone_portrait_chat.png) | 深度思考折叠卡、`mcp__filesystem` 工具调用高亮卡、入参及返回响应 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/bento_phone_portrait_mcp_hub.png) | stdio/http 节点卡片、直通策略指示、实时延迟与状态 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/bento_phone_portrait_mcp_drawer.png) | 命令行参数、工作目录、暴露等级下拉选择 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/bento_phone_portrait_mcp_oauth.png) | 高对比度授权验证码、复制与跳转浏览器双核操作 |


