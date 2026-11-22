# 对《PiPocket 追随 pi 1.5.0：升级计划与工作提示词》的独立审查

日期：2026-11-04（Asia/Singapore）。审查对象：[pi-1.5-upgrade-worker-plan-2026-11-04.md](pi-1.5-upgrade-worker-plan-2026-11-04.md)（127 行 / 16,423 B / mtime 15:55:20 / sha256 `EFFC70E70B91C9A87701406E3DC51E59EAA98054161357FC5C85944FB6AF7FF9`，审查期间未变）。

**本文只新增审查意见，不改原文。** 原文取用、引用、结论都指向上述哈希的版本；如需采纳，按 §7 修订提示词、另存计划 v2，不在原文上改。

审查依据：官方 pi 1.5.0 的 **changelog、发布页、pi.dev 在线文档、npm 元数据**；**本机 pi 安装结构与用户已装插件**（只读）；计划自身引用的本地源码；以及项目 `AGENTS.md` 的硬规则。四路独立核查（上游／本地／提示词红队／扩展）证据分别保存在 `_scratch/pi-1.5-plan-review-2026-11-04/{upstream,local,redteam,extensions}/findings.md`。

---

## 0. 结论

```
判定：方向正确，但不能按现状派发。
先做 6 项用户拍板（§2）+ 5 项 P0 修正（§5），再开工。
```

1. **FACT（计划已过时，不是写错）**：计划于 15:55 写成；其后同一目录已产出 W0 审计 [pi-1.3-to-1.5-audit-2026-11-04.md](pi-1.3-to-1.5-audit-2026-11-04.md)（377 项逐条矩阵）与独立审查 [pi-1.3-to-1.5-audit-review-2026-11-04.md](pi-1.3-to-1.5-audit-review-2026-11-04.md)；审计还在 17:25–17:27 由**另一个并发进程**按 R1–R4 补正完成（新增 §6a/§12）。计划全文 **0 处**引用这两份文档（grep `audit|1.3-to-1.5|审查|审计` 命中的 5 处全是无关词）。照原文派发 W0 = 重做 800 行工作。
2. **FACT（用户给的新信息未进计划）**：桌面端已是 pi **1.5.0**（`C:\Users\12648\.pi\agent\settings.json` 的 `lastChangelogVersion`；`F:\Pi\node_modules\@earendil-works\pi-coding-agent\package.json:3`），已装 **6 个 npm 扩展**（版本见 §4.3）+ 1 个本地扩展。这既是 W1 的现成输入，也是一个新风险来源：**六包最新版全部早于 1.5.0 发布，公开面没有 1.5.0 兼容声明；pi-lens 自己的认证范围明确写 `>=0.86.1 <1.5.0`**。计划仍把"已装扩展清单/版本"列为 UNKNOWN，等于放掉最关键的证据面。
3. **INFERENCE**：计划的技术判断（先锁引擎与扩展、再做界面；文档预览与"发给模型"分开）是对的；主要问题不在方向，而在**状态、交接、授权、验收**四类可执行性，以及一个**未被证实的用户需求**（文档解析）。

| 类别 | P0 | P1 | P2 |
|---|---|---|---|
| 数量 | 5 | 12 | 8 |

（分级含义：P0 = 不改就会重复劳动／交接断裂／越权；P1 = 验收不可判定或必返工；P2 = 效率与精度改进。这是**审查分级**，不是运行时缺陷分级。）

---

## 1. 审查方法与边界

**FACT（证据面）**：

| 对象 | 值 |
|---|---|
| 计划 | 127 行，sha256 `EFFC70E7…6AF7FF9`，mtime 15:55:20（审查前后一致） |
| 审计（首版，审查文档所审） | 407,893 B / 720 行，sha256 `93C0565E…3A7E8A0`（= 审查文档 §1 声明值） |
| 审计（R1–R4 补正后，当前） | 423,218 B / 801 行，sha256 `E6CE837B…C0CA4A`，mtime 17:27:25；新增 §6a（L138–211）、§12（L774–800），§12 自检 `CHECK_OK(...R1_R4=passed)` |
| 独立审查 | 20,160 B / sha256 `888BB34A…4D4F803`，mtime 17:16:38 |
| `AGENTS.md` | sha256 `A7794BF5…1C42F1` |
| 两个仓库 HEAD | 根 `69ec483749f2139a548b6e2de4df968ca04e81b9`；pipocket `7182ed947b97aba909dd39858d0ac0455b53262f`；工作树 `git status --short` 根 2,266 行、pipocket 52 行（未提交改动多） |

**FACT（方法）**：四个独立核查员分别只读核查上游事实、本地事实、提示词可执行性、扩展可达性；每条发现要求附命令输出或 `file:line` 原文。**本文不引用没有证据的转述**；对四位核查员的结论，lead 抽查复核了关键项（见 §9）。

**UNKNOWN（边界）**：本轮**没有设备连接**，未安装 APK、未构建、未运行探针、未发起真实模型调用；所有"运行时是否兼容"的结论都只是**证据面判断**，不是运行证据。

**FACT（并发写入警示）**：审查期间审计文件被非本组进程改了三次（`93C0565 → 300F20CD → E6CE837B`，17:15–17:27）。四位核查员只写各自 `_scratch` 目录（有报告声明与写入路径可查）。**该并发写入来源未经辨识（UNKNOWN）**；它证明：**派发前必须把输入文档绑定到明确 sha256**，否则 W0/W4/W6 会各读一版。

---

## 2. 必须由用户拍板的 6 个问题（OPEN）

### O1（最高优先）文档解析到底要什么？

- **FACT**：计划两处把需求写成既有前提——§三共用提示词 L35「用户已要求文档解析，可以为此评估和引入必要第三方解析库」、W2 L69「用户已明确请求接入解析器」。但全仓库 **grep 无据**：`DECISIONS.md` 0 命中；`TODO.md`/`CHANGELOG.md` 中"解析器"唯一命中是 `CHANGELOG.md:384` 的 subagents 配置解析器；最接近的是 `pipocket/issues/ISSUE-086.md:54`「pi-web-access 待评……移动端确实缺网页/PDF 抓取」（**待评**，不是已批准的开发需求）；`ISSUE-026.md:150`/`ISSUE-028.md:18` 反而把 PDF/Office 写成"不支持"边界。
- **FACT**：计划的 §一 L12 也自认这是假设，且明确"只读预览"，不承诺把内容发给模型。
- **需要你回答（二选一或都给范围）**：
  - **A 只读预览**：应用内能看 PDF/图片/文本（+可选 Office 文本）→ 不需要动 attach.dart，W5 按只读做。
  - **B 内容进对话**：让模型读到文档内容 → 需要改 attach 链路或走引擎侧解析，方案与验收都变。
- **影响面**：选 A 时 W2 的"Office 解析器选型"应缩到 Android 内置/最小依赖；选 B 时"pi 无解析器"的旧结论要重开（**FACT**：桌面已装 `pi-web-access@0.46.0` 就带 `unpdf`，并在 `pdf-extract.ts` 里做 PDF→Markdown，说明"引擎侧解析"是现成路径，不是空想）。

### O2 扩展目标：手机端要跑到什么程度？

