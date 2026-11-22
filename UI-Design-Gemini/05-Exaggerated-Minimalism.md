# 05 · Exaggerated Minimalism（夸张极简主义风格）

> **设计风格定义**：源自当代高端艺术馆策展、独立建筑志与高定奢侈品数字界面的夸张极简主义（Exaggerated Minimalism）。通过**极端尺度张力（Extreme Scale Disparity）**——将震撼视网膜的超大巨型版式（72pt~96pt Display Type）与极度微型精密微排印（8pt Micro Captions）并置，配合超过 70% 的无垠负空间留白与近乎无形的栅格边界，创造出极具戏剧性与高级冥想感的沉浸式开发工作台。

---

## 一、视觉哲学与排版规则（严格对齐 5.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 05 页（`5.png`）所示规范：
  - **核心动作（Primary Move）**：`bold minimalism`（加粗极简）
  - **表面行为（Surface Behavior）**：`oversized typography`（超大字体）
  - **视觉特征（Visual Signature）**：`high contrast`（极高对比）
  - **AI 关键词（AI Keywords）**：`oversized typography, extreme whitespace, high contrast, one accent color`
- **[FACT]** 画面看着很空，声音却一点不小。超大字体配极端留白，特别适合时尚、建筑和作品集，复杂表单就别硬套了。
- **[FACT]** 界面采用纯白极端留白空间，以超大尺度的字母与大标题（如 `A.`）统治视觉焦点，搭配纯黑文字与且仅有一颗亮丽的单色点缀（`#E11D48` 玫红点标）。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Bone White & Sculptural Charcoal Palette）
- **Canvas 背景**：`#F5F4F0`（骨瓷暖白，沉静而富有纸张质感）
- **文字主色（Monumental Black）**：`#111111`（深雕炭黑，高黑度雕塑感）
- **文字次色（Micro Charcoal）**：`#777777`（石墨浅灰）
- **超细辅色（Ghost Accent）**：`#3B5BFD`（单一点缀的静谧克莱因蓝，仅用于光标与焦点）
- **Container 边框**：`none` 或 `0.5px solid rgba(0,0,0,0.08)`（幽灵线）
- **Shadow 投影**：`none`（完全零阴影）

### 2. 字体与排版
- **巨型雕塑字体**：Editorial New / Syne / Neue Montreal Bold
  - 核心状态/巨型百分比：字号 `72pt~96pt`，行高 `0.95`，字间距紧绷 `letterSpacing: -2.5px`
- **中层标题**：`FontWeight.w700`，字号 `24pt`，大写字母
- **微距精密文字（Micro Typography）**：PP Neue Machina / SF Pro Text
  - 说明与元数据：字号 `8.5pt~9.5pt`，字间距疏展 `letterSpacing: 1.8px`，全大写
- **微距代码**：Berkeley Mono / JetBrains Mono Thin，`10.5pt`，行高 `1.7`

### 3. 按钮特效与微交互（Whisper Dilation & Ghost Trace）
- **默认态**：无底色，仅以文字或纤细的一字横线作为承载，极其克制。
- **悬停态（Hover）**：文字产生 **字距呼吸膨胀（Letter-Spacing Dilation）** —— 字距从 `1.5px` 平滑延展至 `3.0px`（过渡时间 `300ms` `Curves.easeOutCubic`），下方出现一条 `0.8px` 极度轻巧的黑色底线渐显。
- **按压态（Pressed）**：文字透明度从 `1.0` 轻微暗淡至 `0.35`，松开后如薄雾散开般无痕复原。
- **交互动作特效**：
  - 启停操作：点击伴随巨型状态词汇（如 `RUNNING` -> `STOPPED`）的平滑淡入切字（Cross-fade Typography morphing）。
  - 进度变化：巨大的 `88%` 数字采用流体数字滚轮逐帧滑动。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Monumental Canvas）
