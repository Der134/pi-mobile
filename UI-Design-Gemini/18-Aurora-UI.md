# 18 · Aurora UI（极光弥散与液态渐变光晕风格）

> **设计风格定义**：源自北极圈高空极光（Northern Lights）与现代 Web3 前沿流体光彩的 Aurora UI 设计语言。完全摒弃沉闷的纯色与生硬的几何断裂，以**多相态液态极光晕染（Liquid Aurora Mesh Gradients）**、**无边界弥散光幕（Borderless Luminescent Curtains）** 以及空灵幽邃的北极夜幕暗底，为代码代理打造出如梦似幻、流转不息的数字极光工作殿堂。

---

## 一、视觉哲学与排版规则（严格对齐 32.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 32 页（`32.png`）所示规范：
  - **核心动作（Primary Move）**：`aurora ui`（极光弥散与液态流体）
  - **表面行为（Surface Behavior）**：`glowing fluid`（流动发光液态场）
  - **视觉特征（Visual Signature）**：`vibrant gradient blurs`（高饱和渐变模糊）
  - **AI 关键词（AI Keywords）**：`aurora background, mesh gradient, luminous glow, fluid colors, soft blur`
- **[FACT]** 以模拟北极光的柔和、有机渐变模糊为核心特征。无需沉重结构元素，即可营造出深邃层次感与迷人视觉张力。
- **[FACT]** 空间底座为空灵深邃的夜幕冷黑（`#0A0B14`），卡片采用大曲率悬浮半透玻璃（圆角 `20dp`，`backdrop-filter: blur(20px)`），弥散光环从极地碧绿（`#00F5A0`）平滑过渡至极光紫罗兰（`#7F00FF`）与冰青（`#00F2FE`）。
- **[INFERENCE]** 在 PiPocket 中，Aurora UI 让单调的代码终端升华为纯粹的视觉享受，尤其在暗光环境下，柔和流淌的彩色光幕既保护视力又极具治愈感。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Arctic Night & Luminous Aurora Palette）
- **Arctic Canvas 底座**：`#060913`（北极夜幕最深处冷黑）
- **Aurora Emerald（极地碧绿）**：`#00F5A0`（生命力充盈的极光绿）
- **Polar Cyan（极圈冰青）**：`#00D9F5`（晶莹冰透天青）
- **Aurora Violet（极光紫罗兰）**：`#7928CA`（神秘高维紫）
- **Solar Flare Pink（耀斑粉红）**：`#FF0080`（高能量耀斑粉）
- **Aurora Card 背景**：`rgba(15, 23, 42, 0.55)`（半融化的极地浮冰暗舱）
- **Luminescent Border（弥散光边）**：`1px solid rgba(0, 245, 160, 0.25)`，带柔和光晕扩展
- **Ambient Halo（环境光幕）**：`0 0 35px -5px rgba(0, 217, 245, 0.25), 0 0 15px rgba(121, 40, 202, 0.2)`

### 2. 字体与排版
- **主要字体**：Plus Jakarta Sans / Satoshi / Noto Sans SC
- **标题排版**：`FontWeight.w700`，字号 `17pt`，文字本身填充以三色极光渐变并带有发光阴影
- **等宽代码字体**：Cascadia Code / JetBrains Mono，`12pt`，荧光极光多色语法渲染

### 3. 按钮特效与微交互（Liquid Aurora Wave & Chromatic Breathing）
- **默认态**：流线型极光能量胶囊，内部包裹着缓慢流动的三色极光网格渐变。
- **悬停态（Hover）**：极光流速倍增，四周喷薄出宛如日冕般的 **全光谱弥散晕环（Volumetric Corona Glow）**。
- **按压态（Pressed）**：触按点瞬间激发一圈 **液态极光波纹（Liquid Aurora Wave）** 贯穿整颗按钮，伴随柔和的深呼吸阻尼回弹（Breathing Damping `Curves.easeInOutCubic`）。
- **交互动作特效**：
  - Agent 思考中：顶栏极光天幕由平静的碧绿冰青演化为狂暴的紫粉风暴，光流波澜随推理步数层层推进。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Aurora Observatory）
- **顶部极光天际穹顶（Celestial Aurora Canopy）**：
  - 屏幕顶部 25% 面积被一片流动的极光云霞笼罩，实时反映引擎核心温度与心跳，Logo 在光雾中静谧显现。
- **核心运转光球（Aurora Core Node）**：
  - 主控卡片周围环绕着碧绿与冰青交织的光晕流带，启停控制键仿佛一颗被极光托起的夜明珠。
- **MCP 极光矩阵（Aurora MCP Pods）**：
  - 每一个 MCP 服务器拥有一道专属的极光光谱标识（stdio 绿青光谱，http 紫粉光谱），连接状态以微光幕帘的形式在卡片四周缓缓垂落。
- **极光暗舱终端（Arctic Console Deck）**：
  - 深邃冰夜底色，终端代码文字带有细微的极光发光描边，执行完成时整块终端掠过一波绿色极光微风。

