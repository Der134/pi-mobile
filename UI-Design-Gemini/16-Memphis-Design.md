# 16 · Memphis Design（孟菲斯几何波普狂想风格）

> **设计风格定义**：源自 1980 年代埃托·索特萨斯（Ettore Sottsass）与米兰孟菲斯设计小组的后现代主义反叛语言（Memphis Milano Movement）。彻底打破极简主义的冷漠与枯燥，通过**奔放的几何错位（Playful Asymmetrical Geometries）**、**标志性的波点/锯齿折线/水磨石纹理（Polka Dots & Squiggle Patterns）**、高能量糖果撞色（Candy Pop Accents）以及略微倾斜的俏皮标牌，将严谨的代码编译转化为一场充满活力与幽默感的后现代设计狂欢。

---

## 一、视觉哲学与排版规则（严格对齐 29.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 29 页（`29.png`）所示规范：
  - **核心动作（Primary Move）**：`memphis design`（孟菲斯后现代波普）
  - **表面行为（Surface Behavior）**：`pattern-rich`（丰富几何纹理）
  - **视觉特征（Visual Signature）**：`playful post-modern`（俏皮后现代狂欢）
  - **AI 关键词（AI Keywords）**：`memphis style, 80s aesthetic, geometric patterns, bold colors, squiggles`
- **[FACT]** 拥抱 1980 年代后现代主义，融合冲突纹理（Clashing Patterns）、几何形状与毫不妥协的高饱和色彩组合。俏皮不羁、过目难忘。
- **[FACT]** 界面采用复古奶白底座（`#FAF8F5`），散落 80 年代经典的五彩波点、黑色波浪折线（Squiggles）与几何纸屑（Confetti）；卡片采用 2.5px 纯黑硬边框搭配硬阴影（`4px 4px 0px #000000`），主色融合热粉红（`#FF69B4`）、亮宝蓝（`#4361EE`）与阳光黄（`#FFD166`）。
- **[INFERENCE]** 在 PiPocket 中，Memphis Design 赋予了沉闷的移动端命令行与 MCP 配置以孩童般的纯粹创作乐趣，让人在愉悦跳跃的视觉节奏中高效编码。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩与纹理规范（80s Memphis Post-Modern Tokens from 29.png）
- **Canvas 背景**：`#FAF8F5`（复古奶白底，散落三色碎屑 Terrazzo Confetti）
- **Hot Pink（主强调/跑道卡）**：`#FF69B4`（高能电光热粉红）
- **Bright Cobalt（副强调色）**：`#4361EE`（高饱和宝蓝）
- **Sunshine Yellow（MCP/高光）**：`#FFD166`（复古阳光明黄）
- **Graphic Black（轮廓描边）**：`#000000`（纯黑描边 `2.5px solid`）
- **Hard Offset Shadow**：`4px 4px 0px #000000`（绝对硬朗无虚化投影）
- **Squiggle & Pattern**：锯齿波浪分割线、三角形与波点印花
- **主文字颜色**：`#1A1A1A`（纯粹高对比黑）与 `#555555`（描述灰）
- **Pattern Fill（纹理填充）**：
  - 卡片顶部斑马斜纹装饰条：`repeating-linear-gradient(45deg, #292F36, #292F36 8px, #FFFFFF 8px, #FFFFFF 16px)`
  - 背景圆点阵：波点网格 `radial-gradient(#292F36 1.5px, transparent 1.5px) 16px 16px`

### 2. 字体与排版
- **复古波普字体**：Righteous / Futura Bold / Noto Sans SC
- **标题排版**：`FontWeight.w800`，字号 `18pt`，略带文字阴影 `2px 2px 0px #292F36`
- **代码字体**：Space Mono / JetBrains Mono，`12pt`，纯黑边框色块内嵌

### 3. 按钮特效与微交互（Geometric Wiggle & Confetti Pop）
- **默认态**：几何圆形与多边形结合按键，带有双色偏置硬阴影（Offset Duo-Tone Shadow）。
- **悬停态（Hover）**：按钮整体轻盈摇摆（Wiggle Animation `rotate(-3deg) -> rotate(3deg)`），背景波点微微流动。
- **按压态（Pressed）**：触击瞬间炸开一圈 **几何彩色纸屑粒子（Confetti Burst）**（包含微型三角、小方块与圆圈），伴随有力的触觉弹跳。
- **交互动作特效**：
  - 加载等待态：由一条黄色锯齿折线（Squiggle Wave）在屏幕中上下蜿蜒摆动。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Memphis Playground）
- **顶部波浪招牌（Squiggle Banner）**：
  - 奶白底色上横跨一条紫色锯齿波浪线，中央标牌带有倾斜 `-2.5°` 的醒目标签 `PI-POCKET // ENGINE READY!`。
- **核心三色几何积木（Trio Block Hero）**：
  - 左侧为粉色圆柱体形态的运行状态计，右侧为黄色三角旗形式的 MCP 指示器，中间嵌有一枚巨大的青色圆形启停主键。
- **斑马纹终端框（Zebra Stripe Console）**：
  - 纯黑代码框顶部配有黑黄交替警示斜纹，代码输出前带有俏皮的卡通小手图标指引。

