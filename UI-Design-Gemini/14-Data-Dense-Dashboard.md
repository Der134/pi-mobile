# 14 · Data-Dense Dashboard（数据高密驾驶舱与极致信息吞吐风格）

> **设计风格定义**：借鉴彭博终端（Bloomberg Terminal）、Grafana 监控中枢与 Datadog 全栈可观测性平台的极致信息密度风格（Data-Dense Dashboard）。在有限的屏幕物理尺寸内榨取**极限信息吞吐量（Maximum Information Throughput per Pixel）**，以高密微型网格、毫秒级时间戳、微型走势火花线（Micro-Sparklines）与全量等宽状态矩阵，专为追求毫厘不差监控精度的 DevOps 与基础设施工程师打造。

---

## 一、视觉哲学与排版规则（严格对齐 19.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 19 页（`19.png`）所示规范：
  - **核心动作（Primary Move）**：`data-dense dashboard`（高密数据驾驶舱）
  - **表面行为（Surface Behavior）**：`maximize information`（最大化信息吞吐）
  - **视觉特征（Visual Signature）**：`compact efficiency`（紧凑高能效）
  - **AI 关键词（AI Keywords）**：`data-dense, compact UI, professional dashboard, high information density`
- **[FACT]** 在可用空间内打包极限信息吞吐量，且绝不牺牲可读性。非常适合监控工具、金融分析平台、分析控制台与硬核开发者仪表盘。
- **[FACT]** 布局上采用紧凑单元格与压缩间距，以高密微型网格、毫秒级时间戳、微型走势火花线（Micro-Sparklines）与全量等宽状态矩阵呈现数据。
- **[INFERENCE]** 在 PiPocket 中，Data-Dense 彻底展现了本地嵌入式 Node.js 进程、RPC 帧流水线与多路 MCP 协议的底层通信心跳。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Bloomberg Slate & Telemetry Fluor Palette）
- **Observability Canvas 底座**：`#0D1117`（GitHub/Grafana 经典监控黑灰）
- **Dense Cell 背景**：`#161B22`（深色微单元格）
- **Cell 分割线**：`1px solid #30363D`（工业级紧凑网格线）
- **Sparkline Cyan（网络/吞吐）**：`#00D2FF`（高频青蓝走势线）
- **Telemetry Lime（健康/Token）**：`#39D353`（健康活跃草绿）
- **Warning Amber（延迟抖动）**：`#F59E0B`（告警琥珀黄）
- **Critical Red（异常丢帧）**：`#FF0055`（紧急异常粉红）
- **文字主色**：`#E6EDF3`，次级文本 `#8B949E`，代码微标 `#7EE787`

### 2. 字体与排版
- **界面字体**：SF Pro Text / Inter，字号整体下调：大标题仅 `13pt`，单元格文本 `10.5pt`
- **等宽数据字体**：JetBrains Mono / Berkeley Mono，`9.5pt~10.5pt`，高密集行高 `1.3`
- **火花线（Sparklines）**：高度固定 `14dp~18dp`，宽度充满单元格右半侧

### 3. 按钮特效与微交互（Cell Highlight & Zero-Latency Snap）
- **默认态**：超紧凑直角微倒角矩形（Radius 3px），内边距 `3px 8px`，单色细边框。
- **悬停态（Hover）**：单元格四周瞬时点亮 `1px solid #00D2FF` 青色高亮框，内部微火花线高亮加粗。
- **按压态（Pressed）**：零延迟瞬时色反转（`0ms` 机械响应），底色突变为 `#00D2FF`，文字反色为纯黑，松手立即恢复。
- **交互动作特效**：
  - 动态走势：所有火花线每秒从右向左推进 1 个采样点，带微型激光扫描点（Scan Dot）。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Telemetry Matrix）
- **顶部微型状态带（Dense Header）**：
  - `Node v26.4.0` | `pi 1.0.4` | `PID: 14208` | `MEM: 142MB [∿∿∿]` | `CPU: 4.2%`，仅高 `28dp`。
- **服务器群集健康热图（Cluster Health Heatmap）**：
  - 64 格紧凑微方块阵列，绿色代表通信畅通，黄色代表队列积压，红色代表 RPC 错误。
- **实时指标四格密集矩阵（Dense Metrics Pods）**：
  - 每个单元格高仅 `44dp`，左侧为大号等宽参数（如 `14.2 req/s`），右侧嵌入 60 秒延迟微波形图。
- **多通道日志滚屏窗（High-Frequency Log Stream）**：
  - 精确到毫秒级的时间戳（`10:42:15.892 [INFO]`），纯等宽小字体紧凑排列，无任何多余边距。

### 2. 会话管理界面（Sessions Compact Grid）
- **密集电子表格视图（Spreadsheet View）**：
  - 类似 Excel / 数据库管理器的紧凑数据表，列含：`ID`、`CWD`、`MSGS`、`IN_TOKENS`、`OUT_TOKENS`、`COST`、`LAST_ACTIVE`，单行高度仅 `26dp`。

