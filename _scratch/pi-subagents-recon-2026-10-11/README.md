# pi-subagents × PiPocket 团队协作可行性侦察（2026-10-11）

> **问题（用户）**：本机 pi 已装 `pi-subagents`（参考本机文件 + <https://pi.dev/packages/pi-subagents>），
> 探查 **PiPocket（本项目）能否实现真正的团队协作**。
> **方法**：① 读本机安装的包（源码/文档/manifest）；② 抓 pi.dev 包页；③ **零 token RPC 实测**（本机 pi 1.1.0 + 扩展，
> 只发 `get_commands` 与扩展命令 `/subagents-doctor`，隔离 agent 目录、不发任何模型 prompt）；④ 对照本项目引擎/沙盒/UI 现状。
> **证据脚本与输出**：本目录 `probe_rpc.mjs` / `probe_doctor.mjs` / `probe_rpc.out.txt` / `doctor_report.txt`。

---

## 0. 结论（TL;DR）

| 层 | 能做吗 | 结论一句话 |
|---|---|---|
| **L1 前台子代理（真委派）** | ✅ **有条件可行** | pi-subagents 的子代理是**同进程内**的 pi 子会话（`createAgentSession`），无需新进程、无需 git；**前置 = 先修 ISSUE-098（jiti）**，然后 App 内 `pi install npm:pi-subagents` 即可。 |
| **L2 App 级团队 UX（面板/控制/成本）** | ✅ 可行（属新功能） | 现有 `extension_ui` 已能收 `setWidget`（`subagent-async` widget 实测上屏）+ RPC 进度帧；要做团队看板/停止/steer 需新入口（UI 冻结只允许增量），**需用户拍板**。 |
| **L3 后台异步 + worktree 隔离** | ❌ 当前不可行 | 三重硬阻塞：`spawn("node")`（Android 无 node，私有目录 SELinux 拒 exec）、宿主 peer 包缺 `node_modules`、上游只验证 Linux x64 独立版；worktree 需 git（本项目沙盒无 git，ISSUE-047）。 |
| **政策** | ⚠️ 需用户改口径 | **D16 ③「多会话并行：明确不做」**（理由「pi 是单 runtime」）与 **R17 判「pi-subagents 不装」** —— L1 与之是否冲突需拍板（见 §7）。 |

**INFERENCE　推断**：L1 的「子代理」与 D16 ③ 的「多会话并行」**不是同一件事**——L1 是同一 pi 进程内的子会话（父会话仍是唯一前台会话，App 仍是单引擎单会话视图），D16 ③ 针对的是「多会话并行」这一 App 侧形态；但 R17 当年正是把 `pi-subagents` 归入 D16 ③，**是否放宽属用户决定**（可推翻方式：用户明确「L1 不属于 D16 ③」或修订该决策）。

---

## 1. 本机安装事实（FACT）

| 项 | 值 | 来源 |
|---|---|---|
| 本机 pi | `F:\Pi`，`pi 1.1.0`（npm 包形态：`node <pi>/dist/bundle/cli.js`） | `F:\Pi\pi.ps1`、`pi-coding-agent/package.json:version` |
| 已装包 | `npm:pi-subagents`（用户级，`~/.pi/agent/settings.json.packages`） | `C:\Users\12648\.pi\agent\settings.json` |
| 包版本/许可 | **0.77.0**，MIT，作者 Nico Bailon，**11.4 MB**，5 deps + 5 peers | `pi-subagents/package.json`；pi.dev 包页 |
| 包形态 | **pi 扩展包**：`pi.extensions=["./index.js"]` + `skills/` + `prompts/` | `pi-subagents/package.json` |
| 依赖 | `jiti@2.7.0`、`undici`、`yaml`、`acorn`、`@js-temporal/polyfill`；peer：`pi-agent-core`/`pi-ai(>=0.86.1)`/`pi-coding-agent`/`pi-tui`/`typebox`（均 optional） | 同上 |
| **jiti 实际布局** | `@earendil-works/pi-coding-agent/node_modules/jiti`（**嵌套在 pi 包内**） | 本机递归查找实测 |
| 本机注册命令 | **20 个**（`/subagents`、`/subagents-doctor`、`/subagents-fleet`、`/subagent-cost`、`/subagents-steer`、`/prompts` 系…） | `src/**` grep `registerCommand` |
| 能力面 | 前台/后台子代理、并行 fan-out、workflow 脚本、watchdog、missions/schedules、FleetView、intercom、外部 CLI 代理（claude-code/codex/cursor）、Herdr、tmux/Orca | `README.md`、`docs/*.md` |

