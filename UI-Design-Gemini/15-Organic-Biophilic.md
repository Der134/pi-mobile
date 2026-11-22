# 15 · Organic Biophilic（有机亲自然与生命律动风格）

> **设计风格定义**：源自亲自然设计哲学（Biophilic Design）与自然界生命流体形态的有机设计语言。打破工业软件棱角分明的直线与生硬几何网格，引入**自然流体曲率（Pebble & Fluid Curves）**、**大地土壤与苔藓色盘（Moss & Terracotta Earth Tones）**、等高线地形图纹理（Topographic Contours）以及呼吸式微动效，将冰冷的代码构造与 Agent 协作重塑为生机盎然的数字生态雨林。

---

## 一、视觉哲学与排版规则（严格对齐 28.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 28 页（`28.png`）所示规范：
  - **核心动作（Primary Move）**：`organic biophilic`（有机亲自然形态）
  - **表面行为（Surface Behavior）**：`natural forms`（自然界流体曲面）
  - **视觉特征（Visual Signature）**：`nature-inspired`（大自然灵感材质）
  - **AI 关键词（AI Keywords）**：`biophilic design, nature-inspired, organic shapes, calming earth tones`
- **[FACT]** 将自然形态、有机质感与大地色盘融入数字空间。令人宁静、沉稳且具有人性温存。非常适合健康、可持续性、心流专注型产品。
- **[FACT]** 界面采用温润亚麻浅砂色底座（`#FAF7F0`），搭配深邃苍苔墨绿（`#283618`）、草木鼠尾草绿（`#606C38`）与温润大地陶土色（`#DDA15E`），卡片圆角采用鹅卵石非对称连续曲率（`28px 14px 26px 18px`）。
- **[INFERENCE]** 在 PiPocket 中，Organic Biophilic 创造了极度解压、平和且专注的编码心流体验，特别适合在深夜沉浸式构建复杂软件架构。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Warm Linen & Botanical Earth Palette from 28.png）
- **Linen Sand Canvas 底座**：`#FAF7F0`（天然亚麻浅砂暖底）
- **Pane 面板基底**：`#F2EEE4`（暖石浅米灰）
- **Forest Moss 主色卡片**：`#283618`（深林苍苔深墨绿）
- **Botanical Sage 强调色**：`#606C38`（草木鼠尾草绿）
- **Warm Clay 陶土强调色**：`#DDA15E`（温润大地陶土色）
- **Subtle Leaf 淡绿药丸**：`#E9EDC9`（初生嫩叶浅黄绿）
- **有机鹅卵石圆角**：`28px 14px 26px 18px`（双轴非对称鹅卵石曲率）
- **按钮有机圆角**：`20px 10px 18px 12px`
- **边框规范**：`1px solid #E5E0D5`，次级边框 `1px solid #D6D0C2`
- **主文字颜色**：`#283618`（深苔绿墨字）与 `#606C38`（次级植物绿）
- **柔和有机投影**：`0 8px 24px rgba(40, 54, 24, 0.06)`（如同晨曦穿过树冠落下的柔影）

### 2. 字体与排版
- **自然有机字体**：Recraft Sans / Outfit / Noto Sans SC
- **标题排版**：`FontWeight.w600`，字号 `16pt`，带有自然圆滑的笔触倒角
- **代码字体**：JetBrains Mono / Cascadia Code，`12pt`，采用柔和的自然森系高亮（竹青、木黄、枫叶红）

### 3. 按钮特效与微交互（Fluid Droplet Ripple & Chlorophyll Breath）
- **默认态**：鹅卵石状有机胶囊按键，表面带有极其细微的漫射水光泽。
- **悬停态（Hover）**：按键轮廓产生 **果冻流体微形变（Jelly Fluid Morph）**，四周泛起淡绿色叶绿素光芒。
- **按压态（Pressed）**：以触按点为中心漾开一圈真实的 **水滴涟漪（Water Droplet Ripple）**，同时卡片轻柔回弹（Spring Damping `Curves.elasticOut`）。
- **交互动作特效**：
  - 思考状态：呈现为一株自下而上缓缓抽芽生长的光流藤蔓（Growing Sapling Indicator）。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Biophilic Ecosystem Deck）
- **顶部生态天际线**：
  - 展现场景微气候指数：当前节点健康度如同林间光照，引擎运行状态标注为 `● Eco-System Thriving`。
- **核心生长母岩（Central Pebble Hero）**：
  - 一块巨大的鹅卵石状主控卡，内部脉动着柔和的苔藓绿呼吸光辉，启停键宛如一枚光滑的溪石按钮。
- **MCP 生态共生节点（Symbiotic MCP Pods）**：
  - 每一个 MCP 服务器呈现为一个生长在主枝干上的叶状节点（Leaf Node），陶土红色的本地 stdio 节点与水青色的远程 HTTP 节点错落悬挂。
- **林下终端（Understory Console）**：
  - 墨绿色石质底座，代码以青竹色荧光柔和打印，消除生硬的黑客戾气。

