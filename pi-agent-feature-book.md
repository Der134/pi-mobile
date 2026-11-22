# Pi Agent 功能书与结构图

> ⛔ **任何情况不得修改**（用户 2026-10-09 指令）：本文件为**只读参考物**。
> 禁止任何 AI／agent／脚本／构建流程写入、改写、格式化、移动或删除本文件；只允许**引用**（引用须带章节号）。
> 确需变更时必须由用户**明确书面指令**方可。
> **封存校验（本标注之前的内容）**：sha256 = `99124E627C41DEAE71BB1B1EF50E2DF8C9AD2888558251FAA17835582C9F98A0`、71,633 B（2026-10-09 实测）。
> 校验方法：删除本标注 **5 行**（并去掉因此多出的 1 个空行）后重算，应逐字节相同。

> 版本：`@earendil-works/pi-coding-agent` **1.0.3**（本机实测版本）
> 文档日期：2026-10-05
> 资料来源：pi.dev 官网 / pi.dev/packages / pi.dev/changelog / earendil.com「Pi Durable」文章 + 本机安装包内的 `docs/`、`package.json`、`dist/index.d.ts`
> 本文档只读取本机文件，不修改任何已有文件；本文件为新建文件。

---

## 0. 阅读指南

| 章节 | 内容 | 适合谁 |
|---|---|---|
| 1 | 产品定位与设计哲学 | 决策者、初次接触 |
| 2 | 总体架构（4 张结构图） | 架构师 |
| 3 | 源码/包结构 | 二次开发 |
| 4 | 核心运行机制（Agent 循环、上下文、会话树、压缩） | 深度使用者 |
| 5 | 工具体系 | 扩展开发者 |
| 6 | 完整功能清单（按 14 个域） | 所有人 |
| 7 | 接口与协议（CLI / JSON / RPC / SDK / 会话格式） | 集成者 |
| 8 | 扩展点总表与生命周期 | 扩展开发者 |
| 9 | Pi Durable（durable harness） | 平台/产品团队 |
| 10 | 版本演进与生态 | 所有人 |
| 11 | 结构图汇总（可复制的 Mermaid） | 文档/汇报 |
| 12 | 本地索引与术语表 | 检索 |

**本地验证基线（实测）**

```
包名        @earendil-works/pi-coding-agent
版本        1.0.3
入口        bin: pi -> dist/bundle/cli.js
主模块      main: ./dist/index.js   types: ./dist/index.d.ts
模块制式    ESM ("type": "module")
Node 要求   >= 22.19.0       许可证 MIT       作者 Mario Zechner
configDir   .pi
```

---

## 1. 产品定位与设计哲学

### 1.1 一句话定位

**Pi 是一个「极简、可扩展的 agent harness（智能体外壳）」**：给它一个目标和一个工作目录，它可以读文件、跑命令、改内容、完成多步任务；同时把你自己的工具、命令、按键、事件、UI 都插进去。

官网原文措辞：

> *Pi is a minimal, extensible agent harness that you can make your own.*
> *Adapt Pi to your workflows, not the other way around.*
> *Pi ships with powerful defaults but skips features like sub-agents and plan mode.*
> *Pi isn't a sealed product. If you need a command, tool, provider, workflow, or UI tweak, just ask Pi to build it.*

### 1.2 五条设计原则

| # | 原则 | 具体体现 |
|---|---|---|
| 1 | **极简内核** | 默认工具只有 `read` / `bash` / `edit` / `write`；不做内置 sub-agent、不做内置 plan mode，需要就用扩展或装包 |
| 2 | **原语而非功能（Primitives, not features）** | 提供 Extension API（工具/命令/快捷键/事件/Renderer/TUI），把「功能」交给用户与社区 |
| 3 | **可塑（Malleable）** | 让 Pi 自己改自己：改代码 → `/reload` → 接着干；运行中改扩展/主题/键位/提示词 |
| 4 | **上下文工程优先** | 极简 system prompt + `AGENTS.md` / `SYSTEM.md` / `APPEND_SYSTEM.md` / Skills / 动态上下文注入 / 可定制压缩 |
| 5 | **同一套内核，四种外壳** | interactive / print+json / RPC / SDK 共用同一 agent 与 session 机制，行为一致 |

### 1.3 「不做」清单（官方明确的边界）

- 不内置 sub-agents（用 `examples/extensions/subagent/` 或 `pi-subagents` 包）
- 不内置 plan mode（用 `examples/extensions/plan-mode/` 或第三方包）
- 不内置权限确认弹窗（用 `permission-gate.ts` 扩展）
- 不内置沙箱（安全边界靠容器/VM/专用账号，见 `security.md`）
- 不做「每步都问一下」的交互（Pi does not ask before every tool call）

---

## 2. 总体架构

### 2.1 结构图 1：分层架构（Layered Architecture）

```mermaid
graph TB
  subgraph APP["① 使用者与外壳 Surface"]
    U1["终端用户<br/>Interactive TUI"]
    U2["脚本 / CI<br/>print + json"]
    U3["第三方程序<br/>RPC (JSONL)"]
    U4["宿主应用<br/>TypeScript SDK"]
  end

  subgraph CA["② pi-coding-agent 1.0.3（编排层）"]
    M1["main.ts / cli/args.ts"]
    M2["modes/interactive"]
    M3["modes/print"]
    M4["modes/json"]
    M5["modes/rpc"]
    M6["core/agent-session.ts"]
    M7["core/session-manager.ts"]
    M8["core/extensions/*"]
    M9["core/tools/*"]
    M10["core/compaction/*"]
    M11["core/resource-loader.ts"]
    M12["core/settings-manager.ts"]
    M13["core/package-manager.ts"]
    M14["core/model-runtime.ts / model-registry.ts"]
    M15["builtin: codemode / tool-search / mcp / llama.cpp"]
  end

  subgraph RT["③ 运行时依赖（同版本 1.0.3）"]
    R1["@earendil-works/pi-ai<br/>统一 LLM API"]
    R2["@earendil-works/pi-agent-core<br/>通用 agent + 传输抽象"]
    R3["@earendil-works/pi-tui<br/>差分渲染 TUI"]
    R4["@earendil-works/pi-codemode<br/>QuickJS 沙箱"]
    R5["@earendil-works/pi-mcp<br/>独立 MCP 客户端"]
    R6["@earendil-works/chord<br/>服务组合/复制状态/RPC/插件"]
  end

  subgraph RES["④ 资源与生态 Resources"]
    S1["Extensions (.ts/.js)"]
    S2["Skills (SKILL.md)"]
    S3["Prompt Templates (.md)"]
    S4["Themes (.json)"]
    S5["Pi Packages (npm / git / local)"]
    S6["MCP Servers (stdio / http)"]
    S7["Context files (AGENTS.md ...)"]
  end

  U1 --> M2
  U2 --> M3
  U2 --> M4
  U3 --> M5
  U4 --> M6
  M1 --> M2 & M3 & M4 & M5
  M2 --> M6
  M3 --> M6
  M4 --> M6
  M5 --> M6
  M6 --> M7 & M8 & M9 & M10 & M14
  M8 --> M9
  M6 --> M11
  M11 --> M13
  M11 --> S1 & S2 & S3 & S4 & S5 & S7
  M15 --> S6
  M6 --> R2
  M14 --> R1
  M2 --> R3
  M15 --> R4 & R5
  M6 --> R6
```

### 2.2 结构图 2：包与模块依赖（Package / Module Graph）

```mermaid
graph LR
  AI["pi-ai<br/>providers, models, 流式 API"]
  CORE["pi-agent-core<br/>agent loop, 状态, 附件"]
  TUI["pi-tui<br/>组件, 差分渲染, 主题基元"]
  CM["pi-codemode<br/>QuickJS 沙箱执行"]
  MCP["pi-mcp<br/>MCP 客户端"]
  CHORD["chord<br/>应用组合运行时"]
  CA["pi-coding-agent<br/>CLI + 会话 + 工具 + 模式"]
  USERPKG["Pi Packages<br/>extensions/skills/prompts/themes"]

  AI --> CORE
  AI --> CA
  CORE --> CA
  TUI --> CA
  CM --> CA
  MCP --> CA
  CHORD --> CA
  CA --> USERPKG
```

> 说明：`pi-coding-agent` 的 `dependencies` 实测为 `chord / pi-agent-core / pi-ai / pi-codemode / pi-mcp / pi-tui` + 若干工具库。其中 `grok-mermaid` 用于 TUI 内 Mermaid 渲染，`quickjs-wasi` 为 codemode 沙箱底座，`jiti` 负责免编译直接加载本地 TypeScript 扩展，`proper-lockfile` 用于并发写保护，`typebox` 用于工具参数 Schema。

### 2.3 结构图 3：四种模式共享同一内核

```mermaid
graph TB
  ENTRY["pi CLI 入口<br/>main.ts"]
  ENTRY --> DET{"stdin/stdout 是否终端?"}
  DET -->|是| TUI["--mode text (默认)<br/>Interactive TUI"]
  DET -->|否| PRINT["--print / --mode text<br/>Print mode"]
  ENTRY -->|"--mode json"| JSON["JSON 事件流<br/>一次性运行"]
  ENTRY -->|"--mode rpc"| RPC["RPC 模式<br/>长生命周期, JSONL 双向"]

  SDK["SDK: createAgentSession()"] -.-> KERNEL
  TUI --> KERNEL
  PRINT --> KERNEL
  JSON --> KERNEL
  RPC --> KERNEL

  subgraph KERNEL["共享内核（所有模式同一实现）"]
    A["Agent 循环"]
    B["Session / 会话树"]
    C["工具管线"]
    D["扩展运行时"]
    E["模型运行时"]
    F["压缩 / 分支摘要"]
  end
```

### 2.4 结构图 4：配置与资源发现（Configuration & Discovery）