## 2. 外部资料（FACT，pi.dev 抓取成功）

- 包页：`Version 0.77.0`、`Published Oct 10, 2026`、`Downloads 622.1K/mo · 120.4K/wk`、`Author nicopreme`、`License MIT`、`Size 11.4 MB`、
  manifest = `{skills, prompts, extensions}`；安装即 `pi install npm:pi-subagents`。
- README 原文：「Pi is the parent session. A subagent is a focused child Pi session with its own job.
  **Foreground children run as sessions inside the parent Pi process** and stream in the conversation.
  **Background children run as sessions inside a detached runner process**」。
- **支持边界（`docs/standalone-background.md:3`）**：「Supported standalone target: **official Pi 0.86.1, Linux x64**…
  Other versions, operating systems, architectures and packagers are **outside the fully validated support target**」；
  Windows 仅「experimental」。**全文无 Android 提及**（grep 0 命中）。

## 3. 运行时机制（FACT，源码级）

1. **前台子会话 = 同进程**：`src/runs/shared/child-session.js:9-17` 注释原文
   「A child is a pi `AgentSession` created **inside the process that owns it**: the parent pi process for foreground children,
   the detached runner process for background children」；默认实现包装 pi 包的 `createAgentSession`。
2. **后台异步 = 另起 runner 进程**：`src/runs/background/async-execution.js:440` `const command = binaryHost ?? nodeExecutable;`
   → `:521 spawn(command, args, …)`；`command` 来自 `resolveNodeExecutable()`（`shared/node-executable.js:16-20`）：
   `process.execPath` 的 basename 必须是 `node/node.exe/nodejs`，否则返回**裸 `"node"`**。
3. **后台还要求宿主 peer 包**：`:429-432` 用 `resolveHostPeerAliases(piPackageRoot)`（`runner-aliases.js:134-156`）
   逐个在 `piPackageRoot/node_modules/...` 找 `pi-coding-agent`/`pi-agent-core`/`pi-ai/…`/`pi-tui`/`typebox`/`chord`，
   缺任一即报错 `Background children require the host npm package … does not provide …`。
4. **worktree 隔离需 git**：`docs/agents.md:68,283,472`（隔离子代理用 Git worktree / `lane` 记录 merge；`pi-subagents never clones, pulls, or checks out`）。
5. **外部 CLI 代理/Herdr/tmux/Orca/FleetView/OSC**：TUI/桌面特有，与 RPC 宿主无关（`docs/observability.md`、`docs/configuration.md:215`）。
6. **成本面**：spawn budget 默认 unlimited、fan-out 上限 64（doctor 实测），每个子代理是一次完整 pi 会话（真实 token）。

## 4. 零 token RPC 实测（FACT，本轮新增）

命令（隔离 agent 目录 + `--no-session`，**不发 prompt**）：

```
node <pi>/dist/bundle/cli.js --mode rpc --no-extensions --no-skills --no-prompt-templates \
  --extension ~/.pi/agent/npm/node_modules/pi-subagents/index.js --approve --no-session
→ {"type":"get_commands"}
```

结果（`probe_rpc.out.txt`）：