### 2. 会话管理界面（Sessions Pop Scrapbook）
- **手账剪贴簿视图（Scrapbook Cards）**：
  - 每个会话仿佛一张倾斜贴在底板上的彩色便签纸，左上角贴着一条灰黑色的逼真「透明胶带（Washi Tape）」，充满后现代手作温度。

### 3. 聊天与执行界面（Chat Memphis Comic Strip）
- **漫画式几何气泡**：
  - 用户气泡：黄色长方形加粉色圆角，带粗黑边框与黑色硬投影。
  - 助手气泡：薄荷青大底座，思考过程折叠在一条紫色波浪褶皱带内。
- **底部输入底槽（Pop Composer）**：
  - 底部配有一排跳跃的波普小功能图元（星标、螺旋、小雷电），发送键为一枚鲜红色的实体大圆纽。

### 4. ★ MCP UI 体系（MCP Memphis Toybox）
- **MCP 服务积木玩具箱（Toybox Server Pods）**：
  - `stdio` 服务设计为一个明黄色的小方盒积木，带有黑色粗螺栓装饰角标；
  - `http` 服务设计为一个薄荷青的圆盘积木，两相拼接呈现极佳的玩具手办质感。
- **stdio / HTTP 配置抽屉**：
  - 弹窗充满波点底纹，输入滑块做成趣味的锯齿齿轮钮，参数复选框为俏皮的多角星形。
- **OAuth 设备认证流**：
  - 弹出如同 80 年代游戏厅兑奖券一般的复古卡片，大字号黑体验证码印在粉色折叠彩带上。
- **聊天中 MCP 专属工具调用**：
  - 带有醒目的锯齿双色彩带标示 `⚡ [MCP POP EXTENSION]`，调用的入参以几何表格卡片严密框选。

---

## 四、界面结构布局图解（Visual Layout Schema）

```text
/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\
  ★ PiPocket Post-Modern Engine ★       (●) (▲) (■)  [ 80s POP ACTIVE ]
\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/
   ┌──────────────────────────────────────────────────────────────┐ █
   │  [ / / ZEBRA HEADER / / ]                   [STATUS: GROOVY] │ █
   │  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────┐ │ █
   │  │ ● ENGINE     │  │ ▲ MCP TOOLS  │  │ ■ CONTEXT CONSUMED  │ │ █
   │  │ 26.4.0 ON    │  │ 3 CONNECTED  │  │ [▓▓▓▓▓▓░░░░] 62%    │ │ █
   │  │ (CORAL PINK) │  │ (MUSTARD YEL)│  │ (MINT TEAL BLOCK)   │ │ █
   │  └──────────────┘  └──────────────┘  └─────────────────────┘ │ █
   │                                                              │ █
   │  ╭─── PUSH-BUTTON CONTROLS ────────────────────────────────╮ │ █
   │  │  ( ★ HIT TO START ★ )         [ REBOOT TOYBOX ]         │ │ █
   │  ╰─────────────────────────────────────────────────────────╯ │ █
   └──────────────────────────────────────────────────────────────┘ █
     ████████████████████████████████████████████████████████████████
   ┌──────────────────────────────────────────────────────────────┐
   │ ~ ~ SQUIGGLE CHAT COMIC STREAM ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ │
   │ ╭──────────────╮                                             │
   │ │ USER [10:42] │ -> "Build me a new API route in server.ts!" │
   │ ╰──────────────╯                                             │
   │ ╭──────────────────────────────────────────────────────────╮ │
   │ │ ✦ PIPOCKET: "Groovy! Calling MCP Filesystem right now!"  │ │
   │ │ ┌── [MCP::STDIO] ──────────────────────────────────────┐ │ │
   │ │ │ Command: write_file("server.ts")                     │ │ │
   │ │ └──────────────────────────────────────────────────────┘ │ │
   │ ╰──────────────────────────────────────────────────────────╯ │
   └──────────────────────────────────────────────────────────────┘
```

---

## 五、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Memphis Design（孟菲斯后现代波普）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Memphis Pop Four-Panes Central）
斑马纹、波浪曲线、几何波普实色硬阴影四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Memphis Design 平板横屏四栏全景](renders/memphis_tablet_wide_4pane.png)

### 2. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Pop Geometry Hub）
高分辨率平板竖屏下的旋转倾斜波普卡片与撞色波点纹理：
![Memphis Design 平板竖屏工作台](renders/memphis_tablet_portrait.png)

### 3. 手机横屏操作流（Phone Landscape 792×360 - Retro Pop Horizon）
移动端横屏适配的 80 年代波普插画感问答流与工具执行卡：
![Memphis Design 手机横屏执行流](renders/memphis_phone_landscape.png)

### 4. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/memphis_phone_portrait_chat.png) | 漫画对话框、波浪线分割、撞色荧光色块与实色黑色硬投影 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/memphis_phone_portrait_mcp_hub.png) | 旋转 -1° 活泼卡片、斑马纹协议胶囊、彩色几何图案开关 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/memphis_phone_portrait_mcp_drawer.png) | 彩色波普边框输入框、爆炸星标聚焦提示、高对比复古底色 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/memphis_phone_portrait_mcp_oauth.png) | 波普爆炸贴纸造型、亮粉/薄荷绿双色按键、粗黑体授权码 |

