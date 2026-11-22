# 17 · Vaporwave（蒸汽波与 80s 赛博复古霓虹风格）

> **设计风格定义**：源自 1980~1990 年代互联网黎明期的蒸汽波与复古未来主义美学（Vaporwave & Cyber-Nostalgia）。深度融合**经典 Windows 95 浮雕视窗系统（Beveled Win95 Chrome）**、**落日霓虹紫粉渐变（Sunset Neon Magenta & Cyan）**、无限向远方延伸的透视线框网格（Wireframe Horizon）、VHS 磁带扫描线以及日文片假名排版，为现代 AI Agent 客户端注入浓郁的复古赛博梦境氛围。

---

## 一、视觉哲学与排版规则（严格对齐 31.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 31 页（`31.png`）所示规范：
  - **核心动作（Primary Move）**：`vaporwave`（蒸汽波与赛博怀旧）
  - **表面行为（Surface Behavior）**：`neon nostalgia`（霓虹复古怀旧感）
  - **视觉特征（Visual Signature）**：`retro-futuristic`（复古未来主义梦境）
  - **AI 关键词（AI Keywords）**：`vaporwave aesthetic, synthwave, retro-futuristic, neon pastel, 80s-90s digital`
- **[FACT]** 源自 1980 至 1990 年代早期数字文化、合成波（Synthwave）与霓虹梦境的怀旧复古未来主义美学。如梦似幻、带有俏皮戏仿，视觉识别度极高。
- **[FACT]** 空间底座采用落日暗紫夜空（`#180B28` 至 `#4A154B`），卡片融合经典 Win95 灰调（`#C0C0C0`）与经典深海蓝标题栏（`#000080`），文字与边框采用热霓虹洋红（`#FF71CE`）与电光天青（`#01CDFE`）。
- **[INFERENCE]** 在 PiPocket 中，Vaporwave 将尖端的 LLM 与 MCP 运行解构为「90 年代超现实黑客工作站」，在极度复古的视窗中运行最新一代 Coding Agent，形成强烈的赛博朋克反差萌。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Neon Sunset & Win95 Chrome Palette）
- **Sunset Deep Purple 底座**：`#180B28`（落日暗紫夜空）
- **Neon Hot Pink（热霓虹粉）**：`#FF71CE`（洋红高光文字）
- **Electric Cyan（电光天青）**：`#01CDFE`（赛博青蓝高光）
- **Pastel Mint（淡薄荷绿）**：`#05FFA1`（就绪状态绿）
- **Dreamy Purple（迷幻紫罗兰）**：`#B967FF`（思维链高光）
- **Win95 Classic Gray（复古视窗灰）**：`#C0C0C0`（经典窗口底色）
- **Win95 Title Gradient**：`linear-gradient(90deg, #000080, #1084D0)`（经典深海蓝到天蓝）
- **Classic Bevel 浮雕边框**：
  - 凸起按键（Raised）：`border-top: 2px solid #FFFFFF; border-left: 2px solid #FFFFFF; border-right: 2px solid #404040; border-bottom: 2px solid #404040;`
  - 凹陷插槽（Sunken）：`border-top: 2px solid #404040; border-left: 2px solid #404040; border-right: 2px solid #FFFFFF; border-bottom: 2px solid #FFFFFF;`

### 2. 字体与排版
- **复古点阵与衬线**：MS Sans Serif / VT323 / W95FA / Noto Sans JP
- **标题排版**：大写加宽全角字符，附带日文片假名小注（如 `PiPocket AI // パイポケット`）
- **等宽终端字体**：Courier New / Fixedsys Excelsior，`11.5pt`，明艳霓虹粉绿双色

### 3. 按钮特效与微交互（Bevel Inversion & Glitch Pulse）
- **默认态**：经典 Win95 双色浮雕灰键，内部文字清晰加粗。
- **悬停态（Hover）**：浮雕边框四周泛起 `#FF71CE` 霓虹粉红色霓虹光晕，字符产生轻微 RGB 色散抖动。
- **按压态（Pressed）**：**浮雕边框物理反转（Bevel Inversion）** —— 上左转为暗灰 `#404040`，下右转为白光 `#FFFFFF`，内容文字向右下方微位移 `1px 1px`，产生极致纯正的 1995 年按键触感。
- **交互动作特效**：
  - 加载等待态：经典 Win95 沙漏动画图标（Hourglass Pixel Icon）伴随像素星芒闪烁。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Win95 Virtual Desktop）
- **多视窗小部件桌面**：
  - **视窗 1 [ENGINE_SERVICE.EXE]**：
    - 经典深蓝标题栏，右侧为小叉号 `[✕]`。窗口内部为纯白凹槽，显示当前 Node 26.4.0 核心运行日志，底部带有 Win95 经典凸起操作键 `[ OK ]`、`[ Cancel ]`。
  - **视窗 2 [MCP_MANAGER.DLL]**：
    - 展示已挂载的虚拟驱动器（Drive C: Local Stdio, Drive D: Remote HTTP），右侧带有复古软盘图标。
- **底部复古任务栏（Retro Taskbar）**：
  - 屏幕底端横贯灰色的经典任务栏，左侧为凸起开始按钮 `[ 🪟 Start ]`，右侧带有时钟与微型扬声器图标。

