# 07 · Dimensional Layering（多维视差与三维分层风格）

> **设计风格定义**：源自 2.5D 空间 UI、次时代游戏界面与物理空间视差哲学的多维分层设计语言（Dimensional Layering）。通过**严格的 Z 轴物理标高（Z-Axis Elevation Architecture）**、具有空间色彩散射的环境泛光投影（Colored Ambient Occlusion）、层叠错落的卡片甲板（Layered Card Decks）与 3D 挤压触感按钮，为移动设备赋予如同实体多层电路集成板一般的真实空间纵深。

---

## 一、视觉哲学与排版规则（严格对齐 7.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 07 页（`7.png`）所示规范：
  - **核心动作（Primary Move）**：`depth`（纵深层次）
  - **表面行为（Surface Behavior）**：`overlapping`（层叠重叠）
  - **视觉特征（Visual Signature）**：`z-index`（空间层次）
  - **AI 关键词（AI Keywords）**：`overlapping layers, z axis, soft shadow, foreground focus`
- **[FACT]** 重叠、阴影和模糊能把重点内容轻轻抬起来，卡片系统和弹窗都很吃这一套。层数别贪多，堆到最后只会让页面发灰。
- **[FACT]** 界面采用浅色基底平台（`#F1F4F9`），由底层白色基板、向前抬升的皇室蓝高浮焦点卡（`#2563EB`）、半透明悬浮药丸徽标与右上角圆形立体悬浮按键（`+`）构建起清晰的 3 级 Z 轴台阶。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩与多层高度规范（Z-Axis Elevation Tokens）
- **Level 0（Base Canvas 底板）**：`#0A0E17`（深邃哑光墨黑）
- **Level 1（Recessed Terminal 凹陷层）**：`#0F1626`，内阴影 `inset 0 4px 12px rgba(0,0,0,0.6)`
- **Level 2（Standard Surface 标准悬浮卡）**：`#182234`，高度 `+8dp`，投影 `0 8px 20px -4px rgba(0,0,0,0.5), 0 0 12px rgba(24, 34, 52, 0.4)`
- **Level 3（Hero / Active Task 高浮甲板）**：`#1E2C42`，高度 `+16dp`，环境青色光晕 `0 16px 36px -6px rgba(0, 240, 255, 0.22), 0 0 20px rgba(0, 240, 255, 0.15)`
- **Color Accent Glows（各模块专属环境光）**：
  - AI Reasoning：荧光青色光晕（`#00F0FF`）
  - MCP Backend API：日落琥珀光晕（`#FF8800`）
  - MCP Data Pipeline：海洋翠绿光晕（`#00E5A3`）
  - MCP Authentication：深紫罗兰光晕（`#B537F2`）
  - Primary Action Button：明艳天蓝光晕（`#2979FF`）
- **Border 边框**：`1px solid rgba(255, 255, 255, 0.12)`，顶部高光沿

### 2. 字体与排版
- **主要字体**：Plus Jakarta Sans / Orbitron（小标）/ Noto Sans SC
- **标题排版**：`FontWeight.w700`，字号 `16pt`，带有立体阴影 `0 2px 4px rgba(0,0,0,0.4)`
- **代码字体**：JetBrains Mono，`12pt`，荧光绿反白代码

### 3. 按钮特效与微交互（3D Extrusion & Spatial Push-Down）
- **默认态**：真实的 **3D 实体挤压按键（Extruded 3D Button）** —— 按钮下方自带 `4px` 实体暗部底座（`box-shadow: 0 4px 0 #0D47A1`），模拟物理积木按键。
- **悬停态（Hover）**：浮起 `+2px`，底座厚度拉长至 `6px`，环境光晕范围扩大 30%。
- **按压态（Pressed）**：**物理压槽（Mechanical Depression）** —— 按钮整体向下移动 `4px`（`transform: translateY(4px)`），底座厚度归零（`box-shadow: 0 0 0`），并伴随四周空气挤压光环微动效。
- **交互动作特效**：
  - 卡片拖拽/切换：带有三维视差倾斜角度（3D Tilt Parallax，最大倾角 5°）。
  - MCP 服务器心跳：各服务卡片下方的彩色光晕以 2 秒为周期规律性呼吸扩散。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Spatial Deck）