### 2. 会话管理界面（Sessions Branching Grove）
- **树木年轮与枝杈视图**：会话列表仿佛一棵古树的横截年轮或枝蔓，活跃分支生长向上，枯萎已归档会话如落叶静卧于底部。

### 3. 聊天与执行界面（Chat Living Flow）
- **对话水流**：
  - 用户气泡：温润的陶土红小溪石（`#C86D51`）。
  - 助手气泡：深林苔藓绿的大鹅卵石（`#212B22`），边缘带有流畅的非对称曲线。
  - 思考链路：如同植物光合作用脉络，叶脉内部流动着绿色的思考养分光粒子。
- **底部输入底槽（Riverbed Composer）**：
  - 底部如同静谧河床，水滴状圆形发送键在轻触时触发清脆的雨滴落水微音效。

### 4. ★ MCP UI 体系（MCP Living Canopy）
- **MCP 根系网络图谱（Rhizome Network Map）**：
  - 将所有 MCP 服务器形象化为地下根系共生菌丝（Mycorrhizal Network），清晰展现数据在各个服务器间的流转养分。
- **stdio / HTTP 配置抽屉**：
  - 展开为富有质感的有机竹简式滑块卡片，字段滑块为木纹质感小圆珠。
- **OAuth 设备认证面板**：
  - 呈现为刻在天然玉石板上的发光契约纹样，设备码如天然晶石荧光。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 带有天然叶脉徽记 `[ORGANIC BRIDGE // MCP]`，破坏性操作以秋叶枯黄色警戒带温和标出。

---

## 四、界面结构布局图解（Visual Layout Schema）

```text
╭────────────────────────────────────────────────────────────────────────╮
│  🌱 PiPocket Living Core               [Eco-System: Thriving]  (⚙) (🔔)│
╰────────────────────────────────────────────────────────────────────────╯
╭────────────────────────────────────────────────────────────────────────╮
│ ╭────────────────────────────────────────────────────────────────────╮ │
│ │  🌿 CENTRAL ENGINE ROOT (PEBBLE CORE)                              │ │
│ │  Status: Rooted & Active (Node 26.4.0)       [ ● RUNNING 02h:14m ] │ │
│ │  Memory: 124MB Absorbed      Tokens: 18.4K (Photosynthesis Rate)   │ │
│ │                                                                    │ │
│ │  ╭─────────────────────╮      ╭─────────────────────────────────╮  │ │
│ │  │ [ STOP ROOT CYCLE ] │      │ [ REGENERATE SAPLING (RESTART) ]│  │ │
│ │  ╰─────────────────────╯      ╰─────────────────────────────────╯  │ │
│ ╰────────────────────────────────────────────────────────────────────╯ │
│                                                                        │
│ ╭─── SYMBIOTIC MCP LEAVES ───────────────────────────────────────────╮ │
│ │ 🍃 mcp-local-fs      [stdio / clay]  Active Leaf  (12 tools green) │ │
│ │ 💧 mcp-remote-cloud  [http  / water] Connected    (OAuth Verified) │ │
│ ╰────────────────────────────────────────────────────────────────────╯ │
│                                                                        │
│ ╭─── UNDERSTORY CONSOLE (LIVING EXECUTION STREAM) ───────────────────╮ │
│ │ > analyzing leaf branches in /lib/core                             │ │
│ │ > sprouting patch for mcp_handler.dart                             │ │
│ │ > branch test: 24/24 blossoms blooming (PASS)                      │ │
│ ╰────────────────────────────────────────────────────────────────────╯ │
│                                                                        │
│ ╭─── RIVERBED COMPOSER ──────────────────────────────────────────────╮ │
│ │ [ 📎 Leaf Attachment ]  Ask the forest agent...          [ 💧 SEND ]│ │
╰─┴────────────────────────────────────────────────────────────────────┴─╯
```

---

## 五、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Organic Biophilic（亲自然有机流动）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Living Forest Four-Panes Central）
有机鹅卵石圆角、苔藓绿与黏土暖陶色调、生命力自然流淌四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Organic Biophilic 平板横屏四栏全景](renders/organic_tablet_wide_4pane.png)

### 2. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Pebble Garden Hub）
高分辨率平板竖屏下的亲自然有机容器卡片与植物藤蔓共生拓扑：
![Organic Biophilic 平板竖屏工作台](renders/organic_tablet_portrait.png)

### 3. 手机横屏操作流（Phone Landscape 792×360 - River Stream Horizon）
移动端横屏适配的自然河床对话流与共生叶片工具卡：
![Organic Biophilic 手机横屏执行流](renders/organic_phone_landscape.png)

### 4. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/organic_phone_portrait_chat.png) | 鹅卵石自然不规则圆角 (28px 14px 26px 18px)、苔藓绿生机高亮、柔和触感 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/organic_phone_portrait_mcp_hub.png) | 共生叶片式服务器卡片、雨露天蓝色/陶土色协议标签、植物萌芽状态 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/organic_phone_portrait_mcp_drawer.png) | 柔和砂岩底板、圆润木质纹理感输入槽、水滴状自然保存按键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/organic_phone_portrait_mcp_oauth.png) | 绿意生态授权晶石、柔和无棱角验证码展示、自然水流动画按键 |

