# 22 · PiPoG · OpenAI Codex Monochrome Dark（官方深灰极简升级版）

> **设计风格定义**：源自 PiPocket 官方项目原生内置的旗舰深色版型 **PiPoG**（`com.pipocket.pipog`），深度致敬 OpenAI ChatGPT 桌面客户端与 Codex 极简黑客美学。以**暗炭黑深灰画布（Charcoal Canvas `#212121`）**为底座，搭配**极暗纯色侧边栏（Deep Side Rail `#171717`）**、**微凸起石墨卡片（Graphite Raised Surface `#1E1E1E`）**、**ChatGPT 式白底黑字高反差主按钮（Stark White CTA `#FFFFFF` / `#0D0D0D`）** 以及高亮祖母绿连接指示点（`#2FB684`），打造出纯粹单色、沉稳内敛、专注高吞吐代码生成的专业极客工作空间。

---

## 一、视觉哲学与排版规则（严格对齐官方 PiPoG 与 1.0.4 升级体系）

- **[FACT]** 本方案严格基于 PiPocket 仓库原生组件架构（见 `pipocket-ui-redesign/version-a-chatgpt-codex.html` 与真机运行包 `com.pipocket.pipog`），并全面升阶至 1.0.4 全功能标准：
  - **核心动作（Primary Move）**：`monochrome developer focus`（极简单色开发者专注力）
  - **表面行为（Surface Behavior）**：`subtle graphite layering`（细腻石墨灰阶递进）
  - **视觉特征（Visual Signature）**：`chatgpt stark white cta & codex emerald indicator`（白底黑字主按钮与翠绿连通指示点）
  - **AI 关键词（AI Keywords）**：`chatgpt style, openai codex, monochrome dark, stark white button, emerald status, developer focus`
- **[FACT]** **单色主义与极限克制**：除连通性绿标（`#2FB684`）与警告琥珀色（`#E8B34B`）外，全界面完全剔除多余装饰性彩斑。背景在 `#171717`（底座）、`#1E1E1E`（卡片）与 `#2F2F2F`（气泡）之间层层递进，让代码文字成为屏幕绝对主角。
- **[FACT]** **四栏同屏全功能工作台**：在平板横屏下依次排布：
  1. **左侧 Rail 导航**：极简白色 π Logo，引擎、会话、聊天、设置，底部版本号 `v1.1.10`；
  2. **会话列表栏（Session Drawer）**：会话搜索框、会话项列表，并在列表下方挂载当前工作区路径（`/storage/emulated/0/pi agent/default`）与热切换入口；
  3. **聊天主视窗（Chat Main Pane）**：顶部展示会话名、模型切换 Chip（`● deepseek-v4-pro`）与思考档位 Chip，底部展示上下文进度条与紧凑 Composer；
  4. **右侧引擎侧栏（Engine Sidebar）**：完整提供 Node 26 运行时、已加载工具、上次自检耗时、MCP 活跃节点及四大功能动作键（连通性自检、导出 HTML、三层脱敏诊断包、停止引擎）。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（OpenAI Codex Monochrome Palette）
- **Canvas 画布底色**：`#212121`（经典 ChatGPT 聊天暗灰底）
- **Rail 侧栏背景**：`#171717`（沉降式极暗纯灰）
- **Card 卡片背景**：`#1E1E1E`（石墨悬浮卡片）
- **User Bubble 气泡**：`#2F2F2F`（用户消息深灰气泡）
- **Input Composer 底色**：`#303030`（输入框背景）
- **Stark White CTA（主按钮）**：`#FFFFFF`（纯白实底，黑字 `#0D0D0D`，ChatGPT 标志性交互件）
- **Codex Emerald（就绪状态绿）**：`#2FB684`（翠绿高亮连通指示点）
- **Card 边框规范**：`1px solid #2E2E2E`，次级软边框 `1px solid #262626`
- **主文字颜色**：`#ECECEC`（清晰白灰）与 `#9B9B9B`（次级副文本灰）
- **深色阴影规范**：`0 4px 16px rgba(0, 0, 0, 0.4)`（深邃低反光暗影）

### 2. 字体与排版
- **界面正文字体**：Noto Sans SC / Roboto / Segoe UI
- **等宽代码字体**：JetBrains Mono / Cascadia Code，`12pt`，深色终端暗底 `#0D0D0D`
- **标题排版**：`FontWeight.w700`，字号 `15pt`，字符间距 `0.2px`

### 3. 按钮特效与微交互
- **默认态**：圆角 `8dp`，纯白实底 `#FFFFFF`，文字 `#0D0D0D` 加粗加黑，对比度达到极限。
- **悬停态（Hover）**：透明度变为 `0.92`，轻微上浮 `translateY(-1px)`。
- **按压态（Pressed）**：触按瞬间触发 `transform: scale(0.97)`，伴随极速触觉反馈。

---

## 三、各页面真实功能要素对齐（与 1.0.4 升级同源）

### 1. 聊天与执行中枢（Chat & MCP Workspace）
- 1:1 还原平板横屏四栏工作区，支持模型即时切换，底部显示 `上下文 0% · $0.00 · 0 条 · 上次自检 1.7s ✓`，Composer 支持 `/` 本地命令零费用执行。
- 右侧引擎栏直观展示前台保活、崩溃自愈策略（退避 1s/2s/4s ×3）、8 个工具状态与 MCP 1.0.4 直通指示。

### 2. 引擎运行时看板（Engine Dashboard）
- 1:1 还原真机引擎页：包含 EngineService 生命周期副标题、运行中状态横条、4 组 KPI（pi 1.0.4、Node 26.4.0、上下文、花费）、已加载扩展与保活自愈卡片、400 行日志视窗、沙盒自检与工作区热切换。

### 3. 系统设置两级配置树（Settings Two-Column Tree）
- 1:1 还原真机设置页：左侧二级树形导航（模型与推理、会话与上下文、扩展与生态、体验与系统），右侧包含模型轮换、内置 8 工具开关矩阵、供应商凭证私有沙盒录入及 MCP 服务器连接管理器。
