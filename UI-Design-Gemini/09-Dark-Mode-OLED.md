# 09 · Dark Mode OLED（纯黑极致省电 OLED 风格）

> **设计风格定义**：专为 AMOLED / OLED 屏幕硬件物理特性量身定制的极致纯黑设计语言（Pure OLED Dark Mode）。画布底色彻底锁死在物理零发光的绝对真黑（True Black `#000000`），关闭超 80% 的自发光像素点，辅以高能量效率的荧光磷光绿（Phosphor Green `#00FF66`）、赛博电光青（Electric Cyan `#00E5FF`）与线框微光边缘，打造出极其省电、无眩光、适合暗光长效编程的硬核黑客终端。

---

## 一、视觉哲学与排版规则（严格对齐 9.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 09 页（`9.png`）所示规范：
  - **核心动作（Primary Move）**：`pure oled dark`（纯粹 OLED 暗黑）
  - **表面行为（Surface Behavior）**：`true blacks`（真黑像素关闭）
  - **视觉特征（Visual Signature）**：`high efficiency`（高效省电高对比）
  - **AI 关键词（AI Keywords）**：`true black, zero back-light, high-contrast, pure efficiency`
- **[FACT]** 画布是纯黑，而非普通深灰。这在 OLED 屏幕上能显著省电，在弱光环境下降低眼睛疲劳，感觉像专业工具而非消费级应用。
- **[FACT]** OLED 纯黑风格最严苛的铁律在于：**绝对真黑底板、禁止大面积漫反射灰色（Zero Mid-Gray Flood Fill）**。容器与面板仅靠极细发光线框（Wireframe Borders 1px）与局部点状荧光（Point-Light Luminescence）进行区隔。
- **[INFERENCE]** 在 PiPocket 中，OLED 纯黑模式极大延长了 Android 平板与手机进行重度模型推理与本地脚本构建时的电池续航，同时消除了夜间编码的视觉疲劳。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Pure True Black & High-Lumen Neon Palette）
- **OLED Canvas 物理黑**：`#000000`（100% 绝对纯黑，0% 发光率）
- **Card 线框背景（Subtle Well）**：`#05080A`（仅 3% 极深夜蓝黑）
- **Phosphor Green（运行/就绪主色）**：`#00FF66`（极亮荧光磷绿）
- **Electric Cyan（网络/MCP 主色）**：`#00E5FF`（高频电光青）
- **Cyber Amber（思考/警告色）**：`#FFB800`（琥珀荧光黄）
- **Error Red（错误/离线）**：`#FF2A6D`（高能霓虹深红）
- **Wireframe Border（发光线框）**：`1px solid #1A2E26`（微弱青黑线），激活态为 `1px solid #00FF66` 并带有 `0 0 8px rgba(0,255,102,0.4)`
- **文字主色**：`#FFFFFF`（纯白，强对比）与 `#94A3B8`（次级淡青冷灰）

### 2. 字体与排版
- **界面字体**：Space Grotesk / Fira Code / Noto Sans SC
- **标题排版**：`FontWeight.w700`，字号 `16pt`，字符间距 `0.5px`
- **等宽代码字体**：JetBrains Mono / Cascadia Code，`12pt`，行高 `1.65`，绿色终端高亮

### 3. 按钮特效与微交互（Phosphor Wireframe Flash & Neon Glow）
- **默认态**：黑色实底，周围环绕 `1px` 电青色或冷灰微发光细线框，内部文字高亮。
- **悬停态（Hover）**：线框发光度暴增，产生 **荧光呼吸光环（Neon Halo）** `box-shadow: 0 0 14px rgba(0, 229, 255, 0.45)`。
- **按压态（Pressed）**：触发 **荧光爆闪脉冲（Phosphor Pulse Flash）** —— 按钮内部瞬时被 `#00FF66` 全功率荧光绿填满 `60ms`，文字转为纯黑，随后平滑褪去至微发光态。
- **交互动作特效**：
  - 思考状态（Reasoning Pulse）：呈现为一条在纯黑底板上跳动的荧光绿心电图波形（Oscilloscope Sine Wave）。
  - MCP 连接指示灯：仿硬件物理绿色双色 LED 发光管，带微弱漫射晕圈。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine OLED Wireframe Deck）
