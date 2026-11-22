# 08 · Soft UI Evolution（新拟态进化版与柔和触感微拟物风格）

> **设计风格定义**：源自新拟态（Neumorphism）的现代无障碍进化版本（Soft UI Evolution）。克服了第一代新拟态对比度过低、边框难以辨识的缺陷，通过**双向光学软阴影（Dual-Light Soft Volumetrics）**、**微凸起卡片（Convex Surfaces）** 与 **深凹槽插槽（Concave Wells）** 的精妙配合，辅以高对比深色排印与温润粉彩色调，打造出如同高级哑光塑胶与精密硅胶般温暖亲和的触觉界面。

---

## 一、视觉哲学与排版规则（严格对齐 8.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 08 页（`8.png`）所示规范：
  - **核心动作（Primary Move）**：`evolved soft ui`（进化版柔和 UI）
  - **表面行为（Surface Behavior）**：`better contrast`（优化对比度）
  - **视觉特征（Visual Signature）**：`modern aesthetics`（现代美学）
  - **AI 关键词（AI Keywords）**：`soft depth, better contrast, clear focus state, subtle shadow`
- **[FACT]** 它保留了软阴影和温和触感，也把早期新拟态的低对比问题补上了。健康、生活方式和轻量 SaaS 很合适，按钮与焦点态仍要看得清。
- **[FACT]** 界面采用粉彩填充的挤压枕垫卡片（粉蓝 `#DCE8F8`、桃粉 `#FCE4E6`、薄荷 `#D8F3DC`、粉紫 `#DDE2F5`），搭配实体触感滑块、高对比度文字与清晰明确的焦点边框。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩与双光照规范（Soft Light Volumetric Tokens）
- **Unibody 哑光基底**：`#EDF1F7`（冷感柔和乳胶灰）
- **左上高光光源（Specular Key Light）**：`-8px -8px 16px rgba(255, 255, 255, 0.95)`
- **右下阴影光源（Ambient Fill Shadow）**：`8px 8px 18px rgba(166, 178, 195, 0.45)`
- **Convex Card 凸起参数**：
  `box-shadow: -6px -6px 14px #FFFFFF, 6px 6px 14px rgba(166, 178, 195, 0.35)`
- **Concave Well 凹陷参数（输入框/终端底槽）**：
  `box-shadow: inset -4px -4px 8px #FFFFFF, inset 4px 4px 8px rgba(166, 178, 195, 0.40)`
- **边缘微光线（Micro-Border）**：`1px solid rgba(255, 255, 255, 0.65)`
- **高对比色彩点缀**：
  - 核心操作（Run / Active）：`#8B5CF6`（柔和电光紫）
  - 连通性指示（Online）：`#10B981`（晶莹薄荷绿）
  - 终端底板：`#181E29`（沉降式暗炭蓝黑色微凹深舱）
- **主文字颜色**：`#1E293B`（深石板墨灰，对比度 > 7:1 符合 AAA 级）

### 2. 字体与排版
- **界面字体**：Plus Jakarta Sans / SF Pro Text / Noto Sans SC
- **标题排版**：`FontWeight.w700`，字号 `15pt`，柔和圆润笔触
- **代码字体**：JetBrains Mono，`11.5pt`，高对比彩色荧光语法高亮

### 3. 按钮特效与微交互（Concave-Convex Morphing）
- **默认态**：柔和隆起气泡状凸键（Convex Pill），圆角 `14dp`，指腹触感圆润。
- **悬停态（Hover）**：外发光双向投影微扩展 `+2px`，带来微弱的向外浮跃感。
- **按压态（Pressed / Inset Snap）**：**凸凹形变切换（Convex-to-Concave Flip）** —— 外投影瞬间消除，直接转换为深陷内凹阴影 `box-shadow: inset 4px 4px 8px rgba(166, 178, 195, 0.45), inset -4px -4px 8px #FFFFFF`，如同按压实体硅胶遥控器。
- **交互动作特效**：
  - 开关切换：圆形软球滑块在深凹跑道内平滑滚动，带有一端下沉另一端翘起的微跷跷板形变。
  - 进度条（Progress Well）：深凹跑道内缓慢注入亮紫色流动凝胶。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Soft Dashboard）