### 2. 会话管理界面（Sessions Northern Horizon）
- **极光水平线画卷**：每个会话项为一条横向流淌的柔光光带，按时间线从晨曦天青平滑过渡至子夜紫罗兰，轻触时整条光带向外舒展绽放。

### 3. 聊天与执行界面（Chat Luminescent Nebula）
- **星云对话流**：
  - 用户气泡：包裹在淡紫极光雾气中的半透轻纱（`rgba(121, 40, 202, 0.2)`）。
  - 助手气泡：冰青微光流体面板，思考链路折叠卡带有随时间微调色相的极光流苏（✦）。
- **底部输入底槽（Aurora Island Composer）**：
  - 悬浮于暗夜底座上方的极光胶囊岛，输入边框在聚焦时绽放出夺目的北极绿环，右侧为全光谱流光发射键。

### 4. ★ MCP UI 体系（MCP Aurora Gateway）
- **MCP 极光天网看板**：
  - 各个 MCP 服务器之间呈现出相互交织的光纤极光束（Aurora Leylines），直观展示数据通信带宽与调用频次。
- **stdio / HTTP 配置抽屉**：
  - 优雅的极光幕布式滑入面板，滑块与开关拨动时拖拽出绚丽的流光尾迹（Photon Trail）。
- **OAuth 设备认证流**：
  - 居中呈现一块被极光微光托起的纯净数字板，验证码以极光渐变字闪耀，并附有一键极速授权流光按钮。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 顶部标有极光丝带徽章 `[AURORA MCP CONNECTOR]`，执行中卡片整体被一层柔和的紫粉色能量光晕包裹，执行完成平滑转为翡翠碧绿。

---

## 四、界面结构布局图解（Visual Layout Schema）

```text
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 ( ✦ ✦ ✦ CELESTIAL AURORA CANOPY: EMERALD -> CYAN -> VIOLET MESH ✦ ✦ ✦ )
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~────────────────~~~~~~~~
 ┌─ PiPocket Aurora Node ─────────────────────── [ ● SYSTEM LUMINOUS ] ─┐
 │                                                                      │
 │  ╭─── AURORA ENGINE CORE (BREATHING NODE) ─────────────────────────╮ │
 │  │  Status: Resonant (Node 26.4.0)          Active: 04h:12m         │ │
 │  │  Memory: 118MB In Halo                   Tokens: 28.5K / Light   │ │
 │  │                                                                  │ │
 │  │  [ ⚡ HALT CORE LIGHT ]           [ ✦ FLUID RESEED (RESTART) ]   │ │
 │  ╰──────────────────────────────────────────────────────────────────╯ │
 │                                                                      │
 │  ╭─── AURORA MCP LEYLINES ─────────────────────────────────────────╮ │
 │  │  ✦ mcp-filesystem    [stdio]  Emerald Halo Active  (12 tools)    │ │
 │  │  ✦ mcp-network-hub   [http]   Cyan/Pink Mesh Linked (Connected)  │ │
 │  ╰──────────────────────────────────────────────────────────────────╯ │
 │                                                                      │
 │  ╭─── ARCTIC TERMINAL (AURORA NIGHT CONSOLE) ───────────────────────╮ │
 │  │  > calling mcp tool: read_directory("app/lib")                    │ │
 │  │  > aurora spectral synthesis completed: 0 errors                 │ │
 │  ╰──────────────────────────────────────────────────────────────────╯ │
 │                                                                      │
 │  ╭─── AURORA ISLAND COMPOSER ───────────────────────────────────────╮ │
 │  │  [ 📎 Cosmic Attacher ]  Converse with Aurora Agent...  [ ✦ SEND ]│ │
 └──┴──────────────────────────────────────────────────────────────────┴─┘
```

---

## 五、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Aurora UI（北极光弥散与流体微光）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Spectral Aurora Four-Panes Central）
深邃夜幕星空、天青翡翠与紫罗兰流体网格弥散四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Aurora UI 平板横屏四栏全景](renders/aurora_tablet_wide_4pane.png)

### 2. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Fluid Mesh Hub）
高分辨率平板竖屏下的极光天幕流体光晕与半透明呼吸卡片：
![Aurora UI 平板竖屏工作台](renders/aurora_tablet_portrait.png)

### 3. 手机横屏操作流（Phone Landscape 792×360 - Polar Glow Horizon）
移动端横屏适配的极地流光对话流与微光工具调用卡：
![Aurora UI 手机横屏执行流](renders/aurora_phone_landscape.png)

### 4. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/aurora_phone_portrait_chat.png) | 极光流体呼吸外框、翡翠绿微光高亮、弥散光晕半透明气泡 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/aurora_phone_portrait_mcp_hub.png) | 极光天幕卡片、呼吸光晕节点、天青色/紫罗兰弥散光彩标签 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/aurora_phone_portrait_mcp_drawer.png) | 极光流体模糊幕墙、流光渐变输入框边框、极光胶囊动作键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/aurora_phone_portrait_mcp_oauth.png) | 极光星云授权晶片、发光验证码、流体弥散渐变按键 |