### 2. 会话管理界面（Sessions File Manager）
- **文件资源管理器（Win95 Explorer）**：
  - 经典的左侧黄色文件夹目录树，右侧为带 32×32 像素图标的大网格文件列表，每个会话呈现为一个带有 `PI_` 前缀的复古文档图标。

### 3. 聊天与执行界面（Chat Cyber Dialogue Window）
- **霓虹视窗聊天流**：
  - 对话消息承载于经典的灰白双色聊天视窗内，用户提问带粉色霓虹加亮，助手回复带青色霓虹高光。
  - 思考过程折叠栏标注为 `✦ REASONING_KERNEL.SYS (EXPAND)`，展开呈现带绿色 CRT 扫描线显像管质感的等宽输出。
- **底部命令行底槽**：
  - 带有经典凹槽边框的长条输入框，右侧配备软盘保存图标与灰色凸起发送键 `[ Send >> ]`。

### 4. ★ MCP UI 体系（MCP Virtual Device Matrix）
- **设备管理器视窗（Device Manager MCP Tree）**：
  - 仿照经典设备管理器，呈现为树状节点：
    `[-] Ports (COM & LPT)`
    `  ├─ 💾 MCP Stdio Bus (Local node-server)`
    `  └─ 🌐 MCP Winsock Bridge (https://remote.mcp)`
- **stdio / HTTP 配置对话框**：
  - 经典的 Tabbed Properties 属性对话框（General / Port Settings / Advanced），支持复古下拉框与勾选框配置。
- **OAuth 设备认证流**：
  - 弹出如同 Windows 安装向导一般的 Setup Wizard 弹窗，正中为绿色荧光验证码，下方带有两枚标准步骤按钮 `[ < Back ]` 与 `[ Finish ]`。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 表现为一个独立的工具执行视窗，顶部标题栏标注 `[RUNNING: mcp__filesystem.exe]`，执行完毕弹出一记经典的系统通知小气泡。

---

## 四、界面结构布局图解（Visual Layout Schema）

```text
╔════════════════════════════════════════════════════════════════════════╗
║ 🪟 PiPocket OS v95 [パイポケット] - (Agent Engine)          [_][□][✕]  ║
╠════════════════════════════════════════════════════════════════════════╣
║ File(F)  Edit(E)  View(V)  MCP-Connect(M)  Help(H)                     ║
╟────────────────────────────────────────────────────────────────────────╢
║ ┌─ [C:\SYSTEM\MCP_SERVERS.EXE] ───────────────────────────[_][□][✕]──┐ ║
║ │ 💾 Drive C: (stdio)  -> node mcp-server.js   [ACTIVE]               │ ║
║ │ 🌐 Drive D: (http)   -> https://api.remote   [OAUTH_OK]             │ ║
║ │ ┌──────────────────────┐  ┌───────────────────────────────────────┐ │ ║
║ │ │ [ ADD NEW DEVICE... ]│  │ [ TEST PORT COMM ]                    │ │ ║
║ │ └──────────────────────┘  └───────────────────────────────────────┘ │ ║
║ └────────────────────────────────────────────────────────────────────┘ ║
║ ┌─ [CRT_TERMINAL.COM - 80x25] ────────────────────────────[_][□][✕]──┐ ║
║ │ > PIPOCKET AI REASONING KERNEL ACTIVE                              │ ║
║ │ > SCANNING WORKSPACE DIRECTORIES...                                │ ║
║ │ > CALLING MCP TOOL: mcp__filesystem__read                          │ ║
║ │ > [OK] 0 ERRORS DETECTED                                           │ ║
║ └────────────────────────────────────────────────────────────────────┘ ║
╠════════════════════════════════════════════════════════════════════════╣
║ [ 🪟 Start ] │ 📁 Session #01 │ 💾 Engine ON │        ⏰ 10:42 PM (VHS)║
╚════════════════════════════════════════════════════════════════════════╝
```

---

## 五、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Vaporwave（蒸汽波美学与复古 Win95）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Retro Cyber Four-Panes Central）
Windows 95 灰白三维边框、霓虹粉青渐变、CRT 扫描线四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Vaporwave 平板横屏四栏全景](renders/vaporwave_tablet_wide_4pane.png)

### 2. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Win95 Window Hub）
高分辨率平板竖屏下的经典操作系统多窗口排版与古董界面：
![Vaporwave 平板竖屏工作台](renders/vaporwave_tablet_portrait.png)

### 3. 手机横屏操作流（Phone Landscape 792×360 - Neon Glitch Horizon）
移动端横屏适配的粉青色调 VHS 磁带感问答流与工具窗口：
![Vaporwave 手机横屏执行流](renders/vaporwave_phone_landscape.png)

### 4. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/vaporwave_phone_portrait_chat.png) | Win95 凹凸灰边窗体、CRT 绿色终端命令行、洋红色复古光效 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/vaporwave_phone_portrait_mcp_hub.png) | 软盘与驱动器图标、Win95 标题栏带最小化/最大化/关闭、经典灰色实体键 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/vaporwave_phone_portrait_mcp_drawer.png) | 经典 3.1 对话框、灰色凹陷编辑框、灰色凸起 OK / Cancel 按钮 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/vaporwave_phone_portrait_mcp_oauth.png) | 拨号网络风格授权弹窗、等宽青色代码块、经典 Windows 系统音感按键 |