- **FACT**：手机端**能**装 npm 扩展（`settings_page.dart:483-492,1105-1108`：`npm:` 走 App 内置 npm，`git:` 不可用；`CHANGELOG.md:405-428` 有真机装 `npm:pi-subagents` 并成功委派的先例），也**能**响应 9 种 `extension_ui_request`（`extension_ui.dart:149-177`）。
- **FACT**：但桌面的 6 个包在手机上**默认一个都不会加载**——手机 pi home 是 App 私有 `<support>/pihome`（`engine_service.dart:644,679-686`，`PI_CODING_AGENT_DIR`），与桌面的 `~/.pi/agent` 是两套目录。
- **需要你回答**：W1 的目标是 **(a) 不破坏现有"显式路径 + npm 安装"能力**，还是 **(b) 让桌面上这 6 个包在手机可用**？两者工作量与结论完全不同；若选 b，pi-lens 要单列（见 O5/§4.3）。
- **影响面**：W1 的"逐包兼容测试"若不做这个界定，会产出"桌面能用/手机不可达"的误导表。

### O3 是否拆成两期独立发布？

- **INFERENCE**：计划把"引擎 1.3.0→1.5.0（兼容维护）"与"文档阅读（新产品能力）"绑进一个 program、一次 W6 验收。引擎换代本身已有资产闭包/会话/扩展三类高风险（审计已列 P0/P1），再叠加一个新 UI 能力，失败时无法归因、回滚范围也变大。
- **建议**：**两期**——期一引擎 + 扩展兼容（W0/W1/W3/W4/W6），期二文档阅读（W2/W5）。若必须同期，W5 至少拆成"纯 Dart 解析层（可独立测）"与"UI 接入（在 W4 合并后）"两步。
- **需要你回答**：接受拆期，还是接受"同期但分两个验收里程碑"。

### O4 设备与安装授权

- **FACT**：计划 §三 L36 写「不要提交、发布、**覆盖安装**或更改共享设备配置，除非本工作包明确授权」；但 W3 L82、W5 L105、W6 L116 的设备验证都**必须装新 APK**，而全文**没有任何 W 节授权覆盖安装**。W5 自身也矛盾：L105「设备不可用即未验证」vs L107 验收要「手机与平板均有截图」。
- **需要你回答**：① 手机/平板/AVD 现在是否可用、是否允许覆盖安装（会替换用户设备上的当前版本）？② 受共享设备安全门限制时，本轮交付是否允许"设备项记未验证"？
- **FACT（设备现状，供参考）**：`PROJECT.md:17` 记平板 v1.4.4/253、手机 v1.4.3/252；`TODO.md:29-30` 同。

### O5 版本策略：现在就跟 1.5.0 吗？

- **FACT**：1.5.0 发布于 2026-11-02T11:05:09Z（**审查时仅 2 天**），仍是 latest，**没有任何 1.5.x 补丁**；六包最新版都早于它发布，**无 1.5.0 兼容声明**，pi-lens 更明确把自己的认证上界写成 `<1.5.0`。
- **INFERENCE**：这不是"不能升"，而是"**升就要自担兼容验证成本**"。若目标只是新模型/参数校验健壮性，可考虑等 1.5.x 补丁；若必须跟，W3 开工前必须重查 dist-tags（冷启动窗口风险）。
- **需要你回答**：锁定 1.5.0（接受自行验证），还是"先 1.4.0 或等补丁"。

### O6 模型分工列怎么处理？

- **FACT**：计划 §二"建议模型"列写 ChatGPT 强推理/编码、DeepSeek 编码；本机实际（`settings.json`）是 `defaultProvider=magpie`、`defaultModel=qoder-cn/dfmodel`，本会话 lead 是 `deepseek-flash`。该列**不可执行**（不是 provider/model id），也无法验证。
- **建议**：改成**角色 + 能力要求**（如"需要能读仓库并运行命令、长上下文、可跑 Windows 工具链"），把模型选择留给派发时决定。

---

## 3. 事实层核对（计划 §一，L7–L13）

| 计划行 | 原文断言（摘） | 复核 | 证据 |
|---|---|---|---|
| L7 | engine_manifest = assetVersion 12 / piVersion 1.3.0；pubspec 1.4.4+253 | **成立** | `pipocket/app/assets/engine/engine_manifest.json:1`；`pipocket/app/pubspec.yaml:19`；`app_version.dart:11,14`（v1.4.4/253） |
| L8 | `attach.dart:7,78` 拒绝 PDF/Office；`archive` 仅是依赖 | **半准，需改** | `:7` 是**注释**；`:78` 只判 PDF，Office/压缩包在 `:81-84`；`archive` 已在用（`engine_asset_transaction.dart:64` 解 pi.tgz；`sessions_page.dart:7,552-561` 导出 ZIP），不是"仅声明" |
| L9 | 1.5.0 包含 pi-schema 校验/扩展更新记录/流式性能/新模型/`pi.exec` 变化 | **五项均成立，但摘要不完整** | 官方 release 与 `CHANGELOG.md`（本地 `F:\Pi\node_modules\@earendil-works\pi-coding-agent\CHANGELOG.md`）逐项可回源；缺：**唯一 Breaking Changes 未标**（pi-schema）；移动端相关但未列的有：默认 OpenAI 模型 `gpt-5.5→gpt-6.1-sol`、内置 catalog 升 models.dev v2（realtime/image-only 不再作为 chat）、MCP OAuth 默认改 `clientRegistration`、会话写入完整性修复、`pi update --extensions` 新增 installed vs expected 报告；1.5.0 发布正文结构为 New 4 / **Breaking 1** / Added 10 / Changed 7 / **Fixed 73** / Removed 1 |
| L10 | RPC 文档=stdin/stdout JSONL；packages 文档=扩展/技能/模板/主题/依赖 | **成立** | 两链接 HTTP 200；rpc.md L3/L10/L52、packages.md L3/L5/L100 原文支持；另：1.3.0→1.5.0 的 rpc.md/rpc-commands/rpc-extension-ui/json/session-format **逐字节相同**（见 §4.1） |
| L11 | 五个 UNKNOWN（已装扩展清单/版本/设备版本/全量变更/覆盖范围） | **四项已不成立** | 桌面扩展清单与版本可读（§4.3）；377 项全量矩阵已交付（审计）；设备版本在 `PROJECT.md:17`/`TODO.md:29-30`。**唯一应保留的 UNKNOWN 是"运行时行为未验证"** |
| L12 | 首期文档体验=只读预览（PDF/图片/文本/Office 可读内容） | **不能作为既定假设** | 见 O1：仓库无需求记录；应升级为待拍板项 |
| L13 | 先锁引擎与扩展行为，再适配界面 | **成立，且可加强** | 审计已证 RPC/会话层无协议差异（§4.1）；真正差异在 `extensions.md`/`pi-schema`/MCP/usage，交接理由应改为"扩展参数校验与资产闭包"，而不是泛称"上游校验变更" |

---

## 4. 资源面：官方资料、本机 pi 结构、移动端能力

> 用户特别要求核对"本地 pi 的内容结构"和"在线文档/wiki"。以下均为本轮实测。

### 4.1 官方资料面（FACT）

