# 04 · Neubrutalism（新野兽派与波普极潮风格）

> **设计风格定义**：源自 Gumroad、Figma 社区与当代潮流 Web3 视觉的新野兽派设计风格（Neubrutalism）。通过高饱和度的波普撞色、粗重利落的纯黑实线描边（3px Heavy Black Borders）、彻底抛弃羽化模糊的硬核实心投影（Hard-Edge Offset Shadows）以及贴纸化徽章，打破传统 IDE 与移动客户端沉闷、同质化的严肃基调，赋予开发工具无与伦比的视觉张力与复古玩趣。

---

## 一、视觉哲学与排版规则（严格对齐 4.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 04 页（`4.png`）所示规范：
  - **核心动作（Primary Move）**：`bold borders`（粗黑边框）
  - **表面行为（Surface Behavior）**：`black outlines`（黑色轮廓）
  - **视觉特征（Visual Signature）**：`primary colors`（原色块面）
  - **AI 关键词（AI Keywords）**：`bold borders, hard shadows, primary colors, flat blocks`
- **[FACT]** 粗黑边、硬阴影和高饱和色一来，页面会立刻有脾气。它很适合年轻品牌和创意工具，放进金融、医疗这类严肃场景就得谨慎。
- **[FACT]** 所有构件统一采用 `2.5px solid #000000` 强力黑色边框与 `4px 4px 0px #000000` 硬投影，配色严格限定在三原色与暖黄调：`#FFDE59`（原画明黄）、`#2563EB`（钴蓝）、`#FF5757`（珊瑚红）。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Electric Neo-Pop Palette）
- **Canvas 背景**：`#F9F6EE`（高档象牙白/浅香槟底，平衡高纯度色块）
- **Neo Yellow（主核/引擎）**：`#FFE500`（高亮柠檬黄）
- **Neo Green（推理/就绪）**：`#70E000`（生猛青柠绿）
- **Neo Pink（任务/动作）**：`#FF5D8F`（波普泡泡糖粉红）
- **Neo Purple（对话/用户）**：`#C77DFF`（电光薰衣草紫）
- **Neo Cyan（执行/终端）**：`#00F0FF`（赛博青天蓝）
- **Solid Stroke（描边）**：`3px solid #000000`（绝对实黑）
- **Hard Shadow（硬角阴影）**：`4px 4px 0px #000000`（卡片），`5px 5px 0px #000000`（主要按钮）

### 2. 字体与排版
- **主要标题字体**：Clash Display / Space Grotesk / Noto Sans SC，`FontWeight.w800~w900`，超大行间距与黑度
- **正文排版**：Space Mono / DM Sans，`FontWeight.w700`，字号 `13.5pt`，高对比纯黑
- **贴纸标语（Stickers）**：手绘星芒角标、波浪椭圆贴纸（`HOT!`, `ACTIVE`, `STDIO`），全大写粗黑体

### 3. 按钮特效与微交互（Physical Stamp Punch-In）
- **默认态**：亮色实底、`3px` 纯黑描边，外挂 `4px 4px 0px #000000` 偏移硬角实黑投影。
- **悬停态（Hover）**：逆向位移 `transform: translate(-2px, -2px)`，硬投影同步扩大至 `6px 6px 0px #000000`，产生浮起感。
- **按压态（Pressed / Stamp-In）**：彻底物理压平！`transform: translate(4px, 4px)`，硬投影瞬时收缩至 `0px 0px 0px #000000`，产生实体冲压落槽反馈（Physical Snap），阻尼时间 `90ms`。
- **交互动作特效**：
  - 点击按钮触发锯齿星芒微动效（Pop Starburst）。
  - 开关（Switch）为粗边框双色滑槽，滑块为方正黑色实心几何块，伴随机械「咔哒」声效。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Neo-Box）
