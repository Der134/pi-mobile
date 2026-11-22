# 13 · Executive Dashboard（高管驾驶舱与战略决策台风格）

> **设计风格定义**：专为技术高管、CTO、架构决策者与工程负责人量身打造的高管驾驶舱风格（Executive Dashboard）。跨越繁冗琐碎的代码行细节，从宏观维度聚合**关键健康度评分（AI Health Score Ring）**、**实时资金成本消耗（Cost Ticker $1.24/hr）**、**SLA 合规率** 与 **企业级安全风险态势（Security Posture: LOW）**，采用奢华内敛的午夜深海蓝（Midnight Navy `#0B132B`）与拉丝香槟金（Brushed Champagne Gold）材质，打造如顶级商务董事会般运筹帷幄的决策界面。

---

## 一、视觉哲学与排版规则（严格对齐 18.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 18 页（`18.png`）所示规范：
  - **核心动作（Primary Move）**：`executive dashboard`（高管战略驾驶舱）
  - **表面行为（Surface Behavior）**：`high-level kpis`（宏观 KPI 一览）
  - **视觉特征（Visual Signature）**：`decision triage`（决策分流响应）
  - **AI 关键词（AI Keywords）**：`c-suite dashboard, high-level metrics, decision triage, strategic overview`
- **[FACT]** 专为需要一眼洞察宏观状态的决策管理者设计。包含超大字号的核心 KPI 数值、宏观状态指标，并以极致清晰的分区划分出「稳健增长项（GROW）」、「需保持关注项（WATCH）」与「需立即行动项（ACT）」。
- **[FACT]** 界面采用明亮严谨的现代商务底座（`#F8F9FA`），搭配纯白卡片（`#FFFFFF`）与浅冷灰次级底舱（`#EEF2F6`），三色决策分流采用祖母绿（`#059669`）、琥珀橙（`#D97706`）与深绯红（`#DC2626`），决策层级一目了然。
- **[INFERENCE]** 在 PiPocket 中，Executive Dashboard 将工程健康度、Token 资金消耗、SLA 在线率与 MCP 风险通过 GROW/WATCH/ACT 决策分流卡呈现，赋予管理层极高置信度的决策支撑。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Executive KPI & Decision Triage Palette from 18.png）
- **Executive Canvas 底座**：`#F8F9FA`（明净利落高管商务浅灰）
- **Card 主体背景**：`#FFFFFF`（纯白卡片底板）
- **Card 次级背景**：`#EEF2F6`（浅冷灰对比舱）
- **GROW 指标色（稳健增长）**：`#059669`（权威祖母绿）
- **WATCH 预警色（需持续关注）**：`#D97706`（警示琥珀金）
- **ACT 行动色（需立即决策干预）**：`#DC2626`（严厉深绯红）
- **Card 边框规范**：`1px solid #E2E8F0`，次级边框 `1px solid #CBD5E1`
- **主文字颜色**：`#0F172A`（深邃板岩黑）与 `#64748B`（优雅次级描述灰）
- **卡片商务微投影**：`0 2px 8px rgba(0, 0, 0, 0.04)`（内敛低调质感）

### 2. 字体与排版
- **商务西文字体**：Cinzel Decorative / SF Pro Display / Manrope
- **数字刻度（KPI Metric Numerals）**：`FontWeight.w700`，字号 `24pt~32pt`，香槟金或翡翠绿填色
- **正文排版**：Inter / Noto Sans SC，`FontWeight.w400`，`13pt`，严谨克制
- **表格字体**：JetBrains Mono / SF Pro Mono，`11.5pt`，高精度小数点对齐

### 3. 按钮特效与微交互（Champagne Glint & Haptic Damped Click）
- **默认态**：午夜蓝深底，周身环绕微细香槟金丝线框，右上角带有 `1px` 细微斜向高光掠角。
- **悬停态（Hover）**：金色细边框产生一过性流转光泽（Champagne Glint Sweep），卡片整体平滑悬浮上升 `2dp`。
- **按压态（Pressed）**：极具阻尼感的沉重触觉微震（Damped Boardroom Haptic），背景瞬态注入 `rgba(212, 175, 55, 0.12)` 金色微光。
- **交互动作特效**：
  - 健康度环形图（Health Gauge）：进入页面时翡翠绿光环顺时针平滑拉伸注满至 98%，伴有数字从 0% 跃升递增动效。

---

## 三、各界面排版与要素规格