```mermaid
graph TB
  subgraph AGENTDIR["Agent 目录 ~/.pi/agent（可用 PI_CODING_AGENT_DIR 覆盖）"]
    A1["settings.json"]
    A2["keybindings.json"]
    A3["mcp.json"]
    A4["models.json"]
    A5["auth.json"]
    A6["AGENTS.md / AGENTS.override.md / CLAUDE.md"]
    A7["SYSTEM.md / APPEND_SYSTEM.md"]
    A8["extensions/ skills/ prompts/ themes/"]
    A9["sessions/ mcp-auth.json trust.json mcp.log"]
  end
  subgraph PROJECT[".pi/ 项目目录（需项目信任）"]
    P1["settings.json"]
    P2["mcp.json"]
    P3["SYSTEM.md / APPEND_SYSTEM.md"]
    P4["extensions/ skills/ prompts/ themes/"]
  end
  subgraph CONTEXT["上下文文件（不需要信任）"]
    C1["工作目录及其父目录的<br/>AGENTS.override.md / AGENTS.md / CLAUDE.md"]
  end

  MERGE["设置合并<br/>项目覆盖用户级，资源列表合并"]
  TRUST{"项目信任判定<br/>--approve / --no-approve / project_trust 事件 / trust.json / defaultProjectTrust"}
  LOAD["资源加载<br/>extensions → skills → prompts → themes → context files"]

  AGENTDIR --> MERGE
  PROJECT --> TRUST
  TRUST -->|授予| MERGE
  TRUST -->|拒绝| SKIP["跳过受保护的项目资源<br/>（sessionDir 例外，早于信任读取）"]
  MERGE --> LOAD
  CONTEXT --> LOAD
```

---

## 3. 源码与包结构

### 3.1 包根目录（本机实测）

```
@earendil-works/pi-coding-agent/
├── package.json          # bin: dist/bundle/cli.js
├── README.md
├── CHANGELOG.md
├── containerization.md
├── dist/                 # 构建产物（发布内容）
│   ├── index.js / index.d.ts       # SDK 公共 API
│   ├── cli.js / rpc-entry.js
│   ├── bundle/cli.js               # 打包后的 CLI（bin）
│   ├── bun/cli.js + dist/pi        # bun --compile 单文件二进制
│   ├── core/export-html/           # HTML 导出模板 + vendor
│   ├── modes/interactive/theme/    # 内置主题 JSON
│   └── modes/interactive/assets/   # 图片等静态资源
├── docs/                 # 40+ 篇文档（本次主要依据）
└── examples/             # extensions / sdk / rpc-client 示例（50+）
```

### 3.2 源码模块树（由 `dist/index.d.ts` 导出反推，均存在于 `src/`）

```
src/
├── main.ts                         # 进程入口
├── config.ts                       # VERSION / getAgentDir / getDocsPath / getPackageDir ...
├── cli/
│   └── args.ts                     # parseArgs, Args
├── core/
│   ├── agent-session.ts            # AgentSession（会话本体：消息/模型/工具/队列/压缩/扩展运行时）
│   ├── session-manager.ts          # 会话树、条目类型、持久化、投影（projection）
│   ├── messages.ts                 # convertToLlm，coding-agent 专有消息角色
│   ├── system-prompt.ts            # 极简默认 system prompt（官网直接链接此文件）
│   ├── settings-manager.ts         # SettingsManager（用户/项目设置合并）
│   ├── resource-loader.ts          # DefaultResourceLoader / loadProjectContextFiles
│   ├── package-manager.ts          # DefaultPackageManager（npm/git/local 包）
│   ├── trust-manager.ts            # 项目信任存储 ProjectTrustStore
│   ├── skills.ts                   # loadSkills / formatSkillsForPrompt
│   ├── model-runtime.ts            # ModelRuntime（凭据、流式、虚拟模型）
│   ├── model-registry.ts           # ModelRegistry（list/find/classify/generateImages）
│   ├── model-resolver.ts           # CLI 模型匹配与作用域解析
│   ├── auth-storage.ts             # 凭据读写（auth.json）
│   ├── cache-warmer.ts             # 提示缓存保温（streaming / idle）
│   ├── event-bus.ts                # 扩展事件总线
│   ├── footer-data-provider.ts     # 状态栏数据
│   ├── mcp-servers.ts              # RegisteredMcpServer
│   ├── virtual-models.ts           # 虚拟模型与路由状态条目
│   ├── sdk.ts                      # createAgentSession / AgentSessionRuntime / 工具工厂
│   ├── compaction/
│   │   ├── compaction.ts           # 自动/手动压缩
│   │   ├── branch-summarization.ts # 分支摘要
│   │   ├── utils.ts                # 文件追踪、序列化
│   │   └── index.ts
│   ├── extensions/
│   │   ├── types.ts                # 事件/上下文/工具/结果的权威类型
│   │   ├── runtime.ts              # ExtensionRunner / createExtensionRuntime
│   │   └── index.ts
│   ├── tools/
│   │   ├── read.ts bash.ts edit.ts write.ts
│   │   ├── grep.ts find.ts ls.ts powershell.ts
│   │   ├── edit-diff.ts            # diff / unified patch
│   │   ├── truncate.ts             # 输出截断策略
│   │   └── index.ts
│   └── export-html/                # 会话导出 HTML
├── extensions/                     # 内置扩展（可用 -builtin:<name> 关闭）
│   ├── codemode/{index.ts,tool.ts}
│   ├── mcp/{config.ts,index.ts,transport...}
│   └── tool-search/index.ts
├── modes/
│   ├── interactive/                # TUI 模式 + components/ + theme/ + assets/
│   ├── print/                      # 单次输出
│   ├── json/                       # JSONL 事件流
│   └── rpc/{rpc-types.ts,rpc-client.ts,rpc-extension-ui...}
└── utils/
    ├── clipboard.ts frontmatter.ts image-convert.ts image-resize.ts mime.ts shell.ts
    └── image-resize-worker.ts
```

另有实验目录（上游仓库，本机未随发布包分发）：`src/experimental/durable`（在 Durable 上实现的小型 coding agent）、`src/experimental/vacation`（约 1300 行的度假规划 agent）、`src/experimental/plugin.ts`、`src/client/index.ts`（对应 `./client` 导出）。

### 3.3 文档索引（`docs/`，本次实际读取或交叉引用确认）

| 分类 | 文件 |
|---|---|
| 入门 | `index.md` `quickstart.md` `usage.md` `how-pi-works.md` |
| 使用 | `sessions.md` `models.md` `providers.md` `mcp.md` `codemode.md` `llama-cpp.md` `slash-commands.md` `keybindings.md` |
| 定制 | `extensions.md` `skills.md` `prompt-templates.md` `themes.md` `packages.md` `custom-provider.md` `virtual-models.md` `tui.md` |
| 自动化 | `cli.md` `json.md` `rpc.md` `rpc-commands.md` `rpc-extension-ui.md` `sdk.md` `cli-integration.md` |
| 参考 | `settings.md` `configuration.md` `environment-variables.md` `session-format.md` `message-types.md` `compaction.md` |
| 安全/环境 | `security.md` `containerization.md` `terminal-setup.md` `windows.md` `tmux.md` `termux.md` `shell-aliases.md` |

---

## 4. 核心运行机制

### 4.1 结构图 5：Agent 循环（Sequence）

```mermaid
sequenceDiagram
  autonumber
  participant U as 用户 / 客户端
  participant S as AgentSession
  participant P as System Prompt 装配
  participant M as Provider (pi-ai)
  participant T as 工具管线
  participant SM as SessionManager

  U->>S: submit(prompt / steer / followUp)
  S->>SM: 追加到当前活动分支
  S->>P: 组装 system prompt + 分支历史 + 工具声明 + skills 描述
  P-->>S: 请求体
  S->>M: 发起请求（流式）
  M-->>S: text_delta / thinking_delta / toolcall_*
  S->>SM: 记录 assistant 消息
  loop 每个 tool call
    S->>T: 校验参数 → tool_call 事件 → 执行 → tool_result 事件
    T-->>S: 结果（可截断，超限写临时文件）
    S->>SM: 记录 tool result
  end
  Note over S: 一个 turn = 一次 assistant 响应 + 其工具调用与结果
  alt 还有工具结果 / 队列消息
    S->>S: 开始下一个 turn
  else 无后续
    S-->>U: agent_end
  end
  S-->>U: agent_settled（不会再有自动重试/压缩/队列工作）
```

**关键语义**

- **Steering（`Enter`）**：在当前 assistant turn 与其工具调用之后进入，打断剩余工具；`steeringMode` 控制 `all` / `one-at-a-time`。
- **Follow-up（`Alt+Enter`）**：等 agent 完成待办工作后才进入；`followUpMode` 同理。
- **Abort（`Esc`）**：停止当前运行，并把队列消息退回编辑器；RPC 侧建议先 `clear_queue` 再 `abort`。
- **`agent_end` ≠ 结束**：自动重试、溢出恢复、压缩重试、steering/follow-up 都可能继续；真正「静止」是 **`agent_settled`**。
- **`agent_before_settle`** 是最后一个可动作边界（可追加条目并请求一次 continuation）；**`agent_settled`** 只通知。

### 4.2 上下文装配

Pi 的请求体由 4 部分组成：

| 组成 | 来源 | 说明 |
|---|---|---|
| System prompt | `src/core/system-prompt.ts` 基座 + prompt sections | 结构化为命名 section；变更以「增量」追加到会话而不是整段重发（保护 prompt cache） |
| 分支历史 | 活动分支 | 由 session 条目转换为 provider 兼容的 user/assistant/toolResult 消息 |
| 工具声明 | 活跃工具集 | `pi.getActiveTools()` / `setActiveTools()`；变更同样以增量记录 |
| Skills 描述 | 扫描到的 skill 的 name/description/path | **完整 SKILL.md 按需加载**（渐进披露，不炸 prompt cache） |

上下文来源：

- `AGENTS.override.md` / `AGENTS.md` / `AGENTS.MD` / `CLAUDE.md` / `CLAUDE.MD`：从 agent 目录、工作目录及其父目录逐级加载，**不需要项目信任**。
- `SYSTEM.md` / `APPEND_SYSTEM.md`：替换或追加 system prompt；可信项目文件优先于 agent 目录同名文件，不合并。
- `--system-prompt` / `--append-system-prompt`（可指向文件）在命令行层再覆盖。
- 扩展可在每轮注入消息、过滤历史、实现 RAG 或长期记忆（`context` / `context_with_system` 事件）。

### 4.3 会话与分支

**存储**：JSONL，每条一行 JSON，带 `type` 字段；条目通过 `id` / `parentId` 组成**树**，`/tree` 在同一个文件内移动 leaf，`/fork`、`/clone` 生成新文件。

