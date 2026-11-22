# 02 · Minimalism & Swiss Style（极简与瑞士国际主义风格）

> **设计风格定义**：源自 1950 年代瑞士苏黎世与巴塞尔的国际主义平面设计风格（International Typographic Style）。以纯粹的数学网格、非对称排版、黑白极度对比与标志性「国际红（Swiss Red）」为根基，强调内容的绝对客观与信息架构的无缝可读性。

---

## 一、视觉哲学与排版规则（严格对齐 2.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 02 页（`2.png`）所示规范：
  - **核心动作（Primary Move）**：`rational order`（理性秩序）
  - **表面行为（Surface Behavior）**：`mathematical spacing`（数学化空间）
  - **视觉特征（Visual Signature）**：`disciplined clarity`（纪律性清晰）
  - **AI 关键词（AI Keywords）**：`Swiss grid, clean typography, white space, high contrast`
- **[FACT]** 瑞士风格彻底摒弃任何拟物投影、渐变、多重卡片嵌套与浮华装饰；所有层级全部依靠**字体字重对比（Helvetica/Neue Haas Grotesk Bold vs Regular）**、**显著的瑞士国际蓝方块（#0052FF）与纯黑几何块**、**大号序列号（01, 02, 03）** 与 **细如发丝的水平分割线（0.75px Hairlines）** 组织。
- **[FACT]** 排版逻辑严格遵从基线网格（Baseline Grid of 8pt/16pt），所有文字均坚决左对齐，大量运用理性克制的非对称留白，使密集的 Agent 编译数据转化为优雅的瑞士报刊式结构。
- **[INFERENCE]** 与 Bento Box 的多色彩块不同，瑞士风格将 MCP 服务器和终端代码全部转化为极简表格（Data Grid）与纯黑单色控制台，将干扰降到最低。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Swiss Red & Monochrome Palette）
- **Canvas 背景**：`#FFFFFF`（纯粹极简白）
- **次级底色（Code Block / Terminal）**：`#000000`（纯黑底）与 `#F4F4F4`（冷灰辅助带）
- **文字主色**：`#000000`（高纯度实黑，对齐 `rgba(0,0,0,0.92)`）
- **文字副色**：`#555555`（中性铅灰，用于元数据）
- **Swiss Accent（核心强调）**：`#E6261F`（瑞士国际红，RGB: 230, 38, 31）
- **Status Green（就绪状态点）**：`#10B981`（单点绿徽章）
- **分割线（Hairline）**：`0.75px solid #000000` 与 `0.5px solid #E5E5E5`
- **Shadow 投影**：`none`（零投影，纯平面结构）

### 2. 字体与排版
- **主要无衬线字体**：Neue Haas Grotesk / Helvetica Neue / Noto Sans SC
- **超大序号（Index Numerals）**：`FontWeight.w900`，字号 `32pt~44pt`，颜色 `#E6261F`
- **主标题（H1 Section）**：`FontWeight.w800`，字号 `20pt`，全大写字母间距 `letterSpacing: -0.5px`
- **标签与元数据**：`FontWeight.w700`，字号 `11pt`，大写字母间距 `letterSpacing: 1.2px`
- **等宽代码字体**：Univers Monospaced / JetBrains Mono，`FontWeight.w400`，`12pt`

### 3. 按钮特效与微交互（Mechanical Precision & Color Inversion）
- **默认态**：纯黑实底白字，或瑞士红实底白字，边角为 **直角（Radius 0px）** 或极致精细微倒角（Radius 2px）。
- **悬停/聚焦（Hover）**：立即 **色彩反转（Inversion）** —— 黑色底变为纯白底，文字变为纯黑，带有 `1.5px solid #000000` 的锋利边框。过渡时间 `0ms`（机械即时切态）。
- **按压态（Pressed）**：文字产生 `letter-spacing: 0.5px` 微收缩，背景瞬态切换为 `#E6261F`，伴随精准的触觉震动（Haptic Tick）。
- **交互动作特效**：
  - 开关切换：双态滑块去除圆润胶囊形态，采用方块拨动式机械开关（Rectangular Toggle）。
  - 执行加载态：单行红黑交替平铺虚线（Barcode Animation）水平位移扫描。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Swiss Blueprint）
- **`01 / ENGINE STATUS` 分区**：
  - 巨大红字 `01` 紧邻大写标题 `ENGINE STATUS`，下贯穿一条完整纯黑细线。
  - 核心参数以两列栅格纯文本排列：
    - `MODEL:` `PiPocket-v3.1 (Running)`
    - `LATENCY:` `42ms`
    - `TOKEN USE:` `21,540 / 50k`
  - 底部操作栏为全宽纯红长条按钮：`[ RESTART ENGINE ]`，直角锋利。