- `get_commands` **success=true，共 19 条命令，其中 17 条为 subagent 命令**
  （`subagents`, `subagents-doctor`, `subagents-fleet`, `subagent-cost`, `subagents-steer`, `subagents-stop`, `subagents-models`, …）；
- 启动帧含 **`extension_ui_request`**（扩展 UI 通道；App 已在 `extension_ui.dart` 处理该类型）。

第二探针（`probe_doctor.out.txt` / `doctor_report.txt`）：把 `/subagents-doctor` 当作 `prompt` 帧发出 ⇒
`prompt response success=true`，帧序列 = `extension_ui_request(setWidget widgetKey=subagent-async)` + `message_start/message_end` + `response`，
**无任何模型调用**（隔离目录无凭证、stderr 空）。doctor 报告（本机 Windows npm 宿主）摘要：

```
Runtime: async support: available
Discovery: agents: total 13 (builtin 13)  skills: total 5 (user 5)
Spawn budget: unlimited      Run fan-out budget: 64 (default)
Permission system: subagent process: no
Intercom bridge: active (supervisor channel available)
```

⇒ **扩展命令可经 RPC 零成本执行**；`/subagents-doctor` 正是移动端「体检」入口。

### 4.5 ISSUE-098 修法验证（FACT，本机同一个 pi 1.0.4 bundle，零 token）

脚本 `probe_pi104_jiti.mjs`（用 `pi.tgz` 解出的 **pi 1.0.4** bundle 直接跑，扩展 = `pipocket/fixtures/uidemo2.ts`）：

| 场景 | 结果 |
|---|---|
| A：pi 1.0.4 原样 | ❌ 逐字复现设备故障：`Failed to load extension … Cannot find module 'jiti'`，require stack = `pi-apk/dist/bundle/chunks/jiti-static-loader-**E6ANQD5T**.js`（**与手机端同一 chunk 哈希**） |
| B：同一 pi 1.0.4 + `NODE_PATH=<含 jiti@2.7.0 的 node_modules>` | ✅ **扩展加载成功**：`get_commands success=true total=1 has_uidemo2=true`，stderr 空 |

**INFERENCE　推断**：ISSUE-098 可以用**注入 `NODE_PATH`**（指向含 `jiti/` 的目录，如安装任一依赖 jiti 的包后的 `<pihome>/npm/node_modules`）修掉，**无需重打 pi 资产**；
App 的 `engine_service.dart:294-313` 已有 `extraEnv` 注入通道。备选修法（上游布局）= 把 `node_modules/jiti` 补进 `pi-apk`。
同时该实验证明 **pi 1.0.4 本身具备加载扩展的能力** ⇒ 「团队协作」不必先升引擎（1.0.4 vs 1.1.0 的 API 面仍待设备实测）。
输出：`pi104_jiti_experiment.md`。

## 5. PiPocket 侧逐项可行性矩阵