```
~/.pi/agent/sessions/--<path>--/<timestamp>_<session-id>.jsonl
   （<path> 去掉起始分隔符，把 / \ : 换成 -）
```

**会话版本**：v1 线性（加载时自动迁移）→ v2 树结构 → v3（`hookMessage` 角色更名为 `custom`）。当前版本 `CURRENT_SESSION_VERSION = 3`。

**条目类型（`session-format.md`）**

| `type` | 参与模型上下文 | 说明 |
|---|---|---|
| `session` | 否 | 文件头：version / id / timestamp / cwd / 可选 parentSession |
| `message` | 是 | `AgentMessage`；system 消息承载 prompt sections 与工具声明增量 |
| `model_change` | 间接 | 会话内切换模型，恢复时还原 |
| `thinking_level_change` | 间接 | 会话内切换思考等级 |
| `usage` | 否 | 非 assistant 的用量（如 `cache_warm`），计入成本但不进上下文 |
| `compaction` | 是 | 摘要 + `firstKeptEntryId` + `tokensBefore` + 可选 usage/details/fromHook |
| `context_edit` | 是 | 只影响未来上下文的追加式编辑（`replacement: null` 表示忽略该条） |
| `branch_summary` | 是 | `/tree` 切分支时对「被放弃分支」的 LLM 摘要 |
| `custom` | 否 | 扩展状态（`customType` + `data`），可注册 Renderer |
| `custom_message` | 是 | 扩展注入消息（`display` 控制是否在 TUI 显示） |
| `label` | 否 | 书签/标记 |
| `session_info` | 否 | 会话显示名等 |

**结构图 6：会话树 + 压缩**

```mermaid
graph LR
  HDR["session header"]
  E1["user: 需求"]
  E2["assistant: 计划"]
  E3["toolResult: bash"]
  E4["user: 换个思路"]
  E5["assistant: 新方案"]
  E6["compaction<br/>summary + firstKeptEntryId"]
  E7["context_edit<br/>忽略某次失败尝试"]
  E8["branch_summary"]

  HDR --> E1 --> E2 --> E3
  E3 --> E4 --> E5
  E3 --> E6
  E6 --> E7 --> E8

  subgraph SENT["实际发给模型的上下文"]
    direction LR
    SS["system"] --> SUM["compaction summary"] --> KEPT["firstKeptEntryId 起的消息"]
  end
  E6 -.-> SENT
```

### 4.4 压缩（Compaction）

**触发条件**

```
contextTokens > contextWindow - reserveTokens        # 默认 reserveTokens = 16384
```

触发时机：① 工具结果追加后、下一次 assistant 响应前的 `prepareNextTurn`；② 新用户提示之前；③ provider 报上下文溢出 / 提前 `stopReason: "length"` 时的一次「压缩后重试」恢复。

**参数**（`settings.json`）

| 设置 | 默认 | 含义 |
|---|---|---|
| `compaction.enabled` | `true` | 是否自动压缩 |
| `compaction.reserveTokens` | `16384` | 为响应预留 |
| `compaction.keepRecentTokens` | `20000` | 保留不摘要的近期 token |
| `compaction.modelOverrides` | — | 按 `provider/modelId` 覆盖 |
| `branchSummary.reserveTokens` | `16384` | 分支摘要预留 |
| `branchSummary.skipPrompt` | `false` | 跳过摘要提示 |

**步骤**：寻找切点（从末尾回走累计 token，直到 `keepRecentTokens`）→ 收集待摘要消息 → LLM 生成结构化摘要（带上一次摘要做迭代上下文）→ 追加 `CompactionEntry` → 重建上下文。原始条目**永不删除**，仍然可被 `/export`、计费、历史检索扩展看到。

**切点规则**：允许在 user / assistant / BashExecution / custom 消息处切；**绝不在 tool result 处切**（必须与 tool call 同屏）。当一个 user-message span 超过预算时进入 split-span 模式，生成两份摘要后合并。

**会话内的一次性调节**：`/compact [instructions]`；扩展可通过 `session_before_compact` 事件自带摘要实现（示例 `custom-compaction.ts`）。

### 4.5 缓存、重试与网络

| 能力 | 说明 |
|---|---|
| Prompt cache 保温 | `cacheWarming: "off" \| "streaming" \| "idle"`（默认 streaming）；仅当模型声明了缓存生命周期且预估可避免 ≥ $0.05 缓存未命中成本时执行；扩展可用 `cache_warming_decision` 覆盖 |
| 缓存可见性 | `showCacheMissNotices` 打开后提示显著 miss、保温、压缩用量、provider 恢复 |
| 传输 | `transport: auto / sse / websocket / websocket-cached` |
| 重试 | `retry.enabled`（默认 true）、`retry.maxRetries`(3)、`retry.baseDelayMs`(2000)、`retry.maxAgentDelayMs`(60000)；provider 级重试默认 **0**（避免吞掉配额/限流错误） |
| 超时 | `httpIdleTimeoutMs`(300000)、`websocketConnectTimeoutMs`(15000) |
| 代理 | `httpProxy`（仅 agent 目录设置）、`HTTP_PROXY` / `HTTPS_PROXY` |
| 离线 | `--offline` / `PI_OFFLINE=1` 关闭自动网络活动（含模型目录刷新） |

### 4.6 会话运行事件（贯穿所有模式）

```
agent_start → turn_start → message_start/update/end → turn_end → agent_end → agent_settled
```

外加：`tool_execution_start/update/end`、`queue_update`、`entry_appended`、`session_info_changed`、`thinking_level_changed`、`compaction_start/end`、`auto_retry_start/end`、`summarization_retry_*`，以及仅 RPC 的 `bash_execution_update` 与 `extension_error`。

---

## 5. 工具体系

### 5.1 内置工具

| 工具 | 作用 | 备注 |
|---|---|---|
| `read` | 读文本文件与受支持图片 | 输出受行数/字节上限约束 |
| `bash` | 执行 shell 命令 | 注入 `PI_*` 会话环境变量 |
| `powershell` | Windows 上执行 PowerShell | 与 bash 同构 |
| `edit` | 对已有文件做精确文本替换 | 走文件变更队列 `withFileMutationQueue()` |
| `write` | 创建或覆盖文件 | 同上 |
| `grep` | 搜索文件内容 | |
| `find` | 用 glob 查找路径 | |
| `ls` | 列目录 | |

默认启用：`read`、`bash`、`edit`、`write`（除非 `defaultTools` 改）。`--tools` 是**替换**整份选择清单；`defaultTools` 支持 `+name` / `-name` 增量语义。

### 5.2 内置扩展工具（默认不激活）

| 工具 | 作用 |
|---|---|
| `codemode` | 在 QuickJS 沙箱里写 JS 调用其它工具、跑分类器/图像模型；**只有脚本输出进入模型上下文** |
| `tool_search` | 搜索未声明给模型的工具并把命中项在**下一次请求**声明出来 |

MCP 扩展会在需要时自动激活它们（`codemode` 暴露 → codemode；`deferred` 暴露 → tool_search）。

### 5.3 工具暴露等级（`exposure`）

| 等级 | 是否声明给模型 | 是否可被其它工具/脚本调用 | 用途 |
|---|---|---|---|
| `direct`（默认） | 激活时声明 | 激活时可调用 | 小规模常用工具 |
| `model-only` | 激活时声明 | 永不 | 编排型工具、向用户提问 |
| `codemode` | 不声明 | 注册即可调用 | MCP 默认；脚本里搜索/组合 |
| `deferred` | 直到 `tool_search` 加载 | 可调用 | 大工具集，发现后直呼 |
| `hidden` | 否 | 否 | 注册但不可达（工具无法注销，用重注册为 hidden 撤回） |

`namespace: { name, description, instructions }` 用于分组（MCP server 即一个 namespace）；`annotations`（`readOnlyHint` / `destructiveHint` / `idempotentHint` / `openWorldHint`）可供权限扩展决策。`prepareLoadout(loadout)` 允许编排型工具改写模型的可见工具清单与描述。

### 5.4 结构图 7：工具调用管线

```mermaid
flowchart LR
  A["模型输出 toolCall"] --> B{"参数校验<br/>TypeBox schema"}
  B -->|失败| E1["错误结果返回模型"]
  B -->|通过| C["tool_call 事件链<br/>可改写参数 / block"]
  C -->|block| E2["阻断并告知模型"]
  C -->|放行| D{"执行模式<br/>串行 / 并行"}
  D --> F["execute()"]
  F --> G["tool_result 事件链<br/>可改写 content / structuredContent"]
  G --> H{"输出超限?"}
  H -->|是| I["截断 + 写临时文件<br/>结果里给出完整路径"]
  H -->|否| J["原样"]
  I --> K["记录 toolResult 条目"]
  J --> K
  K --> L{"terminate: true<br/>且整批一致?"}
  L -->|是| M["跳过自动 follow-up"]
  L -->|否| N["进入下一个 turn"]
```

补充规则：

- 嵌套调用 `ctx.executeTool(name, args, { signal, onUpdate })` 同样走校验与 `tool_call`/`tool_result` 链；`toolCallId` 形如 `<parent>/<n>`，**不写入 transcript**；会话保留有界的 `nestedCalls` 记录（name/args 摘要/状态/耗时/错误，不存结果），用于压缩文件列表与 HTML 导出。参数 > 8 KiB 或单结果 > 32 KiB 省略，最多 256 条，`complete: false` 表示有丢失。嵌套用量逐层汇总到调用者结果。
- 声明 `outputSchema` + 返回 `structuredContent` 时：模型看到 `content`，程序化调用者（codemode 脚本）拿到 `structuredContent`。
- 报告「带数据的失败」用 `isError: true` 返回（模型视为错误，脚本仍拿到结构化数据）。
- 工具渲染：`renderCall` / `renderResult`，以及 `pi.registerToolRenderer()` 可为**任意工具**（含尚未注册的 MCP 工具）提供渲染器；`next()` 返回后续解析器结果，`next() ?? mine` 只做兜底。

### 5.5 输出截断与环境变量注入

