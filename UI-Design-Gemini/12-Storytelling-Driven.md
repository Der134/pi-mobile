# 12 · Storytelling-Driven（叙事驱动与对话编年史风格）

> **设计风格定义**：将枯燥冰冷的开发过程转化为史诗般探索任务（Developer Quest & Narrative Chronicle）的叙事驱动设计语言。摒弃机械冰冷的监控仪表，以**宏大编年章节（Chapters & Milestones）**为骨架，通过发光的叙事脊椎（Glowing Narrative Spine）、羊皮纸手稿风格质感卡片（Aged Parchment Cards）、典雅衬线标题（Literary Serif）与金羽毛印记，将每一次代码重构与 MCP 探索塑造成一段引人入胜的编程冒险。

---

## 一、视觉哲学与排版规则（严格对齐 17.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 17 页（`17.png`）所示规范：
  - **核心动作（Primary Move）**：`storytelling-driven`（叙事驱动探索）
  - **表面行为（Surface Behavior）**：`narrative flow`（叙事心流连贯）
  - **视觉特征（Visual Signature）**：`visual journey`（视觉旅程渐进）
  - **AI 关键词（AI Keywords）**：`narrative layout, sequential progression, story-driven, immersive pacing`
- **[FACT]** 引导用户穿行于一个完整的叙事弧线之中。每一个章节都是故事的递进阶段，随着页面滚动不断构筑背景认知与沉浸感。
- **[FACT]** 界面采用优雅的暖米亚麻色背景（`#FAF7F2`），搭配温润陶土橙品牌旅程强调色（Warm Terracotta `#C05621`）与经典衬线字形（Georgia），通过章节序列指示器（`Step 1 -> Step 2 -> Step 3`）构筑有序推进的代码探索历程。
- **[INFERENCE]** 在 PiPocket 中，Storytelling-Driven 能极大缓解长链路自主 Agent（自主规划、多次调用工具、连续失败自愈）带给用户的未知等待焦虑，以清晰的故事章节让用户随时掌握剧情走向。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Warm Editorial & Terracotta Journey Palette from 17.png）
- **Editorial Canvas 底座**：`#FAF7F2`（典雅暖米纸本色）
- **Story Card 卡片底色**：`#FFFFFF`（纯净手稿卡片）
- **Chapter Card 次级底色**：`#F7F2E9`（浅米色章节过渡舱）
- **Warm Terracotta 强调色**：`#C05621`（温润陶土橙，故事旅程主色）
- **章节边框规范**：`1px solid #E8E2D8`，次级边框 `1px solid #DCD5C9`
- **主文字颜色**：`#2A2521`（古典墨黑，阅读体验温润）与 `#7C7267`（章节叙事次级灰）
- **卡片柔和投影**：`0 4px 16px rgba(42, 37, 33, 0.05)`（纸质书本轻盈浮雕感）
- **Spine 光轴连线**：`2px solid rgba(245, 158, 11, 0.45)`，带柔和径向晕光
- **文字主色（手稿区）**：`#29231E`（沉金古黑）
- **文字主色（暗底区）**：`#EDE4D8`（象牙羊皮白）
- **MCP Bridge 符文绿**：`#10B981`（自然翡翠魔石绿）

### 2. 字体与排版
- **篇章衬线字体**：Newsreader / Cinzel / Noto Serif SC
  - 章节大标题：`FontWeight.w700`，字号 `20pt`，斜体衬线带有首字下沉或复古花体大写
- **正文叙事字体**：Lora / EB Garamond / Noto Serif SC，`13.5pt`，行间距舒适宽松 `1.7`
- **代码与参数**：Courier Prime / Berkeley Mono，`11.5pt`，如同打字机在手稿上的压印效果

### 3. 按钮特效与微交互（Quill Ink Drop & Milestone Luminescence）
- **默认态**：羊皮纸印章或深金镶边卡扣，带有金色羽毛图标（✦）。
- **悬停态（Hover）**：金色节点发光度增强，叙事主轴上的光流像墨水灌注般向下流淌。
- **按压态（Pressed）**：触击点泛开如同 **金色墨水在纸张上的微晕染（Golden Ink Spread）**，伴随羊皮纸微幅沉降回弹。
- **交互动作特效**：
  - 章节达成：当前节点金光爆发，由圆环转为实心印章，并解锁通往下一章节的羊皮纸展开动画（Scroll Unfold）。

