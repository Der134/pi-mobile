# 06 · Flat Design（经典扁平化 2.0 现代纯平风格）

> **设计风格定义**：源自经典 Flat Design 与现代 Stripe/Material 扁平进化版的 2.0 设计语言。坚决剔除一切拟物投影、羽化模糊与复杂光效，纯粹依靠明快饱满的功能色块（Functional Color Blocking）、精准无暇的 2D 几何图标、高对比色彩胶囊徽章以及清晰明了的平整卡片，达成毫秒级可理解性与极致清爽的代码工作流。

---

## 一、视觉哲学与排版规则（严格对齐 6.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 06 页（`6.png`）所示规范：
  - **核心动作（Primary Move）**：`2d`（纯平二维）
  - **表面行为（Surface Behavior）**：`minimalist`（极简主义）
  - **视觉特征（Visual Signature）**：`bold colors`（鲜明纯色块）
  - **AI 关键词（AI Keywords）**：`flat colors, simple shapes, clean icons, no decorative shadows`
- **[FACT]** 扁平化到今天依然好用，尤其适合移动端和需要快速上线的产品。图标、颜色和字体层级要够清楚，否则去掉阴影以后，按钮也容易跟着消失。
- **[FACT]** 界面严格遵循纯 2D 零阴影结构，色彩以饱和鲜明色块构建（道奇蓝 `#1E88E5`、鲜绿 `#43A047`、珊瑚红 `#E53935`），并使用剪影扁平矢量图标。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Clean Functional Chromatic Palette）
- **Canvas 背景**：`#F8FAFC`（清透雪青灰）
- **Card 默认背景**：`#FFFFFF`（纯平白底）
- **Top Header 背景**：`#1D4ED8`（经典高纯度皇家蓝，Royal Blue）
- **AI 思考强调（Reasoning）**：`#059669`（翡翠翠绿）
- **MCP 服务器标识（Server Stdio）**：`#2563EB`（电光蓝）
- **MCP HTTP 标识（Server HTTP）**：`#0D9488`（海蓝绿）
- **警告与错误色**：`#DC2626`（警示正红）
- **终端背景**：`#1E293B`（板岩深蓝灰，语法高亮采用高饱和扁平色）
- **Border 边框**：`1px solid #E2E8F0`（极浅中性线）
- **Shadow 投影**：`none`（坚决零投影）

### 2. 字体与排版
- **界面字体**：Inter / SF Pro Text / Noto Sans SC，`FontWeight.w600`（标题）与 `w400`（正文）
- **字号阶梯**：顶栏标题 `17pt`，卡片标题 `14pt`，说明正文 `12.5pt`，微标签 `10pt`
- **代码字体**：Fira Code / JetBrains Mono，`12pt`，行高 `1.6`

### 3. 按钮特效与微交互（Flat Color Step & Instant Ripple）
- **默认态**：纯平实色圆角矩形，内部文字与图标垂直居中对齐，高饱和色彩填充。
- **悬停态（Hover）**：色彩加深一个色阶阶梯（Color Step Shift，如 `#2563EB` -> `#1D4ED8`），过渡时长 `100ms Linear`。
- **按压态（Pressed）**：触发以触击点为中心的 **高对比圆形平铺水波纹（Flat Crisp Ripple）**，同时底色加深至 `#1E40AF`。
- **交互动作特效**：
  - 开关（Switch）：纯平双色轨道，开启为翡翠绿 `#059669`，关闭为板岩灰 `#CBD5E1`，滑块为纯白扁平圆形。
  - 进度指示：纯色双段矩形进度条，无光泽或发光渐变，平直推进。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Flat Dashboard）
- **皇家蓝实色顶栏**：纯蓝背景上方展示反白 Logo `πPocket` 与用户头像。
- **AI 推理状态横条（Emerald Banner）**：翠绿底反白字横幅 `[ AI Agent Reasoning... ]`，右侧带旋转八角齿轮平图标。
- **MCP 服务直连卡片（Solid Flat Cards）**：
  - 纯白长条卡，左侧为实色圆角图标方块，中间为服务名称与 `stdio` 蓝底药丸徽章，右侧为导航箭头。
- **板岩灰实色终端（Terminal Block）**：
  - 平整的深灰方框，顶部灰色文字标明 `TERMINAL`，内部绿色命令行提示符 `> checking dependencies...`。
- **底部双色扁平控制栏**：左侧绿色按钮 `[ Start Server ]`，右侧蓝色按钮 `[ Configure ]`。

### 2. 会话管理界面（Sessions Flat List）
- **分类清晰的卡片组**：按项目组织为 `Active Projects` 扁平区域。
- **状态芯片丰富**：每个条目右侧带有鲜明的扁平微胶囊徽章（`Published` 翠绿、`Unpublished` 淡青、`Paused` 琥珀橙）。

### 3. 聊天与执行界面（Chat Clean Stream）
- **对话气泡**：
  - 用户气泡：高饱和皇家蓝（`#2563EB`），反白文字，右上角带小倒角。
  - 助手气泡：纯平浅灰白（`#F1F5F9`），文字纯黑，左侧紧贴头像圆标。
- **代码块**：纯平板岩黑框，顶部单色横条标明语言名称，右上角为蓝色扁平 `Copy` 文本按钮。
- **底部输入栏**：紧贴底部的整洁白色长条框，右侧圆形蓝色平底发送按钮。

### 4. ★ MCP UI 体系（MCP Flat Manager）
- **MCP 服务器列表（Flat Grid / Rows）**：
  - 每一行展示为整洁的纯白扁平卡，包含服务图标、名称、协议胶囊（`stdio` 蓝色 / `http` 紫色）、状态指示单色小圆点（绿色运行 / 灰色空闲）。
  - 右侧并排两颗功能按钮：扁平蓝底 `[ Quick Action ]` 与红底 `[ Stop ]`。
- **stdio / HTTP 配置抽屉**：
  - 纯白背景弹窗，每个字段带有实色浅灰输入底槽（`#F1F5F9`），聚焦时产生 `2px solid #2563EB` 扁平外边框。
- **OAuth 授权卡片**：
  - 顶部天蓝色横条标注 `MCP OAuth Verification`，内部用大号等宽粗黑体显示设备码，附带醒目的蓝色填充按钮 `[ Copy Verification Code ]`。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 带有蓝色顶部的扁平分体式卡片，上栏标明 `MCP TOOL: filesystem.write_file`，下栏展示入参及输出，清晰明朗。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Flat Design 2.0（现代纯平设计）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Flat Design 概念视觉全景](renders/flat_design_ui_1791341039836.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Clean Flat Four-Panes Central）
无拟物反光、纯色分块、严谨信息架构四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Flat Design 平板横屏四栏全景](renders/flat_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Flat Grid Hub）
高分辨率平板竖屏下的整洁平铺卡片与现代明晰色块：
![Flat Design 平板竖屏工作台](renders/flat_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Crisp Horizon）
移动端横屏适配的高通透度纯平排版与工具调用卡：
![Flat Design 手机横屏执行流](renders/flat_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/flat_phone_portrait_chat.png) | 扁平两分体式调用卡、亮蓝操作栏、纯净输入框与直角圆角适中 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/flat_phone_portrait_mcp_hub.png) | 纯净白色扁平卡片、stdio/http 胶囊标签、扁平纯色操作开关 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/flat_phone_portrait_mcp_drawer.png) | 实色浅灰输入底槽、2px 扁平蓝色聚焦边框、纯平底栏 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/flat_phone_portrait_mcp_oauth.png) | 天蓝色标头、大号等宽粗黑体验证码、高亮蓝色填充按钮 |