- 大结果从中间截断并给出 `…N chars truncated…` 与完整文件路径（MCP 文本结果 > 20 KB 同样处理）。
- `bash` / `powershell` 注入：`PI_SESSION_ID`、`PI_SESSION_FILE`、`PI_PROVIDER`、`PI_MODEL`、`PI_REASONING_LEVEL`（每个命令启动时解析；用户手敲的 `!` / `!!` 命令不注入）。可用 `exposeSessionEnvironment: false` 关闭。
- 输出文件权限：截断全文、二进制 MCP 资源、codemode 图像临时文件**仅属主可读**。

---

## 6. 完整功能清单

### 6.1 模型与提供商

| 能力 | 细节 |
|---|---|
| 提供商 | 官网称 **15+ providers, hundreds of models**；`providers.md` 的单密钥表列出 30+ 家：Anthropic、OpenAI、Google Gemini、Azure OpenAI、Amazon Bedrock、Google Vertex AI、Mistral、Groq、Cerebras、xAI、OpenRouter、Vercel AI Gateway、Hugging Face、Fireworks、Together、Baseten、Kimi For Coding、MiniMax、Moonshot、Qwen Token Plan、Xiaomi MiMo、DeepSeek、NVIDIA NIM、GitHub Copilot、OpenCode Zen/Go、zAI Coding Plan、Radius、TypeSafe、Cloudflare Workers AI/AI Gateway、Ant Ling、Meta… |
| 认证 | `/login` 浏览器或设备流 OAuth、API Key、`auth.json`、环境变量、`!command` 从密钥管理器取钥、云平台 ambient 凭据（AWS profile/ECS/IRSA、GCP ADC/服务账号）、Anthropic workload identity federation；`/logout` 移除 |
| 选择 | `/model`（`Ctrl+L`）、`/thinking`（`Shift+Tab` 循环）、`Ctrl+P` 循环收藏、`/scoped-models`、`--model provider/id:thinking`、`--models` 模式、`--list-models`、`--provider`、`--api-key`（临时） |
| 思考等级 | `off / minimal / low / medium / high / xhigh / max`；按模型能力收敛；`thinkingBudgets` 可调 token 预算；`modelThinkingLevels` 按模型设默认 |
| 自定义端点 | `models.json` 的 `providers`（Ollama / LM Studio / vLLM / SGLang / 代理），`api: openai-completions` 等；`modelOverrides` 改元数据；`inputLimits.images.resize`；`promptCache.short/long`；`samplingParams` 与 `samplingParamsByThinkingLevel` |
| 本地模型 | 与 **llama.cpp router** 直接集成：`/llama` 管理，`/model` 选择；llama.cpp 的聊天模型也可作为分类器 |
| 分类器模型 | TypeSafe Jev（`typesafe/jev-latest`、OpenRouter、Cloudflare、Vercel、OpenCode）、Cloudflare Clef / Clef Flash；不出现在 `/model`，经 codemode `models.classify()` 使用 |
| 图像模型 | OpenRouter 图像模型（如 `google/gemini-2.5-flash-image`、`black-forest-labs/flux.2-pro`）；`models.generateImages()` 生成，`image()` 展示 |
| 虚拟模型 | `pi.registerVirtualModel()` 注册「按请求选物理模型」的可选模型；记录 selection（`model_change`）与 dispatch（assistant 消息里的 `provider/api/model/thinkingLevel`）；`route(request, ctx)` 依据 `reason ∈ {user, continuation, retry, direct}`、`previous`、`failed`、`state`、`messages` 决策；可持久化 router state 到会话分支（`customType: pi.virtual-model-state`） |
| 自定义 provider | `pi.registerProvider()` 扩展（自定义流式/发现/鉴权），文档 `custom-provider.md` |

### 6.2 MCP（Model Context Protocol）

- 传输：stdio（`command` / `args` / `env` / `cwd`）与 streamable HTTP（`url` / `headers` / `oauth`）；**不支持旧 SSE**。
- 配置：用户级 `~/.pi/agent/mcp.json`，项目级 `.pi/mcp.json`（需信任）；项目条目可只覆盖 `enabled` / `exposure` / `toolExposure`。
- 工具命名：`mcp__<server>__<tool>`；server 名只允许字母数字 `_` `-`；冲突加哈希后缀。
- 命令：`pi mcp add|remove|list|login|logout`（无需会话，agent 也能通过 bash 调用）；会话内 `/mcp` 检查连接、登录、重连、改暴露、启停。
- 后台连接：启动时后台连接全部启用的 server；首轮只等待 **`direct`** 工具的 server（最多 10 秒）；其余按需等待（脚本点名 `mcp__<server>`、`searchTools()`、`tool_search` 时）。
- 暴露模式：`codemode`（默认） / `deferred` / `direct` / `hidden`；`toolExposure` 可按工具名或 `*` 通配覆盖（精确名优先于模式，模式中第一个命中生效）；`codemode-deferred` 是 `codemode` 别名。
- 资源：`list_mcp_resources`、`list_mcp_resource_templates`、`read_mcp_resource`（文本→文本，图片→图片，其它二进制→临时文件路径）；`ui://` 的 MCP Apps HTML 资源被忽略。
- OAuth：自动注册（client name 默认 `pi`，可用 `clientName` 改）、`clientId`/`clientSecret`/`callbackPort`/`callbackUrl`/`scope`、CIMD（`clientRegistration: "cimd"`，client id 为 `https://pi.dev/oauth/client.json`）、`authServerMetadataUrl` 手工指定元数据、RFC 9207 `iss` 校验、凭证按 server 名 + URL 存储、step-up 重新授权、`"auth": { "provider": "<p>" }` 用 provider token 作 bearer。
- 日志：`~/.pi/agent/mcp.log`（>5 MB 轮转 `mcp.log.1`）；HTTP 网络错误与 408/429/5xx 重试两次；工具调用**不重试**（避免重复副作用）。
- 与扩展的关系：`pi.registerMcpServer()` / `unregisterMcpServer()` / `getMcpServers()` / `mcp_servers_change`；安装了注册 `/mcp` 的扩展（如 `pi-mcp-adapter`）会整体接管内置实现。

### 6.3 Codemode（沙箱脚本工具）

| 能力 | 说明 |
|---|---|
| 沙箱 | QuickJS（`quickjs-wasi`），**无 Node API / 无文件系统 / 无网络 / 无定时器**；唯一能力是调用注入的工具与 `models` |
| 输入 | **裸 JavaScript 源码**（不是 JSON，也不要 markdown 围栏）；作为 async 函数体执行，顶层 `await` / `return` 可用 |
| 选项行 | `// @options: {"max_output_tokens":2000,"timeout_ms":60000}` |
| 全局 | `tools.<name>(args)`、`text()`、`image()`、`console.*`、`return`、`exit()`、`store()/load()`、`ALL_TOOLS`、`searchTools()`、`describeTool()`、`describeNamespace()`、`models` |
| 返回值语义 | 有输出 schema 的工具 → 结构化值（如 `bash` → `{output, truncated, full_output_path?, exit_code, wall_time_seconds}`，`output` 最多 1 MiB）；MCP 工具 → 完整 `CallToolResult`（含 `isError` / `structuredContent`）；其它工具 → 文本 |
| 并行 | `Promise.allSettled()` 常用来保留成功结果；分类器/图像调用每脚本最多 4 个并发 |
| 持久小状态 | `store(key,value)` / `load(key)`：单值 ≤ 262144 字符，总量 ≤ 1048576；写入在脚本成功时才通过 `codemode-store` 自定义条目落到当前分支 |
| 显示模式 | `codemode.mode: "on"`（默认，已声明工具保持声明）或 `"only"`（隐藏已声明工具，全部经脚本调用） |
| 描述预算 | `codemode.inlineBudget` 默认 3000 估算 token；装不下的工具靠 `searchTools()` 找 |
| 限制 | 256 MB 内存；不可嵌套启动 codemode；等待永不 settle 的 promise 会立即失败 |

### 6.4 上下文工程资源

| 资源 | 机制 |
|---|---|
| `AGENTS.md` / `CLAUDE.md` | 启动时从 agent 目录、工作目录及父目录加载；`AGENTS.override.md` 只覆盖同目录；**不需要项目信任**；`-nc/--no-context-files` 关闭 |
| `SYSTEM.md` / `APPEND_SYSTEM.md` | 替换/追加 system prompt（项目优先，不合并） |
| **Skills** | 目录 + `SKILL.md`，遵循 [Agent Skills 规范]；启动只注入 name/description/path，按需读全文；支持 `~/.agents/skills/`、`.agents/skills/`；frontmatter：`name` `description` `license` `compatibility` `metadata` `allowed-tools` `disable-model-invocation`；`/skill:name [args]` 强制加载；`enableSkillCommands` 控制是否出现在命令菜单 |
| **Prompt Templates** | `prompts/*.md` → `/name` 命令；frontmatter `description` / `argument-hint`；替换语法 `$1` `$@` `$ARGUMENTS` `${1:-默认}` `${@:-默认}` `${@:N}` `${@:N:L}`；shell 式引号切分参数 |
| **Themes** | JSON，`vars` + `colors` + 可选 `export`；颜色支持 hex / `oklch()` / `okhsl()` / 256 色索引 / 变量引用 / 空串（终端默认）；内置 `system`（从终端推导、对比度 ≥ 4.5:1、随终端明暗切换重建）、`dark`、`light`；`"light/dark"` 自动配对；用户主题支持热重载 |
| 动态上下文 | 扩展 `before_agent_start`、`context`、`context_with_system`、`message_end` 等钩子注入/过滤/替换 |

### 6.5 扩展（Extensions）

一个扩展 = 一个 TypeScript 模块（默认导出一个工厂，接收 `ExtensionAPI`）：

```typescript
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

export default function (pi: ExtensionAPI) {
  pi.registerCommand("hello", {
    description: "Show a greeting",
    handler: async (name, ctx) => ctx.ui.notify(`Hello, ${name || "world"}!`, "info"),
  });
}
```

| 集成点 | API |
|---|---|
| 观察/修改生命周期 | `pi.on(event, handler)`（返回退订函数） |
| 新增模型可调用操作 | `pi.registerTool()` |
| 新增 `/` 命令 | `pi.registerCommand()` |
| 新增快捷键 / CLI 参数 | `pi.registerShortcut()` / `pi.registerFlag()` |
| 发送用户消息或自定义消息 | `pi.sendUserMessage()` / `pi.sendMessage()` |
| 持久非上下文数据 | `pi.appendEntry()` |
| 改变活跃工具/模型/思考等级 | `pi` 上的会话控制方法 |
| 新增模型 provider | `pi.registerProvider()` |
| 新增 MCP server | `pi.registerMcpServer()` |
| 按请求路由模型 | `pi.registerVirtualModel()` |
| 终端渲染 | Renderer 注册 + `ctx.ui` |
| 扩展间通信 | `pi.events` |