---

## 三、各界面排版与要素规格

### 1. 引擎与任务总览界面（Story Map & Quest Log）
- **顶部金羽徽章（Quill Crest）**：中央展示优雅的金羽毛图标 `PiPocket AI // AI Coding Agent`。
- **左侧历程探图（Story Map Timeline）**：
  - 发光的金色主轴纵贯而下，串联 5 个发光航标珠（Chapter 01 至 Chapter 05）。
  - 已完成章节标注绿色勾选印章 `Completed`，当前章节 `Chapter 03: Generating Patch` 闪耀金色动态光环，并标明完成度 `60%`。
- **右侧章节卷轴（Chapter Log Scroll）**：
  - 展开为泛黄羊皮纸古卷，顶部为古典手写花体字章节标题，下方清晰罗列当前时间线动作（Analyze context -> Draft patch -> Validating）。
- **底部行动控制台**：
  - 三枚精美手稿印章按钮：`[ Refine Patch ]`、`[ Approve & Apply ]`（高亮金边）、`[ View Diff ]`。

### 2. 会话管理界面（Annals of Projects 编年史册）
- **装订典籍列表**：每个项目会话呈现为一本精装编年史册封面，封面烫印项目名、启动日期与总历程耗时，点击如同翻开一本传奇手稿。

### 3. 聊天与执行界面（Narrative Dialogue Chronicle）
- **对话结构**：
  - 去除现代冷冰气泡，改为对话体书信排列：
  - 助手发言以复古书卷框包裹，开头为典雅问候与任务阐述。
  - 推理步骤（Thinking Steps）以羊皮纸上的手绘齿轮小徽标标记，展开为整齐的打字机字体代码块。
- **底部羊皮纸输入台（Scriptorium Composer）**：
  - 仿古信笺输入条，占位提示符为古典斜体 `What quest shall we embark upon?`，右端为金色羽毛笔发射印章。

### 4. ★ MCP UI 体系（MCP Magical Leyline Bridge）
- **MCP 探险桥梁面板（Leyline Bridge Deck）**：
  - 将各个 MCP 服务器具象化为连接外部世界的「魔法地脉枢纽（Leyline Gateways）」。
  - 状态指示：底部常驻翡翠绿魔石徽章 `⚡ MCP Bridge: Connected (Node-47)`，轻触展开全量连接器地脉网络。
- **stdio / HTTP 配置卷轴**：
  - 呈现为一张古老羊皮纸契约（Parchment Treaty），配置项为羊皮纸上的条文条款，保存配置即为「签署契约（Sign Contract）」。
- **OAuth 设备认证印章**：
  - 巨型金色火漆印章式样，正中呈现清晰设备验证码，并配有一枚烫金按钮「前往远方浏览器完成契约认证」。
- **聊天中 MCP 专属工具调用**：
  - 标记为带金色星芒的外部卷轴（External Scroll），显示 `[ Leyline Tool: Filesystem ]`，象征调用外部神器完成特定使命。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Storytelling-Driven（叙事驱动与冒险纪事）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Storytelling-Driven 概念视觉全景](renders/storytelling_ui_1791341641103.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Adventure Chronicle Four-Panes Central）
羊皮纸复古质感、章节史诗推进感、魔石光芒四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Storytelling-Driven 平板横屏四栏全景](renders/story_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Leyline Gateway Hub）
高分辨率平板竖屏下的羊皮纸契约卡片与魔法地脉连接拓扑：
![Storytelling-Driven 平板竖屏工作台](renders/story_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Epic Horizon）
移动端横屏适配的纪传体问答流与羊皮纸神器工具卡：
![Storytelling-Driven 手机横屏执行流](renders/story_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/story_phone_portrait_chat.png) | 羊皮纸契约卡片、金色羽毛笔标头、翡翠绿魔石调用完成徽记 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/story_phone_portrait_mcp_hub.png) | 魔法地脉枢纽 (Leyline Gateway)、复古羊皮卷轴底色、古代印章开关 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/story_phone_portrait_mcp_drawer.png) | 羊皮纸契约条文式配置、手写体风格下划线、"签署契约"烫金按钮 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/story_phone_portrait_mcp_oauth.png) | 金色火漆印章质感、史诗大号验证码、复古古典按键交互 |


