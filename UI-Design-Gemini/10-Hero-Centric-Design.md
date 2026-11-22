# 10 · Hero-Centric Design（超级主角中心化与智核引力场风格）

> **设计风格定义**：以**超级核心视觉主体（Hero Core Centerpiece）**为绝对引力重心的科幻交互设计语言。屏幕正中央傲然挺立一枚代表 Coding Agent 生命体意识的动态等离子体光子反应堆（Luminous Intelligent Core Orb），界面的所有次级功能、MCP 卫星服务、实时思维链与代码流全部如环形卫星轨道（Orbital HUD Panels）一般向心环绕或对称辐射，构建出极具震撼力与掌控感的未来领航员座舱。

---

## 一、视觉哲学与排版规则（严格对齐 10.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 10 页（`10.png`）所示规范：
  - **核心动作（Primary Move）**：`hero-centric`（主角中心化）
  - **表面行为（Surface Behavior）**：`commanding focus`（统辖焦点）
  - **视觉特征（Visual Signature）**：`strong centerpiece`（强势核心主体）
  - **AI 关键词（AI Keywords）**：`commanding hero, single focal point, generous negative space, intentional hierarchy`
  - **用户改进特化**：**每一页的英雄区均强制使用流动高科技渐变色（High-Tech Gradient Hero Across All Pages）**，以深邃星空墨蓝向皇室电光蓝流淌（`#0F172A` $\to$ `#1E3A8A` $\to$ `#2563EB`），搭配高科技准星微光边框与高能珊瑚橙 CTA 动作键。
- **[FACT]** 顶部区块用巨大的主角模块（Hero Block）统摄整个屏幕，下方所有组件均为其提供支撑。适用于核心价值主张可以用一句话概括、或某一项主要操作压倒其他所有操作权重的场景。
- **[FACT]** 布局采用极其宽绰的留白（Generative Negative Space）与严谨层级：顶部超大高科技渐变主角卡片，搭配高对比度珊瑚橙 CTA 动作键（`#FF5722`），下方排布两组均衡支撑卡片，形成绝对清晰的视觉漏斗。
- **[INFERENCE]** 在 PiPocket 中，Hero-Centric 将「核心引擎状态与一键连接」作为统领全局的 Hero Centerpiece，极速聚焦开发者视线。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Commanding Hero & High-Contrast CTA Tokens）
- **Crisp Canvas 基底**：`#F8FAFC`（纯净明亮浅冷灰底板）
- **Commanding Hero Card**：`linear-gradient(135deg, #0F172A 0%, #1E3A8A 50%, #2563EB 100%)`（深海星空流动高科技渐变）
- **Hero Border 微光边**：`1px solid rgba(255, 255, 255, 0.18)` 伴随 `0 0 16px rgba(0, 242, 254, 0.3)`
- **High-Contrast CTA 按钮**：`#FF5722`（高对比珊瑚橙能量按键）
- **CTA 文字与高光**：`#FFFFFF`（纯白粗体，字号 14pt）
- **Secondary Card 背景**：`#FFFFFF`（纯白承托卡片）
- **次级强调色**：`#2563EB`（电光宝蓝）
- **边框规范**：`1px solid #E2E8F0`，次级边框 `1px solid #CBD5E1`
- **主文字颜色**：`#0F172A`（深邃板岩黑）与 `#64748B`（优雅次级灰）
- **阴影规范**：`0 10px 25px -5px rgba(37, 99, 235, 0.18)`（蓝调统辖投影）

### 2. 字体与排版
- **航天仪表字体**：Orbitron / Michroma / Plus Jakarta Sans
- **标题排版**：`FontWeight.w700`，字号 `15pt`，字间距 `1.2px`，全大写
- **代码字体**：Fira Code / JetBrains Mono，`12pt`，荧光语法色

### 3. 按钮特效与微交互（Plasma Burst & Core Resonance）
- **默认态**：发光能量胶囊键，内嵌青蓝等离子流体渐变，周围环绕一圈微弱能量力场。
- **悬停态（Hover）**：中心主角智核（Hero Orb）旋转速度加快 `200%`，按钮同时向外产生 **径向能量膨胀（Radiant Dilation）**，光晕扩大至 `32px`。
- **按压态（Pressed）**：触击瞬间产生由按钮直达中央智核的光子连线回流（Photon Snapback），智核猛烈缩放一次（Pulsar Beat `scale(1.08)`），随后伴随强大的触觉共振。
- **交互动作特效**：
  - 启动引擎：中央反应堆从暗淡休眠态旋转亮起，向外射出 3 条激光环轨激活四周的 MCP 卫星舱。