**生命周期与并发契约（要点）**

- 工厂可同步可异步；**不要在工厂里起进程/socket/watcher/定时器**——有些调用会加载扩展但不启动会话；长生命周期资源请在 `session_start` 起，在幂等的 `session_shutdown` 收。
- handler 按加载与注册顺序执行；**同一 assistant 消息的多个工具调用可能并行**，不要假设兄弟调用/结果存在。
- `before_agent_start` 同时给出 prompt 与结构化 `systemPromptOptions`；优先改 sections/tools/guidelines 以便 Pi 记录增量；返回 `systemPrompt` 或 `forceSystemPrompt` 会替换整段（但 transcript 仍记录结构化 sections）。
- `context` 只改对话消息（不动 system），用后 Pi 会还原；`context_with_system` 才让扩展拥有完整 transcript（须保持 index 0 为 system）。
- `provider_stream_event`：每个解析后的 provider 流事件（只读，通知型，不持久化；慢 handler 会拖慢消费）。
- `user_bash`：返回 `undefined` 继续传递，最终落到本地执行；返回 `operations` / `result` 终止传播；handler 抛错会**阻断**命令。
- `turn_end` / `agent_before_settle` 可链式提议 `custom` / `custom_message` / `context_edit` / `compaction` 并返回 `continue: true` 请求一次额外模型请求（须自行设防死循环条件）。
- 错误策略：`tool_call` handler 抛错 → 阻断工具（fail-safe）；工具执行抛错 → 变成给模型的错误结果；Pi 报告扩展错误并尽量继续。
- 会话状态存放建议：跟分支走的工具状态 → 工具结果 `details`；不进模型上下文的持久数据 → `appendEntry()`；要进模型的自定义内容 → `sendMessage()`；跨会话数据 → 外部存储。

### 6.6 Pi Packages（分发生态）

```
my-pi-package/
├── package.json      # keywords: ["pi-package"]；可选 "pi": { extensions, skills, prompts, themes }
├── extensions/
├── skills/
├── prompts/
└── themes/
```

- 源类型：npm（`npm:...@版本`，钉版本）、git（`git:github.com/...@tag`）、URL（视为 git）、本地路径（不复制）。
- 命令：`pi install <source>`、`pi list`、`pi remove|uninstall <source>`、`pi update [--extensions|--models|--all|<source>]`、`pi config`；`--local/-l` 写项目设置；`-e <pkg>` 临时试用。
- 资源筛选：对象形式声明 `extensions` / `skills` / `prompts` / `themes` 数组，支持 `!pattern` 排除、`+path` 精确包含、`-path` 精确排除；`autoload: false` 让项目条目变成对个人包的「过滤增量」。
- 身份识别：npm 按包名、git 按去掉 ref 的仓库 URL、本地按绝对路径 —— 防止重复加载。
- 依赖规则：宿主提供的包（`@earendil-works/pi-ai`、`pi-agent-core`、`pi-coding-agent`、`pi-tui`、`typebox`）写进 `peerDependencies` 且 `"*"`，**不要**放进 `dependencies`（会造成类/注册表重复实例，Pi 会告警）。
- 生态规模：`pi.dev/packages` 显示 **5415 个包**（示例头部计数 `1-50 / 5415`），支持 extension / package / skill 分类与 npm 链接、仓库链接、一键安装命令。

### 6.7 会话与分享

| 命令 | 作用 |
|---|---|
| `/new` `/resume` `/name` `/session` | 新建 / 选择 / 命名 / 查看（文件、ID、消息数、token、成本） |
| `/tree` `/fork` `/clone` | 同文件内移动 / 从更早的用户消息派生新会话 / 复制当前分支到新会话 |
| `/compact [instructions]` | 手动压缩（可带聚焦指令） |
| `/import <path>` | 导入 JSONL 会话并续跑 |
| `/export [path]` | 导出 HTML 或 JSONL |
| `/share` | 上传并给查看链接（Radius 组织内可见，否则私有 GitHub gist；`PI_SHARE_VIEWER_URL` 可改基址） |
| `/copy` | 复制最后一条 assistant 消息 |
| `/bug` | 生成私有缺陷报告（可选不带 transcript、可选让模型总结；经 `radius.pi.dev` 上传或导出 zip） |

CLI 对等能力：`--continue/-c`、`--resume/-r`、`--session <path|id>`、`--session-id`、`--fork`、`--session-dir`、`--no-session`、`-n/--name`、`--export <input> [output]`。

### 6.8 终端 UI（TUI）

- 默认**全屏**（`tuiMode: "fullscreen"`，`"regular"` 保留终端 scrollback；`--tui-mode`）。
- 转录区显示提示、回复、工具调用/结果、错误；`Ctrl+O` 展开/折叠工具输出，`Ctrl+T` 显示/隐藏思考块。
- 编辑器：`Enter` 发送，`Shift+Enter` 换行，`Ctrl+G` 外部编辑器；`@` 搜索文件，`Tab` 补全路径；支持粘贴/拖入图片。
- 状态栏：工作目录、会话、模型、上下文用量、累计用量与成本；编辑器边框指示当前思考等级。
- 显示相关设置（节选）：`quietStartup`（含 `"header"` 半静默）、`fullscreenScrollbar`、`fullscreenCopyOnSelect`、`fullscreenWheelScrollLines`、`editorPaddingX`、`outputPad`、`autocompleteMaxVisible`、`showHardwareCursor`、`terminal.showImages` / `imageWidthCells` / `hyperlinks` / `images` / `trueColor` / `showTerminalProgress`、`images.autoResize` / `blockImages`、`markdown.codeBlockIndent` / `markdown.mermaid`（`off|final|streaming`）。
- 自定义：`ctx.ui` 提供对话框、通知、状态文本、widget、标题、编辑器访问、自定义组件；`ctx.ui.custom()` 用于需要自有渲染与输入的交互；`ctx.mode === "tui"` 与 `ctx.hasUI` 用于区分模式能力。
- `/hotkeys` 查看当前生效快捷键；键位可通过 `keybindings.json` 定制（详见 `keybindings.md`）。

### 6.9 安全与项目信任

- **信任门**：出现 `.pi/settings.json`、`.pi/mcp.json`、`.pi/{extensions,skills,prompts,themes}`、`.pi/SYSTEM.md|APPEND_SYSTEM.md`、或祖先目录的 `.agents/skills` 时，需要信任决定。仅有一个空的 `.pi` 目录不需要。
- **决策顺序**：`--approve` / `--no-approve` → 用户级/命令行扩展的 `project_trust` 事件（第一个返回 yes/no 的扩展拥有决定权）→ 保存的决定（`~/.pi/agent/trust.json`，就近生效）→ `defaultProjectTrust`（默认 `"ask"`，只能在 agent 目录设置）。
- **已声明的例外**：`sessionDir` 会在信任解析之前读取（为了定位会话）；非交互模式（print/json/rpc）不会弹信任提示。
- **边界外**：工具与扩展以 Pi 进程的 OS 权限运行，无内置沙箱；信任只控制加载哪些项目资源，**不是安全边界**。建议用容器/VM/专用账号隔离（`containerization.md`）。
- 其他加固：输出文件仅属主可读；OAuth 凭证文件 `mcp-auth.json`；`/share` 前审查会话内容；扩展可自行实现 `permission-gate.ts`、`protected-paths.ts`、`sandbox/`、`ssh.ts` 等模式（均在 `examples/extensions/`）。

### 6.10 自动化与集成

| 方式 | 入口 | 适用 |
|---|---|---|
| Print | `pi -p "..."`、管道 stdin | 脚本、一次性任务 |
| JSON 事件流 | `pi --mode json "..."` | 结构化消费单次运行 |
| RPC | `pi --mode rpc`（stdin/stdout JSONL） | 非 Node 语言、IDE、独立进程、自定义 UI |
| SDK | `createAgentSession()` 等 | Node/Bun 进程内深度集成 |

### 6.11 CLI 命令总览

```
pi [options] [--] [@files...] [messages...]
pi install | remove | uninstall | update | list | config
pi auth <check|print-api-key|print-bearer-token>
pi mcp <list|login|logout|add|remove>
```

主要选项组：模式（`-p/--print`、`--mode text|json|rpc`、`--export`）、模型（`--provider` `--model` `--api-key` `--thinking` `--models` `--list-models`）、会话（`-c` `-r` `--session` `--session-id` `--fork` `--session-dir` `--no-session` `-n`）、工具（`-t/--tools` `-xt/--exclude-tools` `-nbt/--no-builtin-tools` `-nt/--no-tools`）、资源（`-e/--extension` `-ne` `--skill` `-ns` `--prompt-template` `-np` `--theme` `--use-theme` `--no-themes` `-nc`）、提示与进程（`--system-prompt` `--append-system-prompt` `--tui-mode` `--verbose` `-a/--approve` `-na/--no-approve` `--offline` `-h` `-v`）。扩展可注册额外长选项。

### 6.12 设置总览（`settings.json`）

| 分组 | 关键项 |
|---|---|
| 模型与思考 | `defaultProvider` `defaultModel` `defaultThinkingLevel`(medium) `modelThinkingLevels` `thinkingBudgets` `enabledModels` `hideThinkingBlock` `showCacheMissNotices` `cacheWarming`(streaming) |
| 交互 | `steeringMode`(one-at-a-time) `followUpMode`(one-at-a-time) `externalEditor` `doubleEscapeAction`(tree) `treeFilterMode` `defaultProjectTrust`(ask，仅 agent 目录) |
| 工具 | `defaultTools`(read,bash,edit,write) `codemode.mode` `codemode.inlineBudget`(3000) |
| 会话与上下文 | `sessionDir`、`compaction.*`、`branchSummary.*` |
| 终端与显示 | `theme`(system) `quietStartup` `tuiMode`(fullscreen) `fullscreen*` `editorPaddingX` `outputPad` `autocompleteMaxVisible` `showHardwareCursor` `terminal.*` `images.*` `markdown.*` |
| 网络与重试 | `transport` `httpProxy` `httpIdleTimeoutMs` `websocketConnectTimeoutMs` `retry.*` |
| Shell | `shellPath` `shellCommandPrefix` `npmCommand` |
| 资源 | `packages` `extensions` `skills` `prompts` `themes` `enableSkillCommands`（内置扩展名：`builtin:mcp` `builtin:llama.cpp` `builtin:codemode` `builtin:tool-search`） |
| 更新/遥测/告警 | `collapseChangelog` `enableInstallTelemetry` `enableAnalytics` `warnings.anthropicExtraUsage` |