- **巨型主视觉区（Top 60% 视口）**：
  - 震撼的超大数字 `88%` 占据核心视线，下方是一行极小的大写标签 `CURRENT PROGRESS`。
  - 紧接着是巨大的单行大写状态词 `IDLE` 或 `RUNNING`，下方标有 `AGENT STATUS`。
- **微距参数阵列（Bottom 40% 视口）**：
  - 无卡片边框，三列轻盈排列：
    - `08:23:14` 时间戳微标
    - `LATENCY: 18ms`
    - `TOKEN REMAINING: 42,800`
- **悬浮幽灵控制键**：屏幕底部仅有一个极简药丸形纯黑轮廓微型胶囊 `[ RESTART ]`。

### 2. 会话管理界面（Sessions Spatial Gallery）
- **画廊式稀疏排版**：如同艺术馆展签，每个会话占据宽绰纵向空间。
- **大号任务编号**：左侧为极大的超细灰体数字 `01`, `02`，右侧并排单行会话核心目标，点击产生极轻微的字距张开动效。

### 3. 聊天与执行界面（Chat Pure Typography Flow）
- **无气泡纯字流**：去除了所有用户与助手气泡轮廓，直接由字号与缩进界定对话层次：
  - 核心决策呈现为 22pt 的重磅语句。
  - 推理思考过程（LLM Reasoning）折叠为微小的单行标签 `+ 12 STEPS IN SILENCE (0.6s)`，展开后为极其工整的浅灰微字代码瀑布。
- **底部极简输入底座**：
  - 仅由一条贯穿屏幕底端的 `0.5px` 极细横线构成，输入光标为一根静止的蓝色细线，没有庞杂的按钮堆叠。

### 4. ★ MCP UI 体系（MCP Whisper Matrix）
- **MCP 服务器列表（Invisible Table）**：
  - 完全由纯粹的对齐与留白构成表格，列间距极大：
    `Server Name`               `Status`     `Latency`
    `AWS-US-EAST-1`             `Active`     `12ms`
    `GOOGLE-CLOUD-WEST-1`       `Active`     `24ms`
    `LOCAL-HOST-STDIO`          `Inactive`   `—`
- **stdio / HTTP 配置视图**：
  - 全屏沉浸式极简问答排版，类似表单诗歌（Typeform-style poetry）：每一次聚焦只高亮当前行，其余全部淡化为 20% 透明度。
- **OAuth 设备认证流**：
  - 正中是震撼的超大字符验证码（如 `72KP`），字号达 `64pt`，在极度安静的白底上具有无与伦比的视觉聚焦力。
- **聊天中 MCP 专属工具调用**：
  - 标识为极度精巧的微小等宽角标 `[mcp::filesystem]`，执行代码折叠在单层微弱灰色底块之中，克制且纯净。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Exaggerated Minimalism（夸张极简与巨幅排印）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Exaggerated Minimalism 概念视觉全景](renders/exaggerated_minimalism_1791340994657.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Monolithic Typography Central）
极限字号比例悬殊、超大空白率四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Exaggerated Minimalism 平板横屏四栏全景](renders/exaggerated_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Pure Typographic Hub）
高分辨率平板竖屏下的超大字阶与极度安静的空白美学：
![Exaggerated Minimalism 平板竖屏工作台](renders/exaggerated_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Clean Horizon）
移动端横屏适配的黑白纯粹排印与微型字阶工具流：
![Exaggerated Minimalism 手机横屏执行流](renders/exaggerated_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/exaggerated_phone_portrait_chat.png) | 72pt 巨幅数字与 9pt 微型标签对比、单层微灰调用块 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/exaggerated_phone_portrait_mcp_hub.png) | 纯排印状态列表、大留白诗意分割、极简黑白开关 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/exaggerated_phone_portrait_mcp_drawer.png) | 单行极度克制下划线输入、零干扰全屏沉浸焦点 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/exaggerated_phone_portrait_mcp_oauth.png) | 巨幅震撼授权码、极细等宽复制指示、纯白背景聚焦 |