---

## 三、各界面排版与要素规格

### 1. 引擎与中枢界面（Engine Hero Command Deck）
- **顶部极简状态环（Top HUD Bar）**：
  - 左侧 PiPocket 晶体徽章，中间集成全向搜索栏，右侧为连接信道与通知标。
- **中央主角能量核（Central Hero Reactor）**：
  - 占据屏幕视口中心，由成千上万个粒子构成的旋转等离子球体（Particle Orb），实时根据当前 LLM 思考负载动态变色（蓝 = 空闲，紫 = 思考，红 = 警告）。
- **两侧环抱式卫星 HUD（Orbiting Flank Pods）**：
  - **左舱 [AGENT THOUGHTS]**：蓝色点列实时打印（Analyzing Project Structure / Defining Functions / Optimizing Memory）。
  - **右舱 [MCP SERVERS: ACTIVE]**：展示当前卫星挂载的 `node-server`、`python-runtime` 与 `postgres-db`，实时显示吞吐率与延迟（`14/sec | 42ms`）。
- **下沉式终端舱（Sunken Console Pod）**：
  - 承载代码执行结果，三色小圆点标题条，高亮呈现 `bubble_sort.py` 输出。
- **底部能量按键排**：`[ START CODING ]`、`[ EXECUTE TASK ]`、`[ DEPLOY PROJECT ]`。

### 2. 会话管理界面（Sessions Orbital View）
- **星系行星式会话图谱**：各会话以微型次级光球环绕中央母核，距离母核越近表示交互越频繁，轻点光球平滑旋转至屏幕正中展开。

### 3. 聊天与执行界面（Chat Hero Cockpit）
- **双模态切换**：
  - 滚动浏览历史消息时，中央智核平滑收缩至顶栏中央化作一颗呼吸光珠（Mini Core Indicator）。
  - 进入生成与工具调用时，智核重新平滑展开，光芒映射在对话气泡的半透明暗玻上。

### 4. ★ MCP UI 体系（MCP Satellite Orbit）
- **MCP 卫星管理视窗**：
  - 每个 MCP Server 被具象化为一个与中央智核保持能量连线的「卫星拓展坞（Satellite Dock）」。
  - 协议标签：`[STDIO]` 为实体机械卫星图标，`[HTTP]` 为远程全息信标图标。
- **stdio / HTTP 配置抽屉**：
  - 从智核背后呈环形展开的参数配置环轨，支持可视化滑动分配环境变量与工具暴露权限。
- **OAuth 设备认证卡片**：
  - 智核正中央投影出一束激光全息柱，投射出超大设备验证码，两侧按钮呈现激光刻蚀光效。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 卡片顶部带有粒子光束连接线，直连中央智核，明示其为外部扩展执行调用。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Hero-Centric Design（超级主角中心与脉冲智核）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Hero-Centric 概念视觉全景](renders/hero_centric_ui_1791341534202.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Central Orb Command Matrix）
中央等离子脉冲智核领航、四栏环形力场工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Hero-Centric 平板横屏四栏全景](renders/hero_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Reactor Orb Hub）
高分辨率平板竖屏下的星舰指挥官中枢与等离子球体力场：
![Hero-Centric 平板竖屏工作台](renders/hero_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Cosmic Horizon）
移动端横屏适配的暗夜等离子流与工具调用光束卡：
![Hero-Centric 手机横屏执行流](renders/hero_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/hero_phone_portrait_chat.png) | 粒子光束连接线、全息青紫光环、星舰操作舱质感按钮 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/hero_phone_portrait_mcp_hub.png) | 围绕智核环形展开的卫星节点卡、协议实体信标图标 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/hero_phone_portrait_mcp_drawer.png) | 环形展开参数环轨底板、等离子高光滑块与保存键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/hero_phone_portrait_mcp_oauth.png) | 激光全息柱投影验证码、脉冲发光复制与跳转按键 |