### 6.13 环境变量

| 变量 | 作用 |
|---|---|
| `AI_AGENT=pi`、`PI_CODING_AGENT=true` | 进程标记（CLI/RPC 入口设置，子进程继承；SDK 不自动设置） |
| `PI_SESSION_ID` / `PI_SESSION_FILE` / `PI_PROVIDER` / `PI_MODEL` / `PI_REASONING_LEVEL` | 注入 bash/powershell 工具 |
| `PI_CODING_AGENT_DIR` | 覆盖 agent 目录（默认 `~/.pi/agent`） |
| `PI_CODING_AGENT_SESSION_DIR` | 覆盖会话存储（`--session-dir` 优先） |
| `PI_PACKAGE_DIR` | 覆盖包目录（Nix/Guix store） |
| `PI_OFFLINE` / `PI_SKIP_VERSION_CHECK` / `PI_TELEMETRY` | 离线 / 跳过版本检查 / 遥测与归因头 |
| `PI_CACHE_RETENTION=long` | 扩展 prompt cache 保留 |
| `PI_SHARE_VIEWER_URL` / `PI_RADIUS_GATEWAY` | `/share` 基址 / Radius 网关 |
| `PI_HARDWARE_CURSOR` / `PI_HYPERLINKS` / `PI_IMAGE_PROTOCOL` / `PI_TRUE_COLOR` / `PI_TUI_ESC_TIMEOUT` | 终端能力覆盖 |
| `VISUAL` / `EDITOR`；`HTTP_PROXY` / `HTTPS_PROXY` | 外部编辑器；代理 |

---

## 7. 接口与协议

### 7.1 SDK（进程内）

```typescript
import { createAgentSession, SessionManager } from "@earendil-works/pi-coding-agent";

const { session } = await createAgentSession();
try {
  await session.prompt("What files are in the current directory?");
  console.log(session.getLastAssistantText());
} finally {
  session.dispose();
}
```

- `createAgentSession()` 返回 `AgentSession`：拥有一次对话、模型与工具、消息队列、压缩状态、扩展运行时。
- 状态读取：`session.messages`、`.model`、`.thinkingLevel`、`.systemPrompt`（只读，含尚未发送的变更）、`.getActiveToolNames()`。
- `SessionManager` 是**最终模型上下文的权威**（持久或内存）；`session.agent.state.messages` 赋值**不会**替换持久上下文。
- `prompt()` 处理扩展命令与 prompt templates 展开；运行中再发提示必须显式指定 steer 或 follow-up，否则拒绝；`steer()` / `followUp()` 返回 `"queued"` 或 `"handled"`。
- `abort()` 停止并等待空闲；`waitForIdle()` 只等待。
- 事件订阅：`session.subscribe(handler)`；`message_end` 为权威完整消息；需要「不会自动继续」时用 `agent_settled`。
- 可注入依赖：`modelRuntime` / `model` / `thinkingLevel` / `scopedModels` / `settingsManager` / `sessionManager` / `resourceLoader` / `tools` / `noTools` / `excludeTools` / `customTools` / `cwd` / `agentDir`。
- `AgentSessionRuntime` 增加 `newSession()` / `switchSession()` / `fork()` / `importFromJsonl()`；替换后旧的 `AgentSession` 订阅失效，必须重新绑定。
- SDK 会话**不加载**内置扩展：需要显式把 `createCodemodeExtension()`、`createToolSearchExtension()`、`createMcpExtension()` 放进 `DefaultResourceLoader` 的 `extensionFactories`，并调用 `session.bindExtensions()`。
- 官方 SDK 示例 14 个（`examples/sdk/01-minimal.ts` … `14-codemode-mcp.ts`），全部参与仓库类型检查。

### 7.2 RPC 协议

- 四类记录：stdin 的 **Command**、stdout 的 **response**、**session event**、双向的 **extension UI record**。
- 严格 JSONL 帧（每条一个 JSON + `\n`）；**不要用 Node `readline`**（它会把 `U+2028`/`U+2029` 当分隔符）；stdout 只放协议，诊断走 stderr。
- 命令可带任意字符串 `id`，响应回带同一 id；命令处理是异步的，客户端应按 id 关联而非顺序。
- 提示命令：`prompt`（可带 `images`；运行中必须给 `streamingBehavior: "steer" | "followUp"`）、`steer`、`follow_up`、`abort`、`clear_queue`、`new_session`、`get_state`、`set_model`、`set_steering_mode`、`set_follow_up_mode`、`bash`、会话与资源类命令等（完整清单见 `rpc-commands.md`）。
- `prompt` 的 `success: true` 只表示「已接受/排队/已处理」，`data.disposition ∈ {started, queued, handled}`；接受之后的失败通过事件流报告。
- 关闭：关闭子进程 stdin 请求有序退出；扩展也可通过 `ctx.shutdown()` 请求；Pi 在命令完成或 `agent_settled` 后完成关闭。

### 7.3 JSON 事件流

- 第一条记录是 session header；之后是 session events；一次性运行完退出。
- 流式重建：`message_update` 在线上**只发 delta**（去掉累积 `message` 与 `partial` 快照）——用 `contentIndex` 定位块，累积 `text_delta`/`thinking_delta`，在 `*_end` 用权威内容替换；`message_end.message` 替换整个部分消息。
- 工具事件用 `toolCallId` 关联；压缩事件 `compaction_start.reason ∈ {manual, threshold, overflow}`，`compaction_end` 给出 `result` 或 `aborted` 或 `errorMessage`，溢出恢复成功时 `willRetry: true`。

### 7.4 会话 JSONL 契约

见 §4.3；权威定义在 `session-format.md`、`message-types.md`，实现位于 `src/core/session-manager.ts`、`src/core/messages.ts`、`pi-ai/src/types.ts`、`agent/src/types.ts`。

消息角色：`system`（含 `sections` / `toolsAdded` / `toolsRemoved` / `replace`）、`user`、`assistant`（含 `provider` / `api` / `model` / `usage` / `stopReason` / `thinkingLevel`）、`toolResult`、`custom`、`branchSummary`、`bashExecution` 等。内容块：`text`（可带不透明 `textSignature`）、`image`（base64 + mimeType）、`thinking`（可带 `thinkingSignature`、`redacted`）、`toolCall`（`id` / `name` / `arguments` / `thoughtSignature?` / `namespace?`）。`Usage` 含 input/output/cacheRead/cacheWrite(/cacheWrite1h)/reasoning/totalTokens 与 cost。

---

## 8. 扩展点总表

### 8.1 结构图 8：扩展生命周期与事件

```mermaid
stateDiagram-v2
  [*] --> Load: 发现扩展(用户/项目/包/CLI -e)
  Load --> Trust: project_trust 事件(仅个人与命令行扩展可参与)
  Trust --> Factory: 工厂函数(可 async)
  Factory --> SessionStart: session_start
  SessionStart --> Input: input 事件
  Input --> BeforeAgentStart: before_agent_start(可改 sections/tools)
  BeforeAgentStart --> ModelStream: provider_stream_event
  ModelStream --> MsgStart: message_start
  MsgStart --> MsgEnd: message_end(可替换已完成消息)
  MsgEnd --> ToolCall: tool_call(可改参数/阻断)
  ToolCall --> ToolResult: tool_result(可改写结果)
  ToolResult --> TurnEnd: turn_end(可请求一次 continuation)
  TurnEnd --> BeforeSettle: agent_before_settle(最后可动作边界)
  BeforeSettle --> Settled: agent_settled(仅通知)
  Settled --> Idle: 等待下一次输入
  Idle --> Input
  Settled --> Shutdown: session_shutdown(幂等清理)
  Shutdown --> [*]
  ModelStream --> AutoRetry: auto_retry_*
  AutoRetry --> ModelStream
  TurnEnd --> Compact: session_before_compact / session_compact
  Compact --> TurnEnd
```

### 8.2 事件分类

| 类别 | 事件（节选） |
|---|---|
| 资源发现 | `resources_discover`、`project_trust` |
| 会话 | `session_start`、`session_shutdown`、`session_before_switch`、`session_before_fork`、`session_before_tree`、`session_tree`、`session_info_changed` |
| Agent/消息 | `agent_start`、`agent_end`、`agent_before_settle`、`agent_settled`、`turn_start`、`turn_end`、`before_agent_start`、`message_start`、`message_update`、`message_end`、`input`、`user_bash` |
| Provider | `provider_stream_event`、`before_provider_request`、`before_provider_headers`、`after_provider_response`、`model_select`、`thinking_level_select` |
| 工具 | `tool_call`、`tool_result`、`tool_execution_start/update/end`、`mcp_servers_change` |
| 压缩 | `session_before_compact`、`session_compact`、`session_compact_failed` |
| 缓存 | `cache_warming_decision` |
| UI | `ui_prompt_start` / `ui_prompt_end` 等 |

> 权威类型在 `src/core/extensions/types.ts`；导出符号已由 `dist/index.d.ts` 全量列出（如 `ToolExposure`、`ToolLoadout`、`ToolAnnotations`、`ExtensionCommandContext`、`MarkdownTransformer`、`EntryRenderer`、`MessageRenderer` 等）。

### 8.3 典型扩展可实现的能力（官网列出）

Sub-agents、plan mode、permission gates、path protection、SSH execution、sandboxing、MCP integrations、custom editors、status bars、overlays；仓库内 `examples/extensions/` 有 **50+ 示例**（含 `custom-compaction.ts`、`dynamic-tools.ts`、`truncated-tool.ts`、`todo.ts`、`hello.ts`、`jev-router.ts`、`debug-provider.ts` 等）。

---