| 环节 | 现状（证据） | 判定 |
|---|---|---|
| **扩展装载器（jiti）** | App `pi-apk/package.json` **声明 `jiti@2.7.0`**，但 `pi.tgz` 无 `node_modules/jiti`；任何扩展加载即 `Cannot find module 'jiti'` → 引擎崩溃循环（**ISSUE-098**）。**本轮本机实验已证两条修法**（见 §4.5） | ❌ **硬前置**（修法已验，代价小） |
| 引擎版本 | App 内置 **pi 1.0.4**；本机 1.1.0；扩展 peer 只要求 `pi-ai>=0.86.1`（无上限） | ⚠️ 需设备实测；必要时升资产（有 ISSUE-079 先例） |
| 安装通道 | App「设置 → 安装」= `pi install npm:pi-subagents`（内置 npm，落 `<pihome>/npm`；F6 确认框已有安全提示） | ✅ 现成（需网络 + 装载器修好） |
| RPC 命令 | App 已用 `get_commands` 缓存并转发 `/命令`（ISSUE-056 E17） | ✅ 现成（`/subagents-doctor` 等零成本可用） |
| 进度上屏 | App `extension_ui.dart:165-192` 已解析/存储 `setWidget(widgetLines, placement)`；引擎页扩展卡订阅刷新（ISSUE-065） | ✅ 现成（`subagent-async` widget 可显示） |
| **前台子代理** | 同进程 `createAgentSession`；宿主包根 = `pi-apk`（`package.json`+`dist/index.js` 均在） | ✅ 可行（装包后实测确认） |
| **后台/异步** | 需 `spawn("node")`（Android 无 node；私有目录文件被 SELinux 拒 exec，`engine_service.dart:199-205` 已记录 ISSUE-048 NO-GO）＋ 需宿主 `node_modules` 下 6 个 peer 包（pi-apk 无 node_modules）＋ 上游仅验证 Linux x64 | ❌ **判定不可行（当前）** |
| worktree 隔离 | 需 git；沙盒无 git（ISSUE-047） | ❌ 不可用（改用共享 cwd + 单写者纪律） |
| 外部 CLI 代理 / FleetView / tmux | 需 claude/codex/cursor CLI、终端能力 | ❌ 不适用 |
| 团队 UX（看板/停止/steer/成本） | 静态「团队」胶囊（`ui/chat.dart:1381-1418`，数据来自 `chat_page.dart:1851`）；无运行态面板 | ⚠️ 新功能；UI 冻结下只允许增量入口，需拍板 |
| 成本 | 每个子代理 = 完整会话（真实 token）；预算/上限可配（doctor: fan-out 64，可改 config） | ⚠️ 需产品口径：显式提示 + 上限 + 成本可见 |

## 6. 政策前置（必须用户拍板）

- **D16 ③**：`DECISIONS.md:216-223`「**多会话并行：明确不做**」，理由原文「pi 是单 runtime，架构上不支持」；
  Consequence 要求「相关需求再次出现时，先引用本条决策，不要重新评估」。
- **R17**：`RESEARCH.md:83` 已把 `pi-subagents` 归入 D16 ③ 判「不装」。
- **本轮新证据**改变了其中一个前提：pi 虽**不内置** sub-agents（功能书 §「不内置 sub-agents（用 `examples/extensions/subagent/` 或 `pi-subagents` 包）」），
  但其扩展 API **支持在同进程内创建子 AgentSession** ⇒ 「多智能体」不必等于「多会话并行/多引擎」。
- 因此需要用户在下列选项中选一个（**这是本轮唯一需要拍板的事**）：

| 选项 | 含义 | 代价 |
|---|---|---|
| **A（推荐先做 L1）** | 认定 L1（同进程前台子代理）**不属于** D16 ③；仅放开「子代理委派」，后台异步/worktree 仍不做 | 修 ISSUE-098 + 装包 + 设备实测；UI 不动（先用对话 + 现有 widget） |
| **B（L1+L2）** | A + 新建「团队」页（运行态/停止/steer/成本） | 额外 UI/产品工作量（新入口、RPC/artifacts 数据面、成本提示），需设计冻结例外 |
| **C（维持现状）** | 维持 R17「不装」 | 团队协作不做；只把本轮研究归档，ISSUE-098 仍应修（与团队无关：任何扩展都崩） |

## 7. 落地路线（选 A/B 后）

- **阶段 0（前置，必须）**：修 **ISSUE-098** —— 按本机布局给 pi 资产补 `node_modules/jiti@2.7.0`（或引擎 env 注入 `NODE_PATH=<pihome>/npm/node_modules`，
  `engine_service.dart:294-313` 已支持 `extraEnv` 注入）；验收 = 登记任意扩展后引擎不再崩溃、`get_commands` 可见扩展命令。