- **`02 / KEEP-ALIVE & PROCESS`**：前台服务状态采用方格 Checkbox 与黑白字母标示。
- **`03 / DIAGNOSTIC LOGS`**：黑底反白终端日志块，无圆角，右上角为文字链接 `[ EXPORT_LOG ]`。

### 2. 会话管理界面（Sessions Typographic Index）
- **排版结构**：类似书籍目录与出版物索引，以日期与工作区路径为一级分类。
- **条目形态**：每一行为一个完整的无边框水平栅格单元，左起序号（如 `001`、`002`），中为会话首句（Bold），右为 Token 数量（Mono），点击整行瞬态高亮反转。

### 3. 聊天与执行界面（Chat Swiss Stream）
- **标头结构**：左侧为极简黑体 `新会话 ~/pi agent/default` 与状态标签，右端**严格右对齐复制图标（📋）与三点设置图标（⋮）**。
- **对话结构**：对话流直接置顶无阻挡展开，采用经典剧本/报刊问答格式（Q&A Script Layout）：
  - 用户提问：左侧带加黑小标 `USER 10:42`，文字为清晰段落。
  - 助手回复：左侧带红色小标 `PI 10:42`，随后展开大字号正文。
- **思考链路**：以水平虚线包裹的排印折叠块，标明 `--- REASONING CHAIN (0.8s) ---`，展开后等宽字体缩进 16pt。
- **终端与工具卡**：无卡片阴影，采用实黑全宽控制台（Full-bleed Black Block），顶部白字单行注明 `BASH: git diff`，输出内容零留白紧凑排列。
- **底部输入栏**：直角长方形白色线框，占满屏幕底栏，占位符为 `输入消息，或继续输入命令...`，右侧为锋利的右箭头文本按钮，底部保留 `Enter 发送 · Shift+Enter 换行 · 「/」本地命令零费用，永不发送给模型` 提示行。
- **右侧引擎栏专属 Swiss 展板**：将标志性瑞士排印模块（SWISS ORDER、ACTIVE 红色徽标、GRID 04/12 等）优雅置于右侧引擎栏工作区卡片下方空白处，完美利用空间。

### 4. ★ MCP UI 体系（MCP Swiss Data Matrix）
- **`02 / MCP SERVERS` 核心矩阵**：
  - 彻底采用瑞士标准数据表格（Data Table Grid），列名大写并加下划线：
    `SERVER NAME` | `TRANSPORT` | `EXPOSURE` | `STATUS`
  - 实例行：
    `SERVER-ALPHA` | `STDIO (LOCAL)` | `DIRECT` | `● CONNECTED`
    `SERVER-BETA`  | `HTTP (REMOTE)` | `CODEMODE`| `○ AUTH_PENDING`
- **stdio / HTTP 配置抽屉**：
  - 纯黑细线网格表单，输入框为纯下划线（Underline Only），聚焦时下划线变红（`#E6261F`）。
- **OAuth 设备授权卡片**：
  - 居中巨型黑体显示授权验证码（如 `WDJB-72KP`），字号 `28pt`，带红色双引号标示；下方横排两个直角扁平按钮 `[ COPY CODE ]` 与 `[ LAUNCH BROWSER ]`。
- **对话中的 MCP 调用（`mcp__<server>__<tool>`）**：
  - 呈现为醒目的红黑双线盒框，顶部粗黑体标签：`[MCP] FILESYSTEM :: READ_FILE`，参数用严格等宽表格列出。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Minimalism & Swiss Style（瑞士国际主义排版）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Swiss Style 概念视觉全景](renders/swiss_style_ui_1791340854398.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Swiss Grid Central）
瑞士国际主义排版系统下的四栏矩阵：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Swiss Style 平板横屏四栏全景](renders/swiss_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Data Matrix Hub）
高分辨率平板竖屏下的 MCP 服务器状态与标准数据网格：
![Swiss Style 平板竖屏工作台](renders/swiss_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Editorial Stream）
移动端横屏适配的无圆角高对比排版与工具流：
![Swiss Style 手机横屏执行流](renders/swiss_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/swiss_phone_portrait_chat.png) | 瑞士红黑排印、`[MCP] FILESYSTEM` 等宽表格卡片、极简边框 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/swiss_phone_portrait_mcp_hub.png) | 纯黑 0.75px 线条分割表格、stdio/http 标准标签、无圆角几何 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/swiss_phone_portrait_mcp_drawer.png) | 下划线输入项、瑞士红交互聚焦、锋利纯黑直角动作条 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/swiss_phone_portrait_mcp_oauth.png) | 28pt 巨幅授权字号、极简直角扁平按钮 `[ COPY CODE ]` |