## 9. Pi Durable（实验性 durable harness）

来源：`earendil.com/posts/pi-durable/`（与 Pi 1.0 同日发布）。

### 9.1 定义

> **Harness = 存储 + 并行运行一段或多段 LLM 对话所需的机械装置**，它提供模型可调用的工具以及工具运行的执行环境。

- **Conversation（对话）**：你与 agent 的交互，记录为 **transcript**。
- **Agent**：LLM + 设置（如 thinking level）+ 可调用工具。
- **Tool**：通过 **execution environment**（本机、远端 VM、内存沙箱）做事；每个对话可拿不同的工具集与环境。
- **Task**：harness 运行的一切都是 task，从调用模型到执行工具。

### 9.2 与 Pi coding agent 的关系

| | Pi coding agent | Pi Durable |
|---|---|---|
| 目标 | 在你的（远程）机器、终端里、由一个人驱动 | 跑在任何地方、多前端可达、无限长对话、抗灾难性故障、多人协同 |
| 角色 | 产品 | 构建任何 agentic 应用的**框架** |
| 共性 | 共享 `pi-ai` 等代码，以及极简与可塑的原则 | 同左 |
| 状态 | 1.0 稳定 | 实验性，API 可能变化 |

代码规模（不含测试）约 **15,000 行**（约 150k GPT token / 250k Claude token），其中存储后端约 3,000 行。

### 9.3 六大能力

| 能力 | 机制 |
|---|---|
| **任意处长期运行** | harness 打开在一个 **storage backend** 上；内置 memory / SQLite / JSONL，附一致性测试与基准。SQLite 与 JSONL 实现**不使用 Node API**，加薄适配即可跑在 Bun 或 Cloudflare Durable Object。一个进程独占一个 storage，其它客户端 attach。SQLite 下内存只保留 working set（活跃 transcript、live task、待提交 submission）。 |
| **抗崩溃** | 每一步都是 task，**推进前先写 checkpoint**。进程死后新进程打开同一 storage，找到未完成 task 从最后 checkpoint 继续：被切断的模型请求重发（部分答案留在 transcript 并标记 aborted）；安全可重放的 tool 调用重跑，否则告诉模型「被打断」并附已有输出；排队消息仍排队；`requestId` 保证 submission **恰好一次**。 |
| **多对话并发** | 一个 harness 并发跑任意多对话，保证一致。对话可从任意 transcript 点 **fork**，看到父级历史而不复制。每个对话各自保存 agent：模型、thinking level、所选扩展及激活工具、额外指令、execution environment 的 cwd。 |
| **扩展即一等公民** | 扩展 = 具名的 **system prompt sections + tools + hooks + tasks** 集合，注册到 registry；对话只存**名字**。 |
| **压缩（Compaction）** | 压缩本身是一个 task，**后台**进行：接近上限时后台摘要旧消息，摘要放在下一个 turn 边界；只有下一次请求确实装不下时对话才等摘要；provider 仍报太长则压缩后重试一次；可随时手动压缩并给指令；旧消息永不删除。`reset()` / `control: { handoff }` 可从一个交接说明开启新上下文（旧消息仍可 `search_history` 搜）。 |
| **可塑（Malleable）** | registry 在对话运行时可变：同名 install 一步替换；**正在跑的工具调用在旧代码上跑完，下一次调用用新代码**；对话只存扩展与工具名，重启后自动采用新进程安装的实现。 |
| **多人（Multiplayer）** | UI 需要的一切都是 committed state，任意多客户端可 attach 到任意对话：先拿当前视图（transcript、正在流式的答案、运行中的工具及输出、队列消息、agent、用量），之后只收变更。任何客户端都能 steer 或排队 follow-up。 |

### 9.4 关键构件

- **Execution environment**：内置 Node 执行环境（工具可访问本地文件）；接口很小，可换成远端执行环境（harness 在一台机器、工具在另一台）；`env` 函数按对话的 cwd 构造环境。
- **System prompt sections**：每个请求前重建；变更记录在 transcript 中变更发生的位置，重启/ fork 看到与模型当时完全一致的内容；支持对话中途变更 prompt/tool 的模型只发送增量，保住 prompt cache。
- **Tools**：每次调用是独立 durable task，**运行前先存 intent**；`replay: "safe"` 的调用崩溃后可重跑（如只读搜索），否则上报中断。工具能拿到 harness API：提交条目与文档、创建 task 与对话、与其它对话通信 —— 因此**subagent 只需几行代码**（tool 创建一个自己拥有的对话，给更小模型与指令，等它回答）。
- **Tool wrap**：`wrapTool(createBashTool(), ...)` 可装饰「最终胜出」的那个工具（无论它在哪个扩展里）。
- **Hooks**：可插入 task（包括内置的模型请求/工具调用/压缩 task）：请求前改写、阻断或改写工具调用、替换结果、让 run 继续、自行写摘要。hook 崩溃后可能重跑，所以要做决策的 hook 把决定存进 **memo**（随 task 存的小值，**首写胜出**）。多个扩展 hook 同一目标时按对话选择扩展的顺序组成 **chain**：`beforeTool` 依次传改写后的参数、第一个 block 终止；`afterTool` 传结果；`onYield` 在第一个「让 run 继续」的 hook 停止；观察型（如 `afterResponse`）总是全部执行；hook 抛错会上报且链继续（`beforeTool` 例外，抛错即阻断调用）。
- **Tasks**：内置「每模型请求 / 每工具调用 / 压缩」各一个 task；扩展自带 task 得到同样机械（每步 checkpoint、跨重启的定时器、可等待其它 task）。task 有 `phase`、`initial()`、`phases`、`abort()` 与 `version`（为持久化状态迁移留位）。等待子任务用 `{ status: "waiting", checkpoint, on: [...], policy: "failFast" }`；`runtime.outcomes()` 取结果。
- **Ownership tree（所有权树）**：task 与 conversation 构成一棵所有权树；**abort 自底向上**，每个 task 先清理自己的副作用，且只有它拥有的工作全部结束才算完成。**前台 task** 属于对话当前工作（Esc 会 abort 它及它拥有的一切，对话等它结束）；**后台 task** 属于对话但不属于当前工作（对话照常 idle，普通 abort 不动它；它自己或 `{ background: true }` 的 abort 仍能停止它）。
- **Documents**：应用状态（todo、plan、ticket、沙箱）以**类型化 JSON 文档**存在 transcript 旁边，**与 transcript 在同一次原子提交中变更**，因此状态永不与产生它的 transcript 冲突。每个文档声明 fork 时取什么：父级在 fork 点的值（`fork: "asOf"`）、当前值、还是全新值；`history: "rewindable"`；UI 可 `harness.documentState(...).subscribe(...)`。
- **客户端投影**：`viewState()` 取当前视图并可 subscribe；远端客户端可用 `watch()` 收到**每次提交的精确操作**（足够小，可走 socket），或用 `watchEvents()` 转成 coding agent 熟悉的事件（字节更多）。
- **打包**：`@earendil-works/pi-durable` 提供 `Harness`、`createRegistry`、`defineExtension` / `section` / `defineTool` / `defineTask` / `defineDoc` / `hook` / `wrapTool`，以及 `pi-durable/storage/{memory,sqlite,jsonl}`、`pi-durable/env/node`、`pi-durable/tools`（CodingTools：read/write/edit/bash）。

**结构图 9：Durable 的所有权树与崩溃恢复**

```mermaid
graph TB
  HARNESS["Harness（打开于某个 Storage）"]
  HARNESS --> ROOT["root conversation"]
  ROOT --> T1["task: model request"]
  ROOT --> T2["task: tool call (search_issues)"]
  ROOT --> T3["task: compaction (background)"]
  T2 --> SUB["conversation: subagent<br/>(ownership: task)"]
  SUB --> S1["task: model request"]
  SUB --> S2["task: tool call"]
  ROOT --> FORK["fork: Slack thread<br/>(ownerless)"]
  FORK --> F1["task: model request"]
  DOC["Documents<br/>todo / plan / sandbox<br/>同事务提交"]

  CRASH(["进程死亡"]) -.-> RESUME["新进程 Harness.open(同一 storage)"]
  RESUME --> SCAN["扫描未完成 task"]
  SCAN --> REPLAY{"tool replay 安全?"}
  REPLAY -->|safe| RERUN["从最后 checkpoint 重跑"]
  REPLAY -->|不安全| INFORM["告知模型『被中断』+ 已有输出"]
  SCAN --> REQ["重发被切断的模型请求<br/>部分答案标记 aborted"]
  SCAN --> SUBRES["subagent 对话同样续跑"]
```

### 9.5 示例与上手

- 阅读 `packages/durable/README.md`、**30+ 个 `packages/durable/test/examples`**；
- 参考 `packages/coding-agent/src/experimental/durable`（在 Durable 上的小型 coding agent）与 `src/experimental/vacation`（约 1300 行、大部分是 TUI 的度假规划 agent，TUI 组件借自 coding agent）。

---

## 10. 版本演进与生态

### 10.1 Changelog 要点

| 版本 | 日期 | 要点 |
|---|---|---|
| **1.0.3** | 2026-10-05 | Azure Foundry Chat Completions（`azure` provider 由 `azure-openai-responses` **更名**，首个模型 `azure/deepseek-v4-pro`）；codemode `image()` 同时把图片写入临时文件并在结果里给出路径；输出文件仅属主可读；`Home`/`End` 只移动编辑器光标，转录区首尾改为 `Ctrl+Home`/`Ctrl+End` |
| **1.0.2** | 2026-10-04 | （发布条目） |
| **1.0.1** | 2026-10-03 | Nix flake（`nix run github:earendil-works/pi/stable`）；MCP server 项目级覆盖（`.pi/mcp.json` 只改 enabled/exposure/toolExposure）；MCP CIMD（`oauth.clientRegistration: "cimd"`）；**任意工具**的 `pi.registerToolRenderer()`；Cloudflare Clef / Clef Flash 分类器；全局 npm 安装推荐迁移到 pi.dev 安装器（钉依赖）；Anthropic 中途新增/重定义的工具改为内联定义（保住 prompt cache）；移除 `npm-shrinkwrap.json` |
| **1.0.0** | 2026-10-01 | **默认全屏 TUI**（`tuiMode: "regular"` 保留 scrollback）；**精简 codemode**（默认工具 + codemode 下 GPT-5.6 请求约 5300 → 3300 token）；codemode **图像生成** `models.generateImages()`；`/login` 支持 Radius；Anthropic **copy code** 登录（浏览器在另一台机器）；MCP OAuth 加固（`oauth.authServerMetadataUrl`、RFC 9207 `iss`、按 server 存凭证、step-up 保留 scope）；`quietStartup: "header"` |
| 0.99.2 | 2026-09-30 | MCP 默认 `codemode` 暴露不再出现在 codemode 描述里、不再阻塞首次提示；`oauth.clientName`；`"auth": { "provider": ... }`；`/reload` 会启用新加入 `defaultTools` 的工具 |
| 0.99.1 | 2026-09-29 | GPT-6.1 Sol（`gpt-6.1-sol`），成为 OpenAI Codex 默认模型 |
| 0.99.0 | 2026-09-29 | （条目被截断，未纳入本文件） |