- **顶部极简状态栏**：纯黑背景上仅保留绿色 Logo `πPocket` 与药丸状 `● ACTIVE` 绿色自发光芯片。
- **MCP 服务器机架卡（MCP Wireframe Racks）**：
  - 四行机架式卡片：`GitHub Auth (Online)`、`Vercel Deploy (Online)`、`AWS S3 (Idle)`、`Local Docker (Offline)`。
  - 每个卡片右侧装配有物理感极强的绿色或红色发光二极管（LED Diode），边框泛起幽绿细芒。
- **思考脉冲监视器（Reasoning Pulse HUD）**：
  - 纯黑视窗内跳动着平滑连续的动态正弦电波，下方微小荧光绿字滚动打印 `AI Thinking: Analyzing codebase structure...`。
- **暗夜终端窗口（Pure Terminal Console）**：
  - 真正的零背光终端，函数名采用鲜明冷青高亮，右下角悬浮一枚极亮发光的青色圆环操作键 `[ + ]`。

### 2. 会话管理界面（Sessions Monolith Index）
- **线框条目链**：每个会话为一条仅高 `56dp` 的极窄纯黑线框卡片，左侧带有垂直 2px 细色标，标识该会话最近使用的模型（Green = DeepSeek, Cyan = Claude, Amber = Kimi）。

### 3. 聊天与执行界面（Chat Cyberpunk Stream）
- **纯黑沉浸气泡**：
  - 消除大面积有色实心气泡以节省电量，采用镂空线框气泡（Wireframe Bubble）：用户为青色线框，助手为暗绿线框。
  - 代码块无多余灰底，直接由 `1px solid #222222` 线框框定，代码如同漂浮在深空中的绿色激光字迹。
- **底部输入控制器**：
  - 纯黑细线跑道，仅在聚焦时亮起一圈绿色外发光环，右侧为高亮白点回车发射键。

### 4. ★ MCP UI 体系（MCP Cyber HUD）
- **MCP 服务器监控看板**：
  - 顶部集成实时网络连接状态与延迟波形图（Latency Waveform Chart）。
  - 服务器列表支持一键 `Ping` 探活，测试通过时该行线框迸发一次绿色辉光扫描线（Scanline sweep）。
- **stdio / HTTP 配置抽屉**：
  - 纯黑底色的高对比表单，参数标签为浅灰等宽小字，输入时光标为闪烁的高能绿方块（Blinking Block Cursor）。
- **OAuth 设备认证卡片**：
  - 犹如黑客终端密匙牌，大字号数字以点阵发光字体（Dot Matrix Phosphor）呈现，下附两枚纯线框发光指令键。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 卡片顶部带有激光青色角标 `[MCP PROTOCOL]`，破坏性写操作时四周线框变为高频微闪的危险警示红光。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Dark Mode OLED（纯黑极夜与荧光线框）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Dark Mode OLED 概念视觉全景](renders/dark_mode_oled_1791341474749.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - OLED True-Black Four-Panes Central）
0% 发光能耗背景、磷光绿微光与暗夜终端四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Dark Mode OLED 平板横屏四栏全景](renders/oled_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Wireframe Cyber Hub）
高分辨率平板竖屏下的赛博线框卡片与极黑发光矩阵：
![Dark Mode OLED 平板竖屏工作台](renders/oled_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Cyber Terminal Horizon）
移动端横屏适配的黑客终端纯黑无眩光执行流：
![Dark Mode OLED 手机横屏执行流](renders/oled_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/oled_phone_portrait_chat.png) | 荧光绿与霓虹青微光线框、黑色素屏幕零功耗、代码终端原生黑客风 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/oled_phone_portrait_mcp_hub.png) | 纯黑底色卡片、0.75px 极细发光绿边、实时连接指示绿灯 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/oled_phone_portrait_mcp_drawer.png) | 纯黑背景抽屉、深邃凹槽输入框、极夜高对比霓虹保存按钮 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/oled_phone_portrait_mcp_oauth.png) | 点阵发光密匙牌质感、大字号磷光验证码、纯线框高亮按键 |