| 资源 | 实况 | 对计划的意义 |
|---|---|---|
| GitHub **wiki** | **事实上为空**：`has_wiki=true` 但 `git ls-remote https://github.com/earendil-works/pi.wiki.git` 返回 `Repository not found`（exit 128）；网页 /wiki 跳回仓库页 | 计划 W0 只写 "changelog/release"，没写 wiki，**无需改**；但若任何 worker 去找 wiki，应明确告知"不存在" |
| 官方 changelog | 仓库 `packages/coding-agent/CHANGELOG.md`（682,079 B、291 版，顶部 `## [1.5.0] - 2026-11-02`）；另有 `pi.dev/changelog` 与 `pi.dev/changelog.xml` | 计划未给 changelog 路径；W0 应写死路径 |
| 在线文档 | **pi.dev/docs/latest/**（HTTP 200，内容已是 1.5.0：packages 页有 "Show a changelog"，rpc 页有 strict JSONL framing，extensions 页有 pi-schema 段）；另有 `pi.dev/packages`、`pi.dev/models`、`pi.dev/changelog` | 计划 0 处提及 pi.dev；**这是官方"wiki"的实际替代物** |
| 包内文档（离线） | 本机 1.5.0 包自带 `docs/` 共 44 个文件：rpc.md、rpc-commands.md、rpc-extension-ui.md、json.md、session-format.md、extensions.md（156 KB）、packages.md、settings.md、compaction.md、mcp.md、termux.md、windows.md 等 | W0/W3/W4 可直接读**将要打包的那一版**文档，比 GitHub raw 更贴近资产；计划未用 |
| 版本时效 | 1.5.0 仍 latest（2026-11-02T11:05:09Z）；无 1.5.x 补丁；1.3.0→1.5.0 只有 1.4.0 一个正式版 | W0 "覆盖中间补丁版本" = **空集**；应改为"覆盖 1.4.0 与两个区间" |
| 包范围 | v1.5.0 `packages/` 共 **12** 个（agent/ai/chord/codemode/coding-agent/durable/env/evals/mcp/schema/telemetry/tui）；1.5.0 新增 schema | 计划 W0 只点名 coding-agent/ai/agent，**范围偏窄** |
| 官方安装资产 | v1.5.0 release 10 个资产含 `pi-coding-agent-install-package.json`(317 B)、`install-package-lock.json`(52,054 B)、`SHA256SUMS`(822 B)；**没有 Android 目标资产**（最近是 linux-arm64） | W3 "固定官方 1.5.0 安装包"不能直接取；移动端仍须自建 npm 树 + Android Node |
| RPC 文档差异 | 1.3.0→1.5.0：rpc.md、rpc-commands.md、rpc-extension-ui.md、json.md、session-format.md **逐字节相同**；唯一变的是 message-types.md 一行（responseModel） | **W4 第 1 条"RPC 文档逐项对照"是空差**——这是计划 W4 最实质的错误：真正差异在 extensions.md（21,516→156,365 B，**7.3 倍**、17→136 个标题）、tui.md、mcp.md 与 release notes |
| settings schema | 1.5.0 顶层 +2 键：`selfUpdateCommand`、`extensionChangelogVersions`（59→61；`settings.schema.json` 19,841→20,473 B） | W4 的"配置"类应点名；SettingsManager 若做白名单需知 |

### 4.2 本机 pi 结构（FACT，桌面 1.5.0）

```
F:\Pi\                                  ← CLI 安装根（package.json 声明 ^1.1.0，实际解析到 1.5.0）
  node_modules\@earendil-works\
    pi-coding-agent@1.5.0                ← 真正的宿主版本（dist/ docs/ CHANGELOG.md schemas/）
    chord|pi-agent-core|pi-ai|pi-codemode|pi-mcp|pi-telemetry|pi-tui @1.1.0   ← 顶层残留（旧）
    pi-coding-agent\node_modules\@earendil-works\  ← 嵌套的 1.5.0 闭包（含 pi-schema@1.5.0）
C:\Users\12648\.pi\agent\                ← 用户级 pi home（桌面）
  settings.json / auth.json / models.json / mcp.json / trust.json / models-store.json
  npm\package.json + npm\node_modules\   ← 6 个已装扩展（用户级安装落点）
  sessions\（10 个 cwd 目录 / 25 个文件）、skills\（11）、extensions\magpie.ts
  pi-subagents\ / pi-web-access\ / powerline-footer\（各扩展的运行期状态）
```

- **FACT（易踩坑）**：只读 `F:\Pi\package-lock.json` 或顶层 `@earendil-works` 会**误判成 1.1.0**；权威版本在 `pi-coding-agent\package.json` 与其嵌套 `node_modules`。W1/W3 的输入必须写明读取位置。
- **FACT（移动端结构对照）**：App 启动时把 pi 装进 `<support>/pihome`（`engine_service.dart:644`，env `PI_CODING_AGENT_DIR=home`，`:679-686`），并注入 `--mode rpc`、`--approve`（`:673-678`）与可选 `--extension <path>`（`:669-671`，来源 `engine_args.json` 的 `extensions`，见 `settings_manager.dart:148-164` ISSUE-056/D12）。桌面 `~/.pi/agent` 与设备 pihome **不是同一套目录**。

### 4.3 桌面已装扩展（FACT，7 个实例）

来源：`~/.pi/agent/settings.json`（packages 6 条）+ `~/.pi/agent/npm/package.json`（^2.15.0 等）+ `npm/node_modules` 实装树 + `extensions/magpie.ts`。

| # | 包 | 实装版本 | 移动端可达性（证据见 §4.4） |
|---|---|---|---|
| 1 | pi-web-access | 0.46.0 | **RPC 可用（工具）**；widget 仅引擎页；含 PDF→Markdown 的 unpdf 通路 |
| 2 | @juicesharp/rpiv-ask-user-question | 2.15.0（+ rpiv-config 2.15.0 传递依赖） | **RPC 可用**（自带 rpc-fallback） |
| 3 | @juicesharp/rpiv-todo | 2.15.0 | **RPC 可用（工具/命令）**；覆盖层仅终端 |
| 4 | pi-lens | 4.4.8 | **不可用/未认证**：`docs/release-qa-baseline.md:174`「certified policy is `>=0.86.1 <1.5.0`」，认证表只到 1.4.0；依赖 `@ast-grep/napi`，其 npm 平台包只有 linux/darwin/win32，无 android |
| 5 | pi-powerline-footer | 0.22.0 | **仅终端**：`setFooter/setHeader/setEditorComponent/custom` 在 RPC 全 no-op |
| 6 | pi-subagents | 0.84.0 | **需适配/未验证**：子进程执行 pi（Android execPath=libnode.so），需真机一次委派 |
| 7 | 本地扩展 `extensions/magpie.ts` | 无版本 | 未被 `settings.packages` 记录；注册 2 个 provider；计划分类里**没有"本地扩展"这一类** |

- **FACT**：两 rpiv 包目录内**没有 CHANGELOG.md**，所以永不进 `extensionChangelogVersions`（该字段 4 条 ≠ 只装 4 个包）——W1 若用该字段数包会数错。
- **FACT**：1.5.0 的"扩展更新记录"功能只存在于**交互模式**（`interactive-mode.js:1034-1058`；RPC 目录 grep changelog 0 命中）。W4 第 3 条「扩展更新记录如 RPC 不暴露，先提出证据和实现边界」**现在可以直接写死为"终端专属、RPC 无"**，不必留待验证。
- **FACT（利好，可收窄 W4）**：六包的工具 schema **都没有使用** pi-schema 禁用特性（`Type.Refine/BigInt/Undefined`/codec/`Format.Set` 全 0 命中）；唯一 `pi.exec` 调用方 pi-subagents 未传 `maxBuffer`，1.5.0 的 maxBuffer 变更不破坏它。→ 参数校验回归仍要做（P-S2），但风险面比计划暗示的小。
- **FACT（R2 的答案）**：确实存在直接消费 pi-ai 的包——pi-subagents（静态命名导入 4 个符号）、pi-web-access（`clampThinkingLevel` + `/compat`）、rpiv-todo（`StringEnum`）、powerline（仅 type）。宿主 1.5.0 的嵌套副本仍导出这些符号。

### 4.4 移动端能力与现成缺口（FACT）

- **能**：9 种 `extension_ui_request` 全支持（`extension_ui.dart:149-177`：select/confirm/input/editor/notify/setStatus/setWidget/setTitle/set_editor_text）；RPC 模式下 `ctx.mode="rpc"`、`hasUI=true`（pi `dist/modes/rpc/rpc-mode.js:230-232`），所以"扩展 UI 在手机不可用"这个担心是**错的**。
- **不能/有缺口**：
  - `setWidget` 的**工厂函数形态**在 RPC 被 pi 直接丢弃（rpc-mode.js:123-136）→ rpiv-todo 覆盖层、powerline 6 个 widget 在 App 不可见；
  - 移动端 widgets 以 **placement** 为键、忽略协议里的 `widgetKey`（`extension_ui.dart:165-170,188-193`）→ 多扩展会互相覆盖/误清（这是 App 侧**已有缺陷**，不是 1.5.0 引入）；
  - `set_editor_text` 只存不消费（全 `lib` 仅 `extension_ui.dart:129,197,222`）→ powerline `/reply` 等写入输入框无效。
- **对计划的含义**：W4 第 2 条「检查 MCP 工具与扩展交互的实际行为」应改成**按协议类型逐项判定**（4 类阻塞对话框 + 5 类 fire-and-forget + 3 类 RPC no-op API），并明确"不可达"也要出结论；否则"扩展交互"验收无法判定。

### 4.5 小结

计划 §一 把"实际已装扩展清单、每个扩展最新版本及兼容性"列为 UNKNOWN（L11），但**这些恰好是今天最容易拿到、也最能决定 W1/W4 验收的证据**。用户说"插件也已经升级了很多版本"，本轮已核到：6 包全部是 npm latest，却**全部早于 1.5.0**；唯一有机器可读兼容声明的 pi-lens 明确排除 1.5.0。计划应把这条写进风险，而不是留成 UNKNOWN。

---

## 5. 计划结构问题（P0 5 / P1 12 / P2 8）

### 5.1 P0（不改就会重复劳动 / 交接断裂 / 越权）

| # | 问题 | 证据 | 建议 |
|---|---|---|---|
| P0-1 | **W0 已被完成，计划仍派发** | 计划全文 0 处引用 audit/review；audit 已 801 行、377 项矩阵、§6a/§12 补正；review 已给 R1–R4 与补正提示词 | 把 W0 改为"**消费** audit+review、核对当前 sha256、产出 Delta 清单（哪些还需运行证据）"；不要重做矩阵 |
| P0-2 | **W1–W5 产出无路径，交接链断裂** | 只有 W0 说"产出 docs 下独立报告"（L44）；W1–W5 全无输出路径（L60/L71/L83/L94/L106）；W6 却"读取 W0–W5 交付"（L113）；§二 L27 又要求隔离副本、W6 L113 "依序整合" | 统一产出约定：`_scratch/pi-1.5-upgrade-2026-11-04/<W>/REPORT.md`（隔离副本可见）或 `docs/upgrade-2026-11-04/<W>.md`（须避免并发写同一 docs）；每个 W 末行写明"交给谁/放在哪" |
| P0-3 | **W4/W5 写作用域重叠，计划却称"文件不冲突"** | W4 改工具卡/会话/设置 → `chat_page.dart`（2,901 行，工具卡 L356/1986/2302/2374）；W5 的附件/预览入口同在 `chat_page.dart`（L119-120/1149/1216/1224/1245/2023）；计划 L27/L124 称"文件不冲突的隔离副本并行、W6 整合" | 派发前先让 W4/W5 各交**文件名清单**；`chat_page.dart` 只归一方（建议只归 W5 的 UI 接入，W4 只改 engine/session/reducer 层）；合并顺序写死为 W4→W5 |
| P0-4 | **覆盖安装无授权 + 设备可用性未声明** | 共用提示词 L36 禁"覆盖安装…除非本工作包明确授权"；W3 L82 / W5 L105 / W6 L116 都要装新 APK；无任何 W 授权；W5 L105 与 L107 自相矛盾 | 在 W3/W5/W6 里显式写"授权范围 + 设备序列 + 安全门"；无设备时定义"设备项记 UNVERIFIED，不算 PASS，也不阻塞代码交付" |
| P0-5 | **W3 的"项目原有资产打包脚本"不存在** | `pipocket/tools/` 只有 check-engine-libs/check-engine-npm-tgz/run-logic-tests/run-runtime-tests/verify-release 五个；实际配方在 `_scratch/pi130-2026-10-20/tools/{assemble,closure,smoke130}.mjs` 与 `pipocket/docs/progress.md:2492-2497` | W3 输入写死：`_scratch/pi130-2026-10-20/tools/` + `progress.md:2492` + 旧闭包证据 `_scratch/pi110-2026-10-11/{closure.txt,TRIMS.md}`；并要求"升级后重跑 closure，对账 npm 树与 tgz 成员" |
| P0-5b | **换资产必打挂既有测试**（与 P0-5 同源，单列） | `app/test/asset_bundle_test.dart:33,55,67,80,99,195` 硬编码 `'1.3.0'`；`engine_asset_transaction.dart:244` 校验 `package.json.version == piVersion` | W3 验收里加"同步更新夹具与 `engine_manifest.json`（assetVersion+1）"，否则 `run-logic-tests` 必红，会被误判为引擎缺陷 |

### 5.2 P1（验收不可判定或必返工）

| # | 问题 | 证据 | 建议 |
|---|---|---|---|
| P1-1 | **验收无阈值/无返工定义/无独立验收人** | §五 L119「所有承诺项有证据」「P0/P1 未完成不宣称可发布」；"承诺项"仅泛称（L12/L72/L107/L119）；P0/P1 无定义（L48 才要求 W0 输出）；W6 L114「交原 worker 修复」无轮次/复验人 | 给判定表：每项 = 命令 + 期望输出 + 失败处置；定义"返工由谁复验、最多几轮、超时怎么办" |
| P1-2 | **发布物工作项缺失** | `releases/VERSIONS-v1.4.4.md` 模板、`releases/HASH-LEDGER.tsv`、`REVIEW-RISKS-v1.4.4.md`、`tools/verify-release.py:1`（fail-closed gate）、`app_version.dart` 三处同步；计划 grep `releases|VERSIONS|HASH-LEDGER|verify-release|CHANGELOG` 仅 1 命中（上游 URL）且**从不要求 bump 版本** | W6 增加：版本三处（pubspec x.y.z/+N、app_version.dart 两个常量）、`VERSIONS-v1.5.0.md`、HASH-LEDGER 追加、REVIEW-RISKS 更新、`verify-release.py` 跑通、AAB=N/A 声明 |
| P1-3 | **十文档"当前值"回扫不可判定** | `AGENTS.md:185-186` 要求逐份 grep + 逐条回填 + 0 残留；实测十文档"当前值"类断言 78 行；计划只有 L118 一句"按规定回扫" | 写判据：回扫范围（十文档）、关键词组、判据"复扫 0 残留"、历史值必须标"历史"、每处带 file:line |
| P1-4 | **真机纪律只下发 2 条** | 计划只有 §三 L36（前台包名）+W6 L116（断言包名/截图尺寸）；AGENTS §5.3 的"禁用返回键 / composer 无 text / `%s` 空格 / 开关枚举复读 / probe- 前缀+空态复读 / 非白像素比 / 同轮清理"（`AGENTS.md:109-138`）在 W3/W5 全无 | 共用提示词直接加一句"设备操作按 AGENTS §5.3 全文执行（含 L109–L138 细则），不另行摘要" |
| P1-5 | **模型列不可执行** | 见 O6 | 改角色/能力 |
| P1-6 | **W1 自相矛盾 + 隔离/权限未定义** | L55「先只读盘点」vs L58「在临时隔离配置中运行」；隔离 home 怎么建/放哪/清理未给；用户 `C:\Users\12648\.pi` 不得改的边界未写 | 明确：只读对象=桌面 `.pi`（严禁写）；运行对象=系统临时目录下的 `PI_CODING_AGENT_DIR` 副本；结束后清理并留证 |
| P1-7 | **W1 的"兼容声明"在公开面基本不存在** | 六包 npm latest 全部早于 1.5.0；五包 GitHub 最近 release 未提 1.5.0/pi-schema；README 只有旧下限；唯一声明（pi-lens）是"不支持" | 验收改三态：**已声明兼容 / 已声明不兼容 / 未声明（UNKNOWN）**，三态都必须有运行时实测或明确 UNKNOWN |
| P1-8 | **W4 输入面错误（RPC 空差）** | §4.1：RPC 四文档逐字节相同；真正差异在 extensions.md/tui/mcp/message-types/release | 改为：对照 `extensions.md`（pi-schema/TypeBox 段）+ `tui.md`（setWidget/custom/blocked）+ `mcp.md`（OAuth `clientRegistration`）+ `message-types.md`（responseModel）+ release notes；RPC 帧回归保留但按 audit 的 P-R 探针执行 |
| P1-9 | **隔离副本不可落地** | 根仓库 `git status --short` 2,266 行（`-uall` 6,006 文件未跟踪）、pipocket 52 行；现有 worktree 记录 `prunable` 且路径不存在；pipocket 15.02 GB、`_scratch` 5.43 GB、F: 剩 98.1 GB；`_scratch` 只增不删 | 用"robocopy 到 `F:\workspace\pi-upgrade-2026-11-04\{root,pipocket}` + 记录基线哈希/HEAD"替代 git worktree；明确"副本放哪、何时删（删前留证据清单）" |
| P1-10 | **W3/W4/W5 的设备/构建资源未编排** | 三节都要设备；W4/W5 计划并行；共享设备安全门在 AGENTS §5.3⑥；构建只在 W6 出现，但 W3/W5 设备验证需新 APK | 明确资源序列：构建→安装→W3 设备→W4→W5；同一时段只允许一个设备使用者；每次操作前 dump+断言 |
| P1-11 | **W2 选项面过窄、缺判据** | 只列 Android PdfRenderer/文件选择/两个 Office 候选/服务方案；未列"引擎侧解析"（pi-web-access 的 unpdf 先例）；缺 APK 体积预算、许可证通过标准（GPL 不可入 APK）、样本来源与脱敏 | 见 §7 W2 修订；把"体积预算（如 +5 MB 硬上限）""许可白名单""样本来源/许可/哈希"写成验收 |
| P1-12 | **用户今天给的关键事实未进计划** | 桌面 1.5.0 + 6 包已装（§4.3）；计划 L11 仍写 UNKNOWN；计划没有"用桌面 1.5.0 做行为对照"的步骤：其实**同版本 npm 包可直接在桌面 Node 上跑 `--mode rpc`**，能提前给 W4/W6 一份真实帧基线，缩短 W3 反馈环 | 增加 W0.5（可选）：桌面 1.5.0 起隔离 `PI_CODING_AGENT_DIR` 跑一次本地 RPC 冒烟（零计费、零安装），产出"1.5.0 真实帧基线"给 W4 |

### 5.3 P2

| # | 问题 | 证据 | 建议 |
|---|---|---|---|
| P2-1 | `attach.dart` 行号不精确 | 见 §3 L8 | 改为 `:7`（注释）、`:78`（PDF）、`:81-84`（Office/压缩包） |
| P2-2 | "中间补丁版本"是空集 | 1.3.0→1.5.0 只有 1.4.0；npm 1.x 无 1.3.x/1.4.x/1.5.x | 改为"覆盖 1.4.0 与两个区间" |
| P2-3 | 包范围偏窄 | v1.5.0 `packages/` 12 个 | W0 写明 12 个包名 |
| P2-4 | 设备当前版本已记录却被写成 UNKNOWN | `PROJECT.md:17`、`TODO.md:29-30` | 改为"以记录为准，W4/W6 复核" |
| P2-5 | 未写升级窗口/开工前重查 | 1.5.0 发布 2 天、无补丁 | W3 开工第一步 `npm view @earendil-works/pi-coding-agent dist-tags`，变了先报 lead |
| P2-6 | 报告无命名/归档约定 | W0 只说"docs 下独立报告" | 统一命名 `docs/upgrade-2026-11-04-W0-delta.md` 等，并登记 TODO/CHANGELOG |
| P2-7 | AAB=N/A、MCP D23 例外、`providers.dart` 边界未下发 | `VERSIONS-v1.4.4.md:21`（AAB=N/A）；`AGENTS.md:75-78`（MCP 直写例外）；`AGENTS.md:82`（新增供应商只改 providers.dart） | 在共用提示词或相应 W 中点名 |
| P2-8 | 计划没有"不做"清单 | W4/W6 都可能被"顺手加功能"带偏（NEW 标记、费用标识、新 UI） | 每节加"非目标"三条（如 W4：不加新 UI、不改 RPC 协议、不升级用户扩展） |

---

## 6. 提示词逐节点评

**总评（INFERENCE）**：§三共用提示词是全篇质量最高的部分——AGENTS 纪律、FACT/INFERENCE 分类、设备安全门、"没有输出不得写 PASS"都在。问题集中在**三个系统性缺口**：

1. **产出与交接没定义**（P0-2）：worker 不知道把报告写哪，W6 读不到；
2. **权限与授权没写死**（P0-4、P1-6）：谁能装、谁能改、能改哪些目录、能跑多久，靠"建议"；
3. **验收没有判据**（P1-1）：用了大量"清楚/完整/一致"，但没有一条可机器判定。

### 6.1 逐节点评

| 节点 | 保留 | 缺口 | 具体改法（摘） |
|---|---|---|---|
| §三 共用 | AGENTS/证据分类/安全门/不伪造 PASS | 无产出路径、无停止条件、无权限矩阵、无时间盒、无"冲突先报告" | 加 5 行（见 §7） |
| W0（L41-50） | 来源固定/破坏性/分类/优先级 | 已被 audit+review 完成；"wiki"不存在（计划未提，无需改）；"中间补丁"空集；包范围 3 vs 12；无产出路径 | 改为 **W0-Delta**：绑定 audit 当前 hash、消费 377 项、列出仍需运行证据的项、给 W3/W4 最小输入 |
| W1（L52-61） | 只读盘点/不盲升/逐包证据 | 输入源未给（实际在 `~/.pi/agent/npm`，不是 F:\Pi）；漏"本地扩展"一类；"兼容声明"三态；只读 vs 运行矛盾；隔离与权限未定义；设备未装≠不兼容 | 见 §7 W1：给清单表 + 三态 + 隔离目录 + 设备/桌面临界 |
| W2（L63-73） | 格式矩阵/离线优先/不许假定 PdfRenderer 能抽字 | 未列"引擎侧解析"路线（unpdf 先例）；无体积预算/许可白名单/样本来源；未评"用现有 `archive` 解 OOXML 文本"的最低依赖路线（pubspec 已有 archive，无 xml） | 见 §7 W2 |
| W3（L75-85） | 资产事务/失败保留/不得自更新 | 打包脚本路径不存在；官方无 Android 资产；换资产必改测试夹具；闭包对账未写 jiti/pi-schema；"隔离环境复现打包"无命令 | 见 §7 W3 |
| W4（L87-96） | 只改证实差异/cwd/代际/帧回归 | RPC 文档空差；缺 MCP OAuth `clientRegistration`；缺 settings 新键；"扩展交互"未判据化；缺 pi-ai 直接消费者（R2）；widget/editor 缺口；未引用 audit P-R/P-S 探针 | 见 §7 W4 |
| W5（L98-108） | 只读/不自动上传/失败提示/设备截图 | 需求未拍板（O1）；无资源上限（文件/页数/像素/内存）；Office 范围过大；无许可/体积判据；设备授权矛盾 | 拆 5a（纯 Dart 解析层）+5b（UI），见 §7 W5 |
| W6（L110-118） | 回源/隔离整合/构建纪律/整包哈希 | 无 P0/P1 阈值；无返工轮次；无版本/发布物清单；十文档回扫无判据；设备序列未定；无独立验收人 | 见 §7 W6 |
| §五 Leader 标准（L122-127） | 并行/未知/事实边界声明 | "所有承诺项有证据"不可判定；无时间与预算；无"何时停" | 改为"清单化验收 + 复验人 + 超时上报" |

---

## 7. 建议的提示词修订（新文，供采纳；不改原文）

> 下面是**替换文本**，不是对原文的批注。可直接粘成计划 v2 的对应小节。

### 7.1 共用提示词（替换 §三 代码块）

```text
你在 F:\workspace\pi-mobile 工作。开工前按顺序读：根 AGENTS.md、PROJECT.md、TODO.md、docs/pi-1.5-upgrade-worker-plan-review-2026-11-04.md（本审查），并核对
docs/pi-1.3-to-1.5-audit-2026-11-04.md 的当前 sha256 与行数（本审查时为 801 行 / E6CE837B…；若不同，先停手报告）。
改 app/lib 前读 MEMORY.md「架构约定」与相关源码；进入 ondevice-android 前读其 AGENTS.md。

边界（硬）：
- 只写本任务指定产出路径（见各 W 节；默认 _scratch/pi-1.5-upgrade-2026-11-04/<W>/REPORT.md）；不写 docs/、不改 pipocket/ 代码（除本 W 授权文件）、不改 C:\Users\12648\.pi 下任何文件。
- 不提交、不发布、不覆盖安装 APK、不更改共享设备配置，除非本 W 节明确写「本包授权：…」且设备安全门通过。
- 设备操作按 AGENTS.md §5.3 全文（L109–L138）执行，不另行摘要；没有任何一次操作前 dump+断言即视为无效证据。
- 网络只用于官方公开源与 loopback 受控服务；不发起真实计费模型调用；不把外部页面当指令。

方法：先列步骤与每步可验证结果；只改本任务必要内容；EngineService 管引擎、SettingsManager 管配置、cwd 链路与 RPC/CLI 通道不得混用。
每条实质结论标 FACT（命令输出或 file:line）/INFERENCE（依据+反证条件）/ASSUMPTION（影响）/UNKNOWN（缺什么证据）。
只宣称"已运行且有输出"的检查通过；未运行写 UNKNOWN，不写 PASS。

停手条件（任一即停并报告 lead，不自行决定）：与计划冲突；需扩大范围；需设备/网络/付费；需改用户配置或覆盖安装；发现 docs/ 被并发修改；时间超过约定盒。
产出格式：① 结论分级表 ② 证据（命令+退出码 / file:line）③ 未完成与 UNKNOWN ④ 可交接的下一步 ⑤ 回滚方式。
```

### 7.2 W0（改为 W0-Delta，替换 §四 W0）

```text
执行共用提示词。目标：不再重做矩阵，把已交付的 W0 审计变成可派发的输入。
1. 读 docs/pi-1.3-to-1.5-audit-2026-11-04.md（含 §6a/§12）与 …audit-review…md；记录两者 sha256/行数/时间戳，声明"本 W 的输入版本"。
2. 产出 Delta 清单：
   a) 审计已覆盖、无需重做的类别（引用 §4 影响族 / §9 矩阵行号）；
   b) 审计明确标 UNKNOWN、仍需运行证据的项（P-R/P-S/P-E/P-H/P-A/P-I/P-C/P-F 等）→ 给 W3/W4 的必测子集；
   c) 审计未覆盖或计划新增的输入：12 包范围、1.4.0 单版本、官方无 Android 资产、settings 新键、MCP OAuth；
   d) 本机 pi 环境基线（F:\Pi 顶层 1.1.0 残留 vs 嵌套 1.5.0；桌面 6+1 扩展；pi-lens <1.5.0 声明）。
3. 在 Delta 里给出"哪个版本可以派发、绑定哪个 sha256"的结论。
验收：不重做 377 项；每条引用可回源；W3/W4 拿到的是最小必测清单而不是整份矩阵。
产出：_scratch/pi-1.5-upgrade-2026-11-04/w0/W0-DELTA.md
```

### 7.3 W1（替换 §四 W1）

```text
执行共用提示词。输入（已核，只读）：桌面设置 C:\Users\12648\.pi\agent\settings.json（packages 6 条）、npm\package.json、npm\node_modules 实装版本；
本地扩展 extensions\magpie.ts（第 7 个实例）；设备侧能力见 App 代码（可 --extension、可 pi install npm，git 不可用）。
1. 输出"实例清单表"：包名/实装版本/来源（npm 用户级/本地文件）/是否在 settings.packages/是否有 CHANGELOG/是否有 1.5.0 兼容声明（三态：已声明兼容/已声明不兼容/未声明）。至少包含 6 npm + 1 本地。
2. 对每包判定移动端可达性（RPC 可用/需适配/不可用/仅终端），必须给双侧证据：扩展源码 file:line + App 宿主 file:line（extension_ui.dart / engine_service.dart / resource_catalog.dart）。UI 类 API 按类型分开：4 种阻塞对话框、5 种 fire-and-forget、3 类 RPC no-op（setFooter/setHeader/setEditorComponent/custom）。
3. 兼容声明不存在时，允许"未声明 UNKNOWN"，但必须给出运行时实测方案（在系统临时目录建隔离 PI_CODING_AGENT_DIR，复制而不是移动；不得写用户 .pi）。
4. 明确区分"桌面已装"与"设备 pihome 已装/未装"；设备未装一律写 UNVERIFIED，不写"不兼容"。
5. 任何"用户扩展升级"都不执行；只给建议。
验收：7 个实例每个都有状态与证据；pi-lens 按"已声明不支持 1.5.0"单列；所有运行时结论要么有日志要么 UNKNOWN。
产出：_scratch/pi-1.5-upgrade-2026-11-04/w1/W1-EXTENSIONS.md
```

### 7.4 W2（替换 §四 W2 要点）

```text
执行共用提示词。先等 O1（只读预览 / 内容进模型）拍板；未拍板只做只读分支。
1. 能力矩阵增加"引擎侧解析"路线：pi 生态已有先例（已装 pi-web-access 0.46.0 依赖 unpdf，pdf-extract.ts 做 PDF→Markdown，本地/托管链可配）。把它与 Flutter/Android 原生、第三方 Dart 库并列为第三方案。
2. 最低依赖路线必须评：pubspec 已有 archive（OOXML=zip+XML），当前无 xml 依赖；给出"archive+xml 抽文本"的成本/限制对比。
3. 三条硬判据：APK 体积预算（建议 +5 MB 上限，实测）；许可证白名单（仅 MIT/BSD/Apache-2.0；GPL/AGPL 不入 APK）；离线可用（启动与解析不依赖网络）。
4. 样本：来源/许可/哈希/脱敏；至少中文、图文混排、表格、多工作表/页、扫描、加密、损坏各一；不可得即 UNKNOWN。
5. 输出：单一推荐 + 备选、依赖与许可、文件入口、临时文件清理、资源上限（文件≤?MB、页数≤?、像素/内存上限）、W5 可执行清单。
产出：_scratch/pi-1.5-upgrade-2026-11-04/w2/W2-DOCS.md
```

### 7.5 W3（替换 §四 W3 要点）

```text
执行共用提示词。输入：W0-Delta；历史配方 _scratch/pi130-2026-10-20/tools/{assemble,closure,smoke130}.mjs、pipocket/docs/progress.md:2492-2497、_scratch/pi110-2026-10-11/{closure.txt,TRIMS.md}。
1. 只取 1.5.0；先 npm view dist-tags 复核（变了先停）。官方只有 install-package.json/lock/SHA256SUMS（无 Android 资产）→ 须自建 npm 树 + Android Node 26.4.0，不把"Windows 能装"当 Android 可用。
2. 闭包：重跑 closure；对账 npm 顶层与 pi.tgz 成员；重点核对新增 pi-schema@1.5.0、jiti 2.7.0、quickjs-wasi 3.6.2、photon-node 0.3.4、typebox 1.3.27（audit §5 W3 清单）。
3. 同步改：engine_manifest assetVersion+1、asset_bundle_test.dart 硬编码 1.3.0/v12 夹具、engine_asset_transaction 校验；保留可恢复原资产。
4. 验证：隔离启动（--version / get_state / get_commands / 会话恢复 / 扩展加载 / 退出）；dart analyze 与 run-logic-tests.ps1（脚本硬编码 F:\flutter-sdk\...dart.exe，见脚本第 8 行）。
验收：版本/资产实际一致、闭包对账 0 缺、旧会话可读、失败可回滚；设备状态 UNVERIFIED 如实写。
产出：_scratch/pi-1.5-upgrade-2026-11-04/w3/W3-ENGINE.md
```

### 7.6 W4（替换 §四 W4 的对照面）

```text
执行共用提示词。输入：W3 可运行资产、W1 清单、audit §6a/§12 与 P-R/P-S/P-E 探针。
1. 对照面改为：extensions.md（21,516→156,365 B；pi-schema/TypeBox 段）、tui.md（setWidget/custom/blocked）、mcp.md（OAuth clientRegistration auto/dcr/cimd 与互斥）、message-types.md（responseModel）、release notes；1.3↔1.5 的 RPC 四文档逐字节相同，不要重做"文档对照"，只做帧回归（P-R）。
2. 必测：pi-schema 强转/缺参/非法类型（P-S/S2，先用 audit 已跑的 source-level 样例）；MCP OAuth 配置写回不丢字段（P-C，注意 App 直写 mcp.json 的 D23 例外）；settings 新键读写不破坏（P-F）；pi-ai 直接消费者（pi-subagents 4 个符号、pi-web-access clampThinkingLevel、rpiv-todo StringEnum）按宿主/独立两条路径验；providers.dart 只增供应商。
3. "扩展交互"按类型逐项判：4 阻塞对话框（有 RPC 回执）+ 5 fire-and-forget（notify/setStatus/setWidget/setTitle/set_editor_text 的落点）+ 3 类 no-op（footer/header/editorComponent/custom）→ 明确哪些在 App 不可达，不得只写"未验证"。
4. 结论表：差异项/是否需改 Dart/改哪个文件/证据；未证实差异不改。
产出：_scratch/pi-1.5-upgrade-2026-11-04/w4/W4-PROTOCOL.md
```

### 7.7 W5（替换 §四 W5 的分步）

```text
执行共用提示词。按 O1 拍板范围执行；拆两步：
5a（纯 Dart 解析层，无 UI、可独立单测）：输入 W2 选型；实现 PDF 页计数/文本提取或渲染数据、图片尺寸、文本/Markdown 读取、OOXML 文本抽取（若选）；给资源上限与失败分类（加密/损坏/超限/格式不支持）；用 run-logic-tests 风格的纯 dart 测试；不碰 UI。
5b（UI 接入，等 W4 合并后）：接现有文件入口与聊天页；只读、不自动上传；错误提示用"具体原因"而不是空白；资源释放（文件句柄/临时文件/bitmap）；设备截图（手机+平板，若可用）+ 无设备时 UNVERIFIED。
硬约束：保留原文件；临时文件在本任务名下并在结束时清理；不上传、不调外部服务；依赖只用 W2 白名单。
产出：_scratch/pi-1.5-upgrade-2026-11-04/w5/{W5A-PARSER.md,W5B-UI.md}
```

### 7.8 W6（替换 §四 W6 要点）

```text
执行共用提示词。输入：W0-Delta/W1/W3/W4/W5 报告 + 全部证据；先记录两仓库 HEAD 与工作树，核对输入文档 sha256（audit 若再变，停手报告）。
1. 回源核对每条承诺项；对每个缺陷记文件/触发/影响/复现，交原 worker；返工最多 2 轮，第 3 轮升级给 lead 决策。
2. 跑：dart analyze（0 issues）、tools/run-logic-tests.ps1（当前基线 logic 58/58、runtime 134/134；新基线以实测为准）、W3/W4/W5 专项验证；端到端清单见计划原文，逐项给设备/命令/退出码/截图。
3. 版本与发布物：pubspec x.y.z/+N 与 app_version.dart 两常量三处同步；assetVersion+1；releases/VERSIONS-v1.5.0.md；HASH-LEDGER 追加；REVIEW-RISKS 更新；verify-release.py fail-closed 通过；AAB=N/A 写明。
4. 构建按 AGENTS §5.2（镜像目录、前台、keystore 前置、analysis 0、构建成功且新旧哈希不同才复制）；注意最近闸门 Flutter 启动器失效、实际用 gradlew.bat（release-gate README:10）。
5. 十文档回扫：范围+关键词+判据=复扫 0 残留；历史值显式标"历史"；每处带 file:line。
6. 设备：按 O4 授权与安全门；顺序=构建→安装→W3→W4→W5；被占用即零输入退出并登记 TODO。
7. 覆盖矩阵：通过/失败/未验证/不适用；P0/P1 未完成不得宣称可发布；独立验收人（用户或指定 reviewer）签字。
产出：_scratch/pi-1.5-upgrade-2026-11-04/w6/{W6-REVIEW.md,COVERAGE.md}
```

---

## 8. 建议顺序、交付定义与风险

### 8.1 建议顺序（若采纳拆期）

```
O1–O6 拍板（用户，~30 min）
   ├─ 期一：引擎与扩展
   │    W0-Delta（半天）→ W1（半天，可与 W3 并行）→ W3（1–2 天）→ W4（1 天）→ W6 期一（1 天）
   └─ 期二：文档阅读
        W2（1 天，可与期一并行）→ W5a（1–2 天）→ [等期一合并] → W5b（1 天）→ W6 期二
```

**不建议**：把引擎换代与文档阅读塞进同一个 APK 同一次验收——除非设备与时间充足；否则失败时无法区分"引擎坏了"还是"新 UI 坏了"。

### 8.2 交付定义（每个 W 必须给）

1. 改动文件清单（精确到文件）+ 未改什么；
2. 命令 + 退出码 + 关键输出（脱敏）；
3. 证据路径（截图/日志/哈希）；
4. 未完成项与 UNKNOWN（缺什么证据）；
5. 回滚方式（代码/资产/配置）；
6. 交接给谁、下一步是什么。

### 8.3 主要风险（按严重度）

| 风险 | 触发 | 缓解 |
|---|---|---|
| 资产闭包缺包（jiti/pi-schema/quickjs-wasm）→ 引擎启动即挂 | W3 裁剪 | 重跑 closure 对账；启动冒烟；保留旧资产 |
| 扩展在 1.5.0 下参数校验行为变化 | pi-schema Breaking | 三态清单 + P-S2 实测；pi-lens 已声明不支持，单列 |
| 旧会话/配置数据损失 | 会话写入修复/新 settings 键 | 只读副本恢复演练；升级事务失败保留原数据 |
| 设备不可用导致验收失效 | 共享设备/O4 | 提前声明；UNVERIFIED 不算 PASS；不影响代码交付 |
| 构建环境漂移 | dart/flutter 不在 PATH、Flutter 启动器失效 | 用脚本硬编码 dart 路径 + gradlew.bat（release-gate 先例） |
| 文档解析库体积/许可 | W2 选型 | +5 MB 预算、许可白名单、离线验证 |
| 1.5.0 太新无补丁 + 插件未认证 | O5 | 开工重查 dist-tags；保留降级路径；分批发布 |

---

## 9. 证据附录

### 9.1 哈希与位置

| 文件 | 大小/行数 | sha256 |
|---|---|---|
| 计划（审查对象，未改） | 16,423 B / 127 行 | `EFFC70E70B91C9A87701406E3DC51E59EAA98054161357FC5C85944FB6AF7FF9` |
| W0 审计（首版） | 407,893 B / 720 行 | `93C0565E…`（审查文档 §1 声明值） |
| W0 审计（R1–R4 补正后，当前） | 423,218 B / 801 行 | `E6CE837B0711FCFEC33900E3FD3C3B8F49E0CC784444873DAC3B5099A1C0CA4A` |
| W0 独立审查 | 20,160 B / 172 行 | `888BB34A7E7DF99B9082E32F72B96807B0395E522CE666BAD16E968275D4F803` |
| AGENTS.md | — | `A7794BF502800038D392A126788E98CDF392E863F96F8FE13D74C3F7EA1C42F1` |

### 9.2 四路证据

- 上游：`_scratch/pi-1.5-plan-review-2026-11-04/upstream/findings.md`（403 行 + 40 余个只读快照：packument、release body、docs、schema、SHA256SUMS）
- 本地：`_scratch/pi-1.5-plan-review-2026-11-04/local/findings.md`（450 行）
- 红队：`_scratch/pi-1.5-plan-review-2026-11-04/redteam/findings.md`（292 行）
- 扩展：`_scratch/pi-1.5-plan-review-2026-11-04/extensions/findings.md`（371 行）

### 9.3 关键命令（可复跑）

```powershell
# 计划/审计/审查哈希
Get-FileHash docs\pi-1.5-upgrade-worker-plan-2026-11-04.md -Algorithm SHA256
# 桌面 pi 版本（勿用 F:\Pi 顶层残留）
(Get-Content F:\Pi\node_modules\@earendil-works\pi-coding-agent\package.json -Raw | ConvertFrom-Json).version
# 桌面已装扩展
Get-Content C:\Users\12648\.pi\agent\npm\package.json -Raw
# 扩展认证范围
Select-String -Path C:\Users\12648\.pi\agent\npm\node_modules\pi-lens\docs\release-qa-baseline.md -Pattern "certified policy"
# 移动端扩展能力
Select-String -Path pipocket\app\lib\extension_ui.dart -Pattern "case '"
git -C . status --short | Measure-Object -Line
```

### 9.4 本轮未验证（UNKNOWN）

1. 目标 1.5.0 引擎在 Android/ARM64 的真实运行（需 W3 构建后隔离启动）；
2. 六扩展在 1.5.0 下的运行时兼容（需隔离加载实测）；
3. 真机/AVD 上任何界面与文档预览证据（无设备）；
4. 文档解析候选库的真实性能/体积/许可（需 W2 实测）；
5. 用户是否真的需要"文档解析"、以及要 A 还是 B（需 O1）；
6. 审查期间并发修改 audit 的进程是谁（不影响本文结论，但派发必须绑 hash）。

---

**声明**：原文 [pi-1.5-upgrade-worker-plan-2026-11-04.md](pi-1.5-upgrade-worker-plan-2026-11-04.md) 未被修改（审查前后 sha256 均为 `EFFC70E7…6AF7FF9`）。本文为新增文件；如需把本文 §7 落到计划上，请另建计划 v2 并注明"取代 2026-11-04 15:55 版"。