### 10.2 生态规模与热门包（2026-10-05 抓取）

`pi.dev/packages` 顶部计数：**5415 个包**（`1-50 / 5415`）。热度前列（按站点显示的月下载量）：

| 包 | 类型 | 说明 |
|---|---|---|
| `pi-mcp-adapter` | extension | MCP 适配器 |
| `billion-context` | package | 上下文压缩，小上下文窗口也能长会话 |
| `pi-web-access` | extension | 网页搜索、URL 抓取、GitHub 克隆、PDF 提取、YouTube 与本地视频理解 |
| `pi-subagents` | package | 单 agent 委派与脚本化多 agent 工作流 |
| `@juicesharp/rpiv-ask-user-question` | extension | 结构化问卷（模型向用户提问） |
| `@langfuse/pi-observability-plugin` | extension | Langfuse 可观测性（prompt / turn / generation / tool call 追踪） |
| `@juicesharp/rpiv-todo` | extension | 模型 todo 列表，live overlay，跨 `/reload` 与压缩存活 |
| `pi-mcp-extension` | extension | 连接任意 MCP server |
| `pi-lens` | extension | 实时代码反馈：LSP、linter、formatter、类型检查、结构分析 |
| `pi-powerline-footer` | extension | Powerline 风格状态栏 |
| `pi-claude-bridge` / `@langchain/langsmith-pi-extension` / `@plannotator/pi-extension` / `pi-background-tasks` | 多种 | 以 Claude Code 为 provider、LangSmith 集成、计划评审、后台任务等 |
| `bigpowers` / `@dietrichgebert/ponytail` | skill | 方法论类技能包 |

> 注：`pi-lens`、`ask_user_question`、`todo`、`archify` 等正是本会话环境里实际加载的扩展/技能形态 —— 说明「扩展即能力」的设计在真实使用中生效。

---

## 11. 结构图汇总（纯 Mermaid，便于复用）

### 11.1 全景一页图

```mermaid
graph TB
  subgraph SURFACE["Surface"]
    TUI["Interactive TUI"]
    PRINT["Print"]
    JSONM["JSON"]
    RPCM["RPC"]
    SDKM["SDK"]
  end
  subgraph CORE["pi-coding-agent 1.0.3"]
    AS["AgentSession"]
    SM["SessionManager (树)"]
    EXT["Extension Runtime"]
    TOOLS["Tool Pipeline"]
    CMP["Compaction"]
    RES["Resource Loader"]
    PKG["Package Manager"]
    MODELS["Model Runtime / Registry"]
  end
  subgraph BENEATH["Runtime"]
    AI["pi-ai"]
    AG["pi-agent-core"]
    TUIp["pi-tui"]
    CMp["pi-codemode (QuickJS)"]
    MCPp["pi-mcp"]
    CH["chord"]
  end
  subgraph WORLD["External"]
    PROV["15+ 提供商 / 模型"]
    MCPS["MCP Servers"]
    FS["文件系统 / Shell"]
    NPM["npm / git 包"]
    PIG["pi.dev 目录 (5415 包)"]
  end
  TUI --> AS
  PRINT --> AS
  JSONM --> AS
  RPCM --> AS
  SDKM --> AS
  AS --> SM & EXT & TOOLS & CMP & RES & MODELS
  RES --> PKG --> NPM --> PIG
  MODELS --> AI --> PROV
  AS --> AG
  TOOLS --> FS
  EXT --> MCPp --> MCPS
  AS --> CMp
  TUI --> TUIp
  AS --> CH
```

### 11.2 一次请求的完整数据流（含扩展与压缩介入点）

```mermaid
flowchart TB
  IN["用户输入 / RPC prompt / SDK prompt()"]
  IN --> HANDLED{"扩展命令 或 input 事件处理?"}
  HANDLED -->|是| DONE["直接处理，不开 run"]
  HANDLED -->|否| Q["进入队列 / 追加到活动分支"]
  Q --> BEFORE["before_agent_start<br/>改 sections / tools / guidelines"]
  BEFORE --> BUILD["装配：system prompt + 分支 + 工具声明 + skills 摘要"]
  BUILD --> PCHECK{"contextTokens > contextWindow - reserveTokens?"}
  PCHECK -->|是| COMPACT["压缩（session_before_compact → 摘要 → CompactionEntry）"]
  COMPACT --> SEND
  PCHECK -->|否| SEND["发送请求（before_provider_request / provider_stream_event）"]
  SEND --> STREAM["流式 assistant 内容"]
  STREAM --> MEND["message_end"]
  MEND --> TCALLS["工具调用（可并行）"]
  TCALLS --> TRES["tool_result → 记录"]
  TRES --> TE["turn_end（可 continue: true）"]
  TE --> MORE{"还有工具结果 / 队列消息?"}
  MORE -->|是| SEND
  MORE -->|否| BS["agent_before_settle"]
  BS --> SETTLED["agent_settled"]
  SETTLED --> IDLE["空闲等待"]
```

### 11.3 工具暴露决策树

```mermaid
flowchart TD
  START["工具已注册"] --> Q1{"exposure?"}
  Q1 -->|direct| A1["激活时声明给模型<br/>激活时可被脚本调用"]
  Q1 -->|model-only| A2["激活时声明给模型<br/>永不被脚本调用"]
  Q1 -->|codemode| A3["不声明<br/>注册即可被脚本调用<br/>codemode 描述中列出（受 inlineBudget 限制）"]
  Q1 -->|deferred| A4["不声明<br/>tool_search 命中后在下一次请求声明"]
  Q1 -->|hidden| A5["注册但不可达"]
  A3 --> NS["namespace 分组<br/>describeNamespace() 读 instructions"]
  A4 --> NS
  A1 --> ANN["annotations 供权限扩展决策"]
  A2 --> ANN
```

---

## 12. 本地索引与术语表

### 12.1 关键文件速查

| 想了解 | 看这里 |
|---|---|
| 工具定义 | `src/core/tools/*.ts` |
| 会话树与条目格式 | `src/core/session-manager.ts`、`docs/session-format.md` |
| 压缩 | `src/core/compaction/*`、`docs/compaction.md` |
| 扩展类型与事件 | `src/core/extensions/types.ts`、`docs/extensions.md` |
| SDK 公共 API | `dist/index.d.ts`、`src/core/sdk.ts` |
| 模式入口 | `src/modes/{interactive,print,json,rpc}` |
| 内置扩展 | `src/extensions/{codemode,mcp,tool-search}` |
| 主题 | `src/modes/interactive/theme/theme-schema.json` + 主题 JSON |
| 示例 | `examples/extensions/`（50+）、`examples/sdk/`（14）、`examples/rpc-client.ts` |

### 12.2 术语表

| 术语 | 含义 |
|---|---|
| Harness | 智能体外壳：存储 + 并行跑对话 + 提供工具与执行环境 |
| Session | 一次会话的持久记录（JSONL，条目成树） |
| Branch / Leaf | 树中的一条路径 / 当前端点；活动分支提供模型历史 |
| Turn | 一次 assistant 响应 + 其工具调用与结果 |
| Run | 一次低层 agent 运行（`agent_start` → `agent_end`） |
| Settled | 不会再有自动工作（重试/压缩恢复/队列） |
| Steering / Follow-up | 运行中插入的纠偏消息 / 等完成后执行的消息 |
| Compaction | 摘要旧消息以回收上下文（原始条目保留） |
| Branch summary | `/tree` 切分支时对被放弃路径的摘要 |
| Exposure | 工具对模型的可达等级：direct / model-only / codemode / deferred / hidden |
| Codemode | 在 QuickJS 沙箱里写脚本调用工具与模型 |
| Preamble / Sections | system prompt 的命名片段，变更以增量记录 |
| Virtual model | 可选择、按请求路由到物理模型的模型 |
| Classifier / Image model | 非对话模型：类型化问答 / 图像生成 |
| Pi Package | 打包 extensions + skills + prompts + themes 的 npm/git/本地单元 |
| Project trust | 是否加载项目提供的受保护资源（非安全边界） |
| Pi Durable | 面向长期运行、抗崩溃、多前端的实验性 harness 框架 |

---

## 附：本文档的证据边界

- **已直接读取**：pi.dev、pi.dev/packages、pi.dev/changelog、earendil.com/posts/pi-durable；本机 `package.json`、`dist/index.d.ts`、`docs/` 下的 `index` `how-pi-works` `usage` `cli` `settings` `sessions` `models` `providers` `sdk` `mcp` `codemode` `extensions` `skills` `prompt-templates` `themes` `packages` `configuration` `security` `slash-commands` `environment-variables` `session-format` `compaction` `rpc` `rpc-commands` `json` `virtual-models` `message-types` 及 6 个依赖包的 `package.json` 描述。
- **由交叉引用确认存在、未逐篇精读**：`keybindings.md` `tui.md` `custom-provider.md` `cli-integration.md` `llama-cpp.md` `shell-aliases.md` `terminal-setup.md` `windows.md` `tmux.md` `termux.md` `containerization.md` `rpc-extension-ui.md` `quickstart.md`。
- **本机安装包中不存在**（属上游仓库 `packages/` 目录）：`packages/durable`、`src/experimental/durable`、`src/experimental/vacation`；其能力描述来自官方博文。
- 版本号、默认值等与本机 1.0.3 一致；更高版本可能不同，权威以 `pi --help` 与 `docs/` 为准。