- **顶部一体成型 Logo 条**：由基底平滑隆起的柔和横梁，中央嵌入渐变紫 π 标志与微凹通知小铃铛。
- **AI Agent 推理指示梁（Soft Status Bar）**：
  - 隆起的圆角白条，左侧内嵌微凹小圆球状态指示，中间展示 `AI Agent: Analyzing Code (thinking...)`，底部开凿有一条微凹浅槽，注入薄荷绿流动进度条。
- **内凹代码搜索舱（Concave Search Well）**：
  - 向材质内部深陷 6dp 的长椭圆插槽，带放大镜凹陷图标。
- **沉陷式终端暗舱（Sunken Console Well）**：
  - 整个代码执行框深陷于基底之中，圆角 `18dp`，内壁带有细腻的折射暗影，内部黑底上闪烁等宽代码。
- **底部软键三联排**：`[ Analyze ]`（柔紫凸键）、`[ Run ]`（薄荷绿凸键）、`[ Deploy ]`（基底同色白凸键）。

### 2. 会话管理界面（Sessions Soft Deck）
- **温润卡片列表**：每一条会话为一个柔和隆起的大圆角矩形，点击瞬间转为内凹下沉态（Inset Feedback），滑动阻尼如温润玉石。

### 3. 聊天与执行界面（Chat Soft Stream）
- **对话结构**：
  - 用户消息气泡：隆起的暖紫小枕头（`box-shadow` 双向柔光），带圆滑弧角。
  - 助手消息气泡：一体成型的大面积微隆白板，思考链路折叠栏为一个可按压下沉的长条软胶囊。
- **底部输入底座**：
  - 整个 Composer 为一块横贯底部的深凹椭圆底槽，内部托起一枚圆形柔和凸起的紫色发送按键。

### 4. ★ MCP UI 体系（MCP Soft Hub）
- **MCP 服务器列表（Soft Server Tiles）**：
  - 卡片由基底整体隆起 `6dp`，左侧为凹陷小方框内嵌服务图标（`stdio` / `http`），中为服务名与鲜明的绿色在线状态珠，右侧为内凹箭头 `[ > ]`。
  - 底部配有一键添加凸键 `[ + Add Server ]`，按压产生极佳的实体下压反馈。
- **stdio / HTTP 配置抽屉（Soft Form Sheet）**：
  - 抽屉内所有输入字段均为内凹插槽（Concave Wells），参数标签为浅浮雕文字，保存键为高凸起的紫罗兰色实体软胶囊。
- **OAuth 设备认证卡片**：
  - 正中开辟一个向内深凹的密码舱，内部清晰浮现大号黑色验证码，两枚横排凸键 `[ Copy Code ]` 与 `[ Browser ]`。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 呈现为具有双重柔和圆角的独立外凸模块，参数表格呈微凹格子阵列，破坏性写操作带有温和的暖珊瑚红边缘微光。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Soft UI Evolution（新拟态进化与柔和触感）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Soft UI Evolution 概念视觉全景](renders/soft_ui_evolution_1791341148483.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Neumorphic Four-Panes Central）
双向投影凸凹雕刻、温润物理触感四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Soft UI Evolution 平板横屏四栏全景](renders/softui_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Soft Clay Hub）
高分辨率平板竖屏下的柔光凸起卡片与内凹插槽网格：
![Soft UI Evolution 平板竖屏工作台](renders/softui_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Tactile Horizon）
移动端横屏适配的拟真物理按压质感与执行流：
![Soft UI Evolution 手机横屏执行流](renders/softui_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/softui_phone_portrait_chat.png) | 隆起凸起卡片、内凹思维链插槽、物理凹陷输入条与软胶囊按键 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/softui_phone_portrait_mcp_hub.png) | 6dp 基底隆起软卡、微凸 stdio/http 标签、实体下压反馈开关 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/softui_phone_portrait_mcp_drawer.png) | 内凹字段插槽 (Concave Wells)、浅浮雕参数文字、紫罗兰高凸按键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/softui_phone_portrait_mcp_oauth.png) | 向内深凹密码舱、双排外凸触感物理键、柔和光影阴影 |