- **顶部黄色主招牌（Yellow Neo Banner）**：`#FFE500` 黄底黑字，粗体 `PI POCKET AI // CODING AGENT`，右侧带闪电符号与药丸状 `[STATUS: ONLINE]` 绿色胶囊贴纸。
- **AI 推理卡（Green Neo Card）**：亮绿底 `#70E000`，3px 黑框，内置黑色圆点列表（Analyzing codebase / Generating solution），右下角带粗黑方块箭头 `[ > ]`。
- **MCP 服务器卡片（Yellow Block）**：明黄底色，顶部黑色反白药丸标注 `STDIO`，显示当前主服务 `Python Runtime [ACTIVE]`。
- **引擎操作主控键（RUN AGENT / RESTART）**：全宽大黄键，按压直接深陷到底板内。

### 2. 会话管理界面（Sessions Neo-Stickers）
- **清单形态**：由多个彩色积木块并排拼合，左侧为项目标签黄色竖条，右侧为不同任务卡（粉红任务卡、薰衣草紫修复卡）。
- **活动徽章**：活动中会话右上角贴有倾斜 `12°` 的荧光绿多角星贴纸（Star Sticker）`[ACTIVE]`。

### 3. 聊天与执行界面（Chat Neo Comic Stream）
- **用户气泡**：硬核薰衣草紫大色块（`#C77DFF`），外加底部朝左的小粗尾巴，3px 黑框 + 4px 硬投影。
- **助手气泡**：赛博青蓝色块（`#00F0FF`），粗黑字排版。
- **工具调用卡（Neo Terminal Box）**：
  - 纯黑终端框嵌在青蓝气泡内，绿色等宽代码，顶部黑色标签条标明 `TOOL: BASH // GIT DIFF`。
- **底部输入底槽（Typewriter Input Bar）**：
  - 象牙白输入底框，内部字样 `Type your request...`，右侧配备一块枚红色正方形冲压发送大键 `[ -> ]`。

### 4. ★ MCP UI 体系（MCP Neo Control Deck）
- **MCP 服务看板卡片**：
  - 双色撞色卡片：左半为粉色基础信息区，右半为黄色状态监控区，中间以 3px 纯黑垂直断线隔开。
  - 协议标签采用波普印章样式：`[STDIO // LOCAL]`（黑底白字胶囊）、`[HTTP // REMOTE]`（青底黑字胶囊）。
- **stdio / HTTP 配置抽屉（Neo Sheet）**：
  - 顶部黑黄交替施工警示斑马纹（Safety Stripes）装饰条，输入框采用粗边框实体插槽设计，聚焦时边框变粗至 `4px`。
- **OAuth 设备认证卡片（Device Code Punch Card）**：
  - 呈现为一张复古打孔卡造型，四周带有黑色小锯齿，中央超大黑体打印验证码，带有「HOT!」粉红爆炸星标，下方为两颗平行的厚重实色按钮。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 顶部显眼标注醒目的黄色警示带 `[MCP PLUG-IN // DIRECT EXPOSURE]`，破坏性操作整体覆以鲜红粗边框，极大化防呆警示度。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Neubrutalism（新野兽派）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Neubrutalism 概念视觉全景](renders/neubrutalism_ui_1791340948735.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Neo-Brutalist Four-Panes Central）
高饱和度撞色、3px 纯黑粗边与实色硬投影四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Neubrutalism 平板横屏四栏全景](renders/neubrutalism_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Neo Punch Card Hub）
高分辨率平板竖屏下的粗边框打孔卡造型与波普色块开关：
![Neubrutalism 平板竖屏工作台](renders/neubrutalism_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Pop Contrast Flow）
移动端横屏适配的粗犷线条与黑黄撞色执行流：
![Neubrutalism 手机横屏执行流](renders/neubrutalism_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/neubrutalism_phone_portrait_chat.png) | 4px 硬投影气泡、黄色警示调用卡、实体落键感发送按键 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/neubrutalism_phone_portrait_mcp_hub.png) | 纯黑粗线卡片、荧光黄 "+ 添加 Server" 实体按钮、高对比直通状态 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/neubrutalism_phone_portrait_mcp_drawer.png) | 实体插槽输入框、黄色粗边焦点、高反差下拉选择菜单 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/neubrutalism_phone_portrait_mcp_oauth.png) | 粗边复古授权卡、超大黑体打印验证码、双色实体物理按键 |