- **Project Navigator 立体侧轨**：凹陷的暗灰导轨，文件树节点以阶梯式 2.5D 药丸块层叠展示。
- **AI 推理高浮甲板（Top Layer Floating Sheet）**：
  - 悬浮于最高层（Level 3），四周扩散着强烈的赛博青光晕，俯瞰整个界面。
  - 内部展示：结构化分析步骤（Step 1~4），右上角带最小化 3D 浮雕按键。
- **MCP 服务器甲板阵列（Mid-Layer Deck）**：
  - 3 个彩色光晕的小甲板横向排列（Backend API 橙光 / Data Pipeline 绿光 / Authentication 紫光），每个带有实物感凸起的 Config 按钮。
- **终端控制台（Recessed Floor Console）**：
  - 深陷于视口底部的暗舱，荧光绿字符打印 `$ deployment successful`。

### 2. 会话管理界面（Sessions Staggered Stack）
- **立体卡片叠放（Card Stack）**：会话列表仿佛一副展开的 3D 扑克牌堆，上方活跃卡片在下层卡片上投下真实清晰的遮罩投影，上下滑动伴随平滑视差滚轴。

### 3. 聊天与执行界面（Chat Layered Elevation）
- **悬浮对话泡**：
  - 用户消息：浮空高层（Level 3）深蓝立体卡，底部带 3D 实体压痕。
  - 助手消息：平实次层（Level 2），内部代码块进一步向下深凿一层（Level 1 凹槽），形成「卡中有槽，槽中有光」的三维纵深。
- **底部悬浮岛输入舱（Hovering Capsule Island）**：
  - 高度达 `Level 3`，悬浮于聊天流上方，下方投下大范围柔和黑色投影，确保输入区永远漂浮在视网膜最近层。

### 4. ★ MCP UI 体系（MCP Layered Engine Deck）
- **MCP 实体服务器舱组**：
  - 每个 MCP 服务为一个具有物理厚度的实体模块盒（Hardware Module Block），正面为服务名和度量指标（Metrics: 0, Config），边沿带有立体打磨倒角。
- **stdio / HTTP 配置抽屉（Spatial Slide-In Sheet）**：
  - 从屏幕右侧以 `15°` 轴测角度滑入的立体机械抽屉，字段配置框为凹陷的立体导轨，滑块为三维金属圆钮。
- **OAuth 设备认证面板（Extruded Token Plate）**：
  - 居中悬浮一块具有金色环境光的独立金属铭牌，上方以凸起立体字镌刻设备验证码，配备两颗 3D 挤压按钮 `[ Copy Code ]` 与 `[ Launch ]`。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 呈现为高出普通工具卡片 8dp 的「重型悬浮吊舱」，带有高饱和彩色环境底光，破坏性操作带红色警示凸缘。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Dimensional Layering（多维分层与空间立体）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Dimensional Layering 概念视觉全景](renders/dimensional_layering_1791341088132.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Layered Spatial Central）
多重空间高度（Elevation 0dp~24dp）、环境青光弥散四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Dimensional Layering 平板横屏四栏全景](renders/dimensional_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Floating Deck Hub）
高分辨率平板竖屏下的悬浮甲板卡片与空间光影拓扑：
![Dimensional Layering 平板竖屏工作台](renders/dimensional_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Depth Horizon）
移动端横屏适配的三维纵深排版与发光工具卡：
![Dimensional Layering 手机横屏执行流](renders/dimensional_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/dimensional_phone_portrait_chat.png) | 8dp 重型悬浮吊舱、霓虹青色漫反射背光、立体按键交互 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/dimensional_phone_portrait_mcp_hub.png) | 空间层叠卡片甲板、边缘高光倒角、环境微光状态小圆珠 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/dimensional_phone_portrait_mcp_drawer.png) | 空间滑入抽屉、凹陷立体导轨输入框、发光物理保存按钮 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/dimensional_phone_portrait_mcp_oauth.png) | 悬浮金属铭牌质感、凸起立体字验证码、3D 挤压动作按键 |