### 3. 聊天与执行界面（Chat Dense Telemetry Stream）
- **信息流极限紧凑化**：
  - 移除大边距气泡，采用经典 IRC / 终端会话流：行首为浅灰毫秒时间戳与用户/助手代号标签。
  - 思考过程收缩为带执行时长的单行数据展开条：`[THINK] 1,420 tokens / 420ms [EXPAND +]`。
- **底部输入底槽**：
  - 紧凑型命令输入行，提示符前缀带 `pi@pocket:~# `，占用高度仅 `36dp`。

### 4. ★ MCP UI 体系（MCP Telemetry Inspector）
- **MCP 服务器集群监控看板**：
  - 表格直接陈列所有已注册服务器的底层通道参数：
    `NAME`         `TYPE`    `FD/PORT`  `PING`  `Q_LEN`  `EXPOSURE`
    `mcp-fs`       `stdio`   `fd:3/4`   `0.4ms` `0`      `direct`
    `mcp-fetch`    `http`    `:3001`    `18ms`  `2`      `codemode`
- **stdio / HTTP 配置面板**：
  - 密集的属性键值对编辑网格（Key-Value Inspector），支持直接贴入 JSON/YAML 原生配置并实时校验。
- **OAuth 设备认证流**：
  - 弹出极简终端鉴权提示，输出原生终端 ANSI 高亮链接与设备验证码，带一键复制与本地回环监听指示。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 表现为纯等宽紧凑数据舱，顶部带黄色高密微标签 `[MCP::STDIO]`，参数与返回值以十六进制与微文本并排展示。

---

## 四、界面结构布局图解（Visual Layout Schema）

```text
┌────────────────────────────────────────────────────────────────────────┐
│ [πPocket-CLI] Node 26.4.0 │ PID:14208 │ MEM:142MB ∿∿ │ CPU:4.2% │ 10:42 │
├────────────────────────────────────────────────────────────────────────┤
│ [HEALTH HEATMAP] ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■ │
├──────────────────────────┬──────────────────────────┬──────────────────┤
│ REQ/SEC: 14.2/s    ∿∿∿∿  │ TOKENS: 24,180     ∿∿∿∿  │ LATENCY: 18ms ∿∿ │
├──────────────────────────┴──────────────────────────┴──────────────────┤
│ MCP SERVER CLUSTER TELEMETRY (STDIO / HTTP)                            │
│ ├─ [01] mcp-filesystem    stdio  fd:3/4   0.2ms ping  [DIRECT]   ● OK │
│ ├─ [02] mcp-database      http   :5432    1.4ms ping  [CODEMODE] ● OK │
│ └─ [03] mcp-websearch     http   ssl:443  42ms ping   [DEFERRED] ○ IDL│
├────────────────────────────────────────────────────────────────────────┤
│ REAL-TIME EXECUTION STREAM (HERO LOG & DIFF CONSOLE)                   │
│ 10:42:15.102 [EXEC] $ git diff src/engine/service.ts                   │
│ 10:42:15.148 [DIFF] @@ -14,3 +14,5 @@ export class EngineService {    │
│ 10:42:15.201 [THNK] Reasoning: 4 steps planned (cost: $0.0014)         │
│ 10:42:15.310 [MCP ] Call: mcp__filesystem__read_file({ path: "env" })  │
├────────────────────────────────────────────────────────────────────────┤
│ pi@pocket:~# [Type command or prompt...]                  [SEND] [OPT] │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 五、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Data-Dense Dashboard（极密金融级数据控制台）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 平板横屏四栏全景架构（Tablet Wide 1280×854 - High-Density Terminal Suite）
100% 空间利用率、微型字符流、实时遥测四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Data-Dense Dashboard 平板横屏四栏全景](renders/dense_tablet_wide_4pane.png)

### 2. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Data Density Telemetry Hub）
高分辨率平板竖屏下的高密遥测阵列与数据表格：
![Data-Dense Dashboard 平板竖屏工作台](renders/dense_tablet_portrait.png)

### 3. 手机横屏操作流（Phone Landscape 792×360 - Compact Console Horizon）
移动端横屏适配的极密代码流与工具调用遥测卡：
![Data-Dense Dashboard 手机横屏执行流](renders/dense_phone_landscape.png)

### 4. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/dense_phone_portrait_chat.png) | 纯等宽紧凑数据舱、黄色微标签 `[MCP::STDIO]`、微型字符参数流 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/dense_phone_portrait_mcp_hub.png) | 紧凑型服务器遥测表格、fd 句柄与延迟毫秒监控、极简表格行 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/dense_phone_portrait_mcp_drawer.png) | 紧密排布等宽输入框、无圆角几何硬边框、快捷微型确认按键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/dense_phone_portrait_mcp_oauth.png) | 高密字符弹窗、等宽设备验证码、无外边距微按钮 |