- **阶段 1（L1，零/低成本验证）**：App 内 `pi install npm:pi-subagents` → 重启引擎 → **零成本**跑 `/subagents-doctor`、`/subagents-models`
  （回执截图 + 引擎页 `扩展 ×1`）⇒ 证明装载/命令/widget 三链路通。再让模型做 **1 次真实 `scout`**（只读侦察，1 次调用，成本可见）验证「真委派」。
- **阶段 2（L1 稳定）**：固化移动端口径：只允许前台子代理；`isolation: none` + 共享 cwd 单写者；并行仅限只读（scout/reviewer/oracle）；
  配置 fan-out 上限与预算；把 `/subagents-stop`、`/subagents-steer` 作为逃生门。
- **阶段 3（L2，可选）**：团队页（运行态列表 / 结果卡 / 成本 / 停止）。
- **验收判据（阶段 1）**：① 引擎页显示 `扩展 ×1 / 扩展命令 ×N`；② `get_commands` 含 17 条 subagent 命令；
  ③ `/subagents-doctor` 回执可见（含 `async support: unavailable` 属预期）；④ 1 次 `scout` 子代理返回结果且父会话统计条 token 增加可解释；
  ⑤ 全程无崩溃、退出后设备还原。

## 8. 风险与边界

- **供应链**：扩展=可执行代码、与引擎同权限（R17 §3 已记录）；安装确认框已有安全提示（ISSUE-086）。
- **成本**：子代理是真实计费调用；默认 budget unlimited ⇒ 移动端必须显式提示与上限（否则用户可能一觉醒来账单变厚）。
- **Android 未验证**：上游文档无 Android；阶段 1 的实测是唯一判据（本报告的下限是「装载/RPC/命令」已证，「子会话真实运行」待设备实测）。
- **引擎版本**：1.0.4 是否满足 0.77.0 全部 API 面未知（32 个 `pi.*` API 未逐一比对 1.0.4 d.ts；`pi.tgz` 未含 `index.d.ts`）。
- **UI 冻结**：L2 需新增入口，按 D21/冻结判据属「不改令牌语义的增量」，但仍需用户同意。

## 9. 未验证 / UNKNOWN（不得当结论）

- **UNKNOWN**：pi 1.0.4 上 pi-subagents 能否**完整加载**（API 面/行为差异）——判据 = 阶段 1 的设备实测（`扩展 ×1` + 17 命令 + doctor 回执）。
- **UNKNOWN**：Android 上**前台子代理**创建子会话是否受沙盒限制（路径/权限/内存）——判据 = 阶段 1 的 1 次真实 `scout`。
- **UNKNOWN**：`NODE_PATH` 注入能否让 pi 1.0.4 的 ESM/CJS 装载器找到 jiti（ISSUE-098 备选修法）——判据 = 设备 A/B 实验。
- **UNKNOWN**：后台异如何在 Android 上被绕开（若有上游 `runnerLaunchers`/`PI_SUBAGENT_PI_BINARY` 等钩子）——本轮未找到无需改码的路径。

## 10. 证据索引（本目录）

| 文件 | 内容 |
|---|---|
| `probe_rpc.mjs` / `probe_rpc.out.txt` | RPC 装载实测：19 命令 / 17 subagent 命令 / extension_ui_request |
| `probe_doctor.mjs` / `probe_doctor.out.txt` / `doctor_report.txt` | `/subagents-doctor` 经 RPC 执行 + 报告原文（async available、13 agents、fan-out 64…） |
| 本机包 | `C:\Users\12648\.pi\agent\npm\node_modules\pi-subagents\`（package.json / README / docs/ / src/） |
| pi.dev | <https://pi.dev/packages/pi-subagents>（0.77.0 / 11.4MB / MIT / 622K 月下载） |
| 本项目侧 | `pipocket/app/lib/engine_service.dart:190-217,294-313`、`extension_ui.dart:165-192`、`ui/chat.dart:1381-1418`、`DECISIONS.md:216-223`、`RESEARCH.md:72-88`、`pipocket/issues/ISSUE-098.md` |