### 1. 引擎与中枢界面（Executive Command Cockpit）
- **顶部顶奢状态栏**：拉丝香槟金 Logo `π PiPocket AI | Executive Dashboard`，右上角为汉堡菜单与高管用户头像。
- **战略 KPI 四环总览（Top KPI Rings）**：
  - **[AI Health Score]**：98% 环形仪表盘，下方标注 `Excellent` 绿色评级。
  - **[Total Run Cost Ticker]**：大号金色数字 `$1.24/hr`，下方附带立体柱状消耗趋势柱。
  - **[SLA Compliance]**：97.5% 双色圆环，监控模型请求成功率。
  - **[Security Risk Level]**：纯绿方盒标明 `LOW Status`，附带四级安全警戒条。
- **Agent 性能宏观走势图（Agent Performance Overview）**：
  - 面积渐变折线图，展示周一至周日调用波动，下方标注核心汇总数据：`Active Agents: 14`、`Completed Tasks: 8,412`、`Error Rate: 0.1%`。
- **战略 MCP 服务器健康矩阵（Strategic MCP Health Matrix）**：
  - 格式化的企业级服务矩阵表格：
    `SERVER [Status]`             `Uptime %`     `Response Time`
    `mcp-core-01`                 `● 100.0%`     `14ms`
    `mcp-api-gateway`             `● 99.98%`     `18ms`
    `mcp-agent-orchestrator`      `● 99.95%`     `22ms`
    `mcp-db-cluster`              `● 100.0%`     `9ms`
- **高管终端摘要舱（Sleek Terminal Console Summary）**：
  - 剔除无意义调试刷屏，仅以多色标签输出关键决策行（`[INFO]`、`[OK]`、`[WARN]`）。

### 2. 会话管理界面（Executive Portfolio View）
- **项目投资组合视图（Project Portfolio）**：以企业战略项目维度聚类会话，标注项目优先级（P0/P1）、Token 预算配额使用进度条与责任人。

### 3. 聊天与执行界面（Executive Strategic Stream）
- **决策级会话流**：
  - 默认展开高管摘要卡（Executive Summary Card），直接呈现：问题本质、修改方案范围、潜在回归风险评估。
  - 详细代码 Diff 折叠在「技术细节（Technical Deep-Dive）」暗金边框抽屉中。

### 4. ★ MCP UI 体系（MCP Enterprise Gateway）
- **MCP 企业级网关治理（Enterprise MCP Gatekeeper）**：
  - 重点突出每个连接器的安全合规审计标记：`SOC2 Compliant`、`Read-Only Sandbox`、`OAuth Enforced`。
  - 具备一键全局熔断开关（Emergency Cut-off Switch），可瞬间断开外部不合规的 MCP 数据链路。
- **stdio / HTTP 配置抽屉**：
  - 采用企业级凭证录入界面，支持访问密钥轮换周期提示与端点域名白名单安全校验。
- **OAuth 设备认证流**：
  - 呈现为企业安全凭证校验面板（Enterprise SSO Bridge），显示组织授权范围（Scopes）与过期倒计时。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 带有醒目的审计追踪标记（Audit ID: #8841），明确标识该工具调用的数据流向与权限边界。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Executive Dashboard（高管战略驾驶舱与尊贵黑金）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Executive Dashboard 概念视觉全景](renders/executive_dashboard_ui_1791341686165.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Executive Command Suite Four-Panes Central）
深海暗蓝黑底、香槟金微发光边框、企业级治理指标四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Executive Dashboard 平板横屏四栏全景](renders/executive_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Strategic Cockpit Hub）
高分辨率平板竖屏下的尊贵黑金指标卡与合规审计看板：
![Executive Dashboard 平板竖屏工作台](renders/executive_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Gold Executive Horizon）
移动端横屏适配的商用黑金高管视界与审计回溯流：
![Executive Dashboard 手机横屏执行流](renders/executive_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/executive_phone_portrait_chat.png) | 香槟金细线边框、审计追踪标记 (Audit ID)、高管决策摘要卡 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/executive_phone_portrait_mcp_hub.png) | 企业级网关治理卡、合规安全标记、一键全局安全熔断开关 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/executive_phone_portrait_mcp_drawer.png) | 尊贵黑金配置表单、域名白名单校验、香槟金圆角操作按键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/executive_phone_portrait_mcp_oauth.png) | 企业 SSO Bridge 授权面板、明确作用域授权范围与大号验证码 |


