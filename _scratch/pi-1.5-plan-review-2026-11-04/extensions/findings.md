# 扩展审计：本机已装六个 npm 扩展 + magpie.ts 的源码事实与移动端可达性

日期：2026-11-04。审计者：extension-analyst（独立只读核查，不继承主对话）。任务：task-4。
范围：`C:\Users\12648\.pi\agent\npm` 六个 npm 包 + `C:\Users\12648\.pi\agent\extensions\magpie.ts`；对照 pi 1.5.0（桌面已装）与移动端宿主 Flutter 源码。

**约束声明（FACT）**：本轮全程只读。未修改 docs/、pipocket/、`C:\Users\12648\.pi` 下任何配置；未安装/升级/删除 npm 包；未构建；未操作设备；未发起计费模型调用；未读取 auth.json。唯一写入 = 本目录 findings.md。

---

## 0. 结论摘要（先看）

| # | 结论 | 级别 | 关键证据 |
|---|---|---|---|
| S1 | 六个包**不在 `F:\Pi\node_modules`**，实际安装于 `C:\Users\12648\.pi\agent\npm\node_modules`；`F:\Pi` 只是 pi CLI 的 npm prefix | P1（计划/审计若按错路径盘点会全空） | 见 §1.1 |
| S2 | 已装扩展实例是 **7 个**（6 npm + `magpie.ts` 本地扩展，后者由 `~/.pi/agent/extensions/*.ts` 自动发现），不是 6 个 | P1 | 见 §1.2 / §6 |
| S3 | **pi-lens 4.4.8 的认证宿主范围显式排除 pi 1.5.0**：`>=0.86.1 <1.5.0`，验证表最后一行为 1.4.0 | **P0** | 见 §4.1 |
| S4 | 移动端 `extension_ui.dart` 完整覆盖 pi 1.5.0 文档的 9 种 `extension_ui_request`，且 pi 1.5.0 `ctx.mode="rpc"`、`ctx.hasUI=true` | FACT（利好） | 见 §5.1 |
| S5 | 但 `setWidget` 的**工厂函数形态在 RPC 被 pi 丢弃**，因此 rpiv-todo 覆盖层、pi-powerline-footer 六个 widget 在移动端**不可见** | P1 | 见 §4.2 / §4.5 |
| S6 | `setFooter/setHeader/setEditorComponent/custom` 在 RPC 全是 no-op ⇒ **pi-powerline-footer 的立身功能整体不可达（仅终端）** | P1 | 见 §4.5 |
| S7 | rpiv-ask-user-question 2.15.0 **自带 RPC 回退通道**（select/input 逐题走），移动端对话框可用 | FACT（利好） | 见 §4.3 |
| S8 | `set_editor_text` 在移动端**只存不消费**（全 lib 仅 extension_ui.dart 三处引用），扩展写输入框的功能静默失效 | P2 | 见 §5.3 |
| S9 | 移动端 `widgets` 以 **placement** 为键而非 pi 协议的 `widgetKey`，多扩展会互相覆盖/误清 | P1 | 见 §5.4 |
| S10 | 桌面已装扩展与移动端 App 私有 pihome 是**两套目录**，桌面六包不会自动出现在设备上；App 有内建 `pi install` 通道（npm 可用、git 不可用） | P1 | 见 §5.5 |
| S11 | 六个包均**未使用** `Type.Refine/BigInt/Undefined/Codec/Format.Set` 等 pi-schema 非 JSON Schema 特性 ⇒ 1.5.0 工具参数破坏性变更对本组低风险 | FACT/INFERENCE | 见 §3.1 |
| S12 | 唯一用 `pi.exec` 的是 pi-subagents（probeModel，未传 maxBuffer）；1.5.0 新增可选 maxBuffer（默认 256 MiB）不破坏它 | FACT | 见 §3.2 |
| S13 | 两个 rpiv 包不在 `extensionChangelogVersions` 的原因：**包内无 CHANGELOG.md**，pi 只在 `changelogPath` 存在时记录 | FACT | 见 §6.2 |

---

## 1. 定位：实际安装路径与实际版本（FACT）

### 1.1 路径更正

命令：`Get-ChildItem 'F:\Pi\node_modules'` → 只有 `@anthropic-ai/@aws/@earendil-works/...` 等 CLI 依赖，**无 pi-web-access / pi-lens / pi-powerline-footer / pi-subagents / @juicesharp**。

`F:\Pi\package.json`：
```json
{ "dependencies": { "@earendil-works/pi-coding-agent": "^1.1.0" } }
```
`C:\Users\12648\.pi\agent\settings.json`：`"npmCommand": ["npm","--prefix","F:\\Pi"]` —— 该 prefix 是 **pi CLI 自身**的安装位置，不是扩展的安装位置。

真正的扩展安装根（FACT）：`C:\Users\12648\.pi\agent\npm\node_modules`（`npm/package.json` 名为 `pi-extensions`，private，声明 6 个依赖）。
pi 侧对应逻辑：`core/package-manager.js` `getNpmInstallRoot` → user scope = `join(agentDir,'npm')`（pi 1.5.0 `dist/bundle/chunks/chunk-44DLKSKE.js:505`）。

### 1.2 版本与来源（settings.json `packages` + npm/package.json 声明范围 + package-lock 解析结果）

| 包 | 声明范围（.pi/agent/npm/package.json） | lockfile 解析版本 | package.json version | 入口（pi.extensions） |
|---|---|---|---|---|
| pi-web-access | ^0.46.0 | 0.46.0 | 0.46.0 | `./dist` |
| @juicesharp/rpiv-ask-user-question | ^2.15.0 | 2.15.0 | 2.15.0 | `./index.ts` |
| @juicesharp/rpiv-todo | ^2.15.0 | 2.15.0 | 2.15.0 | `./index.ts` |
| pi-lens | ^4.4.8 | 4.4.8 | 4.4.8 | `./dist/index.js` + skills |
| pi-powerline-footer | ^0.22.0 | 0.22.0 | 0.22.0 | `./index.ts` |
| pi-subagents | ^0.84.0 | 0.84.0 | 0.84.0 | `./bundle/index.js` + skills + prompts |

命令与输出（节选）：
```
# .pi/agent/npm/package-lock.json:2662,2704,2715,2755,367,396
"node_modules/pi-lens": { "version": "4.4.8", "resolved": "https://registry.npmjs.org/pi-lens/-/pi-lens-4.4.8.tgz" ... }
"node_modules/pi-subagents": { "version": "0.84.0" ... }
"node_modules/pi-powerline-footer": { "version": "0.22.0" ... }
"node_modules/pi-web-access": { "version": "0.46.0" ... }
"node_modules/@juicesharp/rpiv-ask-user-question": { "version": "2.15.0" }
"node_modules/@juicesharp/rpiv-todo": { "version": "2.15.0" }
```
附带依赖：`@juicesharp/rpiv-config@2.15.0`（两个 rpiv 包的共享依赖，无 changelog）。

**settings.json（原文）**：
```json
"packages": ["npm:pi-web-access","npm:@juicesharp/rpiv-ask-user-question","npm:@juicesharp/rpiv-todo","npm:pi-lens","npm:pi-powerline-footer","npm:pi-subagents"],
"lastChangelogVersion": "1.5.0",
"extensionChangelogVersions": {
  "{\"source\":\"npm:pi-web-access\",\"scope\":\"user\"}": "0.46.0",
  "{\"source\":\"npm:pi-lens\",\"scope\":\"user\"}": "4.4.8",
  "{\"source\":\"npm:pi-powerline-footer\",\"scope\":\"user\"}": "0.22.0",
  "{\"source\":\"npm:pi-subagents\",\"scope\":\"user\"}": "0.84.0" }
```
⇒ `lastChangelogVersion=1.5.0`（INFERENCE：该键由交互启动写入，`core/settings-manager.js:515-519`；值是 1.5.0 ⇒ 桌面 pi 跑过 1.5.0，与用户「桌面端已升到 1.5.0」一致；反证条件：若该键可被手工编辑则不能单独作证）；六包均为 10-25 ~ 11-01 发布（≤6 天前），**不存在「装的是很旧的版本」**（版本历史见 §4）。

### 1.3 7 个扩展实例（含本地扩展）

```
C:\Users\12648\.pi\agent\extensions\magpie.ts      (4395B)   ← 本地扩展，自动发现
C:\Users\12648\.pi\agent\npm\node_modules\...        ← 6 个 npm 包
```
pi 1.5.0 `docs/extensions.md:131`：`~/.pi/agent/extensions/*.ts` = Global (all projects) 自动发现。⇒ `magpie.ts` 属「已安装扩展」，且**不在 settings.json 的 packages 里**，只按文件发现。

---

## 2. 逐包入口/UI/副作用（FACT，均为本机已装源码）

### 2.1 pi-web-access 0.46.0

- 入口：`index.ts:757 export default function (pi: ExtensionAPI)`；`pi.extensions=["./dist"]`，dist 内 `dist/index.js`（1,187,815B 打包产物）。
- 工具（默认名，`web-tool-core.ts:151-156`）：`web_search` / `source_check` / `fetch_content` / `get_search_content`；注册点 `index.ts:1429,1984,2005,2196`。
- 命令：`websearch`(2306) / `curator`(2573) / `google-account`(2615) / `search`(2663)。
- 事件：`tool_call`(1407)、`session_start`(1411)、`session_tree`(1416)、`session_shutdown`(1418)。
- 交互 UI：`ctx.ui.theme`(679)、**`ctx.ui.setWidget("web-activity", lines)`(703)（字符串数组形态）**、清除(1398)、`ctx.ui.notify`(1382,2323,2348,2487,2519,2568,2589,2597,2669,2701,2727)、`ctx.ui.select`(2686,2696)。
- 外部命令：`spawn("xdg-open")`(540)、`pi.exec("open"/"cmd")`(556-557)、`execFileSync("npm",["root","-g"])`(581)。
- 网络：`undici` 依赖 + 各搜索/抓取 provider（fetch/search 大量）。→ 工具本体必须联网。
- 原生模块：无 `.node`（依赖 defuddle/linkedom/turndown/unpdf 均纯 JS）。`engines.node>=22.19.0`。

### 2.2 @juicesharp/rpiv-ask-user-question 2.15.0

- 入口：`index.ts:57 export default function (pi)` → `registerAskUserQuestionTool` + `registerAskUserQuestionReconciler`。
- 工具：`ask_user_question`（`ask-user-question.ts:86` 常量、`476-527` 注册）。注意 `exposure: "model-only"`(481)。
- **RPC 专门回退**：`ask-user-question.ts:508-526` 判 `ctx.mode === "rpc" && hasDialogUI(ctx.ui)` → `runRpcPath`；`rpc-fallback.ts:88-204` 用 `ui.select`/`ui.input` 逐题走（多选退化成分隔数字文本输入）；`rpc-fallback.ts:50-53 hasDialogUI` 只要求 select+input 是函数。
- TUI 主路径：`ctx.ui.custom`(312)、`ctx.ui.onTerminalInput`(170-172)、`ctx.ui.notify`(188,263)、外部编辑器 `spawn`（`state/external-editor.ts:19`）。
- 事件：`pi.events.on(ASK_USER_ANSWER_EVENT)`（`answer-channel.ts:70`）、`pi.on("before_agent_start")`（`reconcile.ts:46`）、`pi.on("session_start")` 等（见 events.ts）。
- 工具名清单/无网络/无原生模块；依赖 `@juicesharp/rpiv-config`。

### 2.3 @juicesharp/rpiv-todo 2.15.0

- 入口：`index.ts:128 export default function (pi, importOverlay)`。
- 工具：`todo`（`tool/types.ts:11`，注册 `todo.ts:72`）；命令：`todos`（`tool/types.ts:13`，注册 `todo.ts:118`，实现处 `todo.ts:122-153` 用 `ctx.ui.notify`）。
- 快捷键：`pi.registerShortcut(...)`（`index.ts:163`）—— TUI 专属。
- 事件：`session_start`(194)、`session_compact`(219)、`session_tree`(223)、`session_shutdown`(227)、`tool_execution_end`(264)、`agent_start`(287)。
- **widget 用工厂函数**：`todo-overlay.ts:64-79` `uiCtx.setWidget(WIDGET_KEY, (tui, factoryTheme) => ({...}), {placement:"aboveEditor"})`；清除 `57,227`。`WIDGET_KEY="rpiv-todos"`(23)。
- 无网络、无原生模块、无 `pi.exec`。

### 2.4 pi-lens 4.4.8

- 入口：`dist/index.js`（6,038,464B 打包），尾部 `export { index_default as default }` + `index_default(pi)`；`pi.extensions=["./dist/index.js"]` + skills。
- 工具（`dist/index.js` 附近 5942-6025 的名字表）：`ast_grep_search`、`ast_grep_replace`、`ast_grep_outline`、`lsp_navigation`、`lens_diagnostics`、`lens_diagnostic_mark`、`pi_lens_activate_tools`（注册 `156660-156703`，并 `pi.setActiveTools/getActiveTools` 惰性开关 156710）。
- 命令：`lens-toggle`、`lens-context-toggle`、`lens-widget-toggle`、`lens-tdi`、`lens-map`、`lens-health`（156250-156337）。
- 事件：`pi.on("context")`、`pi.on("context_with_system")`（文件尾部）、`resources_discover`(156704) 等。
- 外部进程：多处 `import { spawn, spawnSync } from "node:child_process"`（10356,13262,14363,38993,81716,132126）——语言服务器/linter/formatter。
- **原生模块**：`@ast-grep/napi` 运行时依赖；本机实际装到平台包 `@ast-grep/napi-win32-x64-msvc`，二进制 `ast-grep-napi.win32-x64-msvc.node`（7,940,608B）。加载是惰性 try/catch（`dist/index.js:69550-69563 loadAstGrepNapi`），失败降级为「规则跳过」（97819 `every ${binding.ruleLanguage} rule is skipped in-process this session`）。
- 网络：无直接 HTTP 依赖；但 `engines.node>=22.19.0`。

### 2.5 pi-powerline-footer 0.22.0

- 入口：`index.ts:1236 export default function powerlineFooter(pi: ExtensionAPI)`（136,105B 源码）。
- 命令：`reply`(2520)、`queue`(2528)、`powerline`(2623)、`stash-history`(2711)、`bash-mode`(2724)、`powerline-perf`(2744)、`bash-reset`(2760)、`vibe`(2784)。
- 事件：20+ 个（`session_start`1863、`session_shutdown`1926、`tool_result`1975、`user_bash`1995、`model_select`2007、`thinking_level_select`2013、`session_tree`2019、`session_info_changed`2027、`before_agent_start`2033、`input`2055、`agent_start`2105、`message_update`2113、`message_start`2125、`message_end`2133、`turn_end`2146、`session_before_compact`2152、`session_compact`2164、`session_compact_failed`2181、`agent_settled`2185、`tool_call`2190、`agent_end`2489）。
- **TUI 专属核心**：`ctx.ui.setEditorComponent`(3454,3558,2651)、`ctx.ui.setFooter`(3560,2652)、`ctx.ui.setHeader`(3630,2236,2653)、`ctx.ui.custom`(1469,3656)；widget 全部工厂函数（3180-3230）。
- 输入框/状态：`ctx.ui.setEditorText`(1804,2051,2334,2342,2349,2409,2441,2450)、`ctx.ui.getEditorText`(108,2051)、`ctx.ui.setStatus`(1904,2443,2451,2644)。
- 有 `ctx.hasUI` 门（1207-1232,1903,1911,2037,2067）与 `ctx.mode`（1913 传 `shouldShowStartupWelcome`）。**RPC 下 hasUI=true**（见 §5.1），这些门不会把功能整体关掉，只是空转。
- 无 `pi.exec`、无原生模块、无网络（仅本地 git/文件）；`pi-tui` 运行时 import 大量符号（`index.ts:8`）。

### 2.6 pi-subagents 0.84.0

- 入口：`index.js`（880B 薄壳）→ `process.env.PI_SUBAGENT_CHILD==="1"` 时返回 undefined，否则 `./src/extension/index.js`；`pi.extensions=["./bundle/index.js"]` + skills + prompts。
- 工具：`subagent`（`bundle/chunk-235AWJUQ.js:8905` 等）。
- 事件：扩展事件订阅（走 src/extension）+ 大量 `ctx.ui.*`。
- 交互 UI：`ctx.ui.custom`(chunk-235AWJUQ.js:4495,5355)、`ctx.ui.select`(4504,4542,4666)、`ctx.ui.confirm`(5490、chunk-JG4QKI5M.js:15310,15363,15415,15530)。
- **子进程**：`getPiSpawnCommand`（`bundle/chunk-LNRJCP2Y.js:1446+`）解析 `PI_SUBAGENT_PI_BINARY` → `process.execPath` → `resolvePiCliScript`，最后回落 `"pi"`；`pi.exec` 用于 `probeModel`（`chunk-235AWJUQ.js:2873-2889`，只传 `{cwd,timeout:45e3}`）。
- 依赖：`@js-temporal/polyfill/acorn/jiti/undici/yaml`；无 `.node` 原生模块；网络：`undici`（用于某些 provider/会话下载，另见 README）。
- peer：`@earendil-works/pi-ai >=1.2.0`（见 §4.4 的版本核对）。

---

## 3. 与 pi 1.5.0 破坏性变更的逐项对照（FACT + INFERENCE）

pi 1.5.0 变更原文（本机 `F:\Pi\node_modules\@earendil-works\pi-coding-agent\CHANGELOG.md`，`## [1.5.0] - 2026-11-02` 在第 3 行）：

| 变更 | 原文行 | 对六包的影响 |
|---|---|---|
| 工具参数校验迁移到 `@earendil-works/pi-schema`；`Type.Refine/BigInt/Undefined/Codec/Format.Set` 不再生效 | `CHANGELOG.md:14`；细则 `docs/extensions.md:172-182` | 六包工具 schema 中**均未命中**这些特性（见 §3.1）⇒ 低风险 |
| `pi.exec()` 新增 `maxBuffer`，结果新增 `truncated` | `CHANGELOG.md:19,47,48`；`docs/extensions.md:1881-1890` | 仅 pi-subagents 调 `pi.exec`，未传 maxBuffer、不读 truncated ⇒ 兼容 |
| 扩展更新日志（`pi.changelogPath` 或包根 `CHANGELOG.md`） | `CHANGELOG.md:7,18` | 解释 settings 里 4/6 条记录（§6.2）；且**只在交互模式展示**（§6.2） |
| `ctx.ui.custom()` 新增 `blocked` 选项 | `CHANGELOG.md:24` | RPC 下 custom 仍返回 undefined ⇒ 与本组无关（rpiv/pi-subagents 已有回退） |

### 3.1 六个包对 pi-schema 专属 TypeBox 特性的使用：0 命中（FACT）

命令：对六包目录 `Get-ChildItem -Recurse -Include *.ts,*.js | Select-String -Pattern '\.Refine\(|\.BigInt\(|Type\.Undefined|Format\.Set|Type\.Codec|pi-schema'`
```
pi-web-access count=0 ; pi-lens\dist count=4（全部是 process.hrtime.bigint()，与 schema 无关）
pi-subagents\bundle count=0 ; @juicesharp/rpiv-todo count=0 ; @juicesharp/rpiv-ask-user-question count=0 ; pi-powerline-footer count=0
```
唯一相关命中：`pi-web-access/index.ts:123 return Type.Unsafe<T[number]>({...})` —— `Type.Unsafe` 仅输出 JSON Schema 片段，不属于上面被禁用的语义（INFERENCE：仍需 W4 用实际参数跑一次 P-S2 类探针确认），**反证条件**：若 pi-schema 对 `Type.Unsafe` 产物额外收紧，则以 P-S2 实测结果推翻本结论。

### 3.2 宿主符号/模块解析核对（FACT：全部存在）

桌面 pi 1.5.0 的宿主副本在**嵌套**目录：`F:\Pi\node_modules\@earendil-works\pi-coding-agent\node_modules\@earendil-works\{pi-ai,pi-tui,pi-schema,...}=1.5.0`；顶层 `F:\Pi\node_modules\@earendil-works\pi-ai` 是 **1.1.0 残留**（旧安装残留，FACT；可能是 local-verifier 范围内的环境问题）。

- 六包运行时用到的宿主符号在 1.5.0 中均存在：`CURSOR_MARKER,isKeyRelease,SelectList,truncateToWidth,TUI_KEYBINDINGS,visibleWidth,decodeKittyPrintable,fuzzyFilter,matchesKey,wrapTextWithAnsi,Markdown,Editor,Text,Key`（pi-tui 1.5.0 `dist/index.d.ts` 全 True）；`CustomEditor,SessionManager,estimateTokens,sessionEntryToContextMessages,getMarkdownTheme`（pi-coding-agent 1.5.0 `dist/index.d.ts` 全 True）。
- pi-ai 1.5.0 仍导出六包所用符号：`isRetryableAssistantError`(retry.d.ts:57)、`getCurrentSystemMessage`(transcript.d.ts:32)、`toToolDeclaration`(transcript.d.ts:43)、`declarationsEqual`(transcript.d.ts:52)、`StringEnum`(string-enum.d.ts:13)、`clampThinkingLevel`(models.d.ts:272)；exports 有 `.`、`./compat`、`./providers/*`、`./utils/*`、`./oauth`。

**直接消费 pi-ai 的包（回答审查 R2 的「是否存在消费者」）**：
- `pi-subagents`：`bundle/chunk-7BWGNDNK.js:3059` `import { declarationsEqual, getCurrentSystemMessage, toToolDeclaration } from "@earendil-works/pi-ai"`；`chunk-7BWGNDNK.js:8461 isRetryableAssistantError`；`chunk-DZDETGRJ.js:7105-7108` 子路径清单含 `/compat`、`/oauth`、`/providers/all`。→ **有静态命名导入消费者**，1.5.0 若删任何符号=加载即失败（当前核对未删）。
- `pi-web-access`：`dist/index.js:12445 clampThinkingLevel`、`12568/12824 import("@earendil-works/pi-ai/compat")`（动态、有 race/abort 包装）。
- `rpiv-todo`：`tool/types.ts:1 import { StringEnum } from "@earendil-works/pi-ai"`。
- `pi-powerline-footer`：仅 `import type`（`index.ts:7`、`token-stats.ts:1`、`working-vibes.ts:5`）⇒ 运行时无依赖。
- `pi-lens`、`rpiv-ask-user-question`：0 命中。

---

## 4. 本地 CHANGELOG/README 版本历史与兼容声明（FACT）

### 4.1 pi-lens —— 唯一有「认证宿主范围」的包，且排除 1.5.0（**P0**）

`CHANGELOG.md` 版本序列（本机）：`4.4.8 - 2026-11-01`(:19)、`4.4.7 - 2026-10-29`(:168)、`4.4.6 - 2026-10-27`(:251)、`4.4.5 - 2026-10-25`(:288)…

`CHANGELOG.md:308`（4.4.5 段落）：
> **pi 1.4 is supported (refs #4741)** — the tested host range now runs from pi 0.86.1 up to, **but not including, 1.5.0**. pi 1.4 passes the release-QA matrix against a real pi…

`docs/release-qa-baseline.md:174`：
> The certified policy is `>=0.86.1 <1.5.0`, and this table is the whole verified set…

`docs/release-qa-baseline.md:179-188` 验证表最后一行 = `| 1.4.0 | 2026-10-22 | 75a1a3c... | 15 pass / 1 skipped |`（**无 1.5.0 行**）。`docs/release-qa-baseline.md:157-158`：`0.86–1.4 are in-window`。`README.md:171` 只说下限 `a pi host of 0.86.1 or newer`（README 未写上界，**以 docs/release-qa-baseline.md 为准**）。

⇒ 4.4.8（2026-11-01）发布时 pi 1.5.0 尚未发布（1.5.0 = 2026-11-02），**pi-lens 已装版本对 1.5.0 属未认证区间**。

### 4.2 pi-web-access 0.46.0（2026-10-28）

- 版本序列：`0.46.0 - 2026-10-28`(:5)、`0.45.0 - 2026-10-25`(:38)、`0.44.0 - 2026-10-20`(:78)。
- 无「认证宿主范围」段落；历史兼容声明只有 `CHANGELOG.md:365`「Globally installed Pi no longer shows a false "requires Pi 0.86.1 or newer" warning」。
- TypeBox 相关（说明它关心宿主 typebox 供给）：`:354`、`:366`、`:764`。
- 与 1.5.0 直接相关的风险点：动态 `import("@earendil-works/pi-ai/compat")` + `clampThinkingLevel`（§3.2）；`pi.exec("open"/"cmd")` 在 Android 无这些命令（§2.1）。

### 4.3 pi-powerline-footer 0.22.0（2026-10-29）

- 版本序列：`0.22.0 - 2026-10-29`(:5)、`0.21.0 - 2026-10-23`(:21)。
- peer 只有下限且开放：`@earendil-works/pi-ai|pi-coding-agent|pi-tui >=0.81.0`（package.json）；CHANGELOG 历史兼容声明例：`:352`「Pi 0.76 compatibility」、`:816`「Compatible with pi-tui 0.47.0 breaking change: CustomEditor constructor now requires tui as first argument」。
- ⇒ 无 1.5.0 声明（也无不兼容声明）；但立身功能在 RPC 是 no-op（§4.5）。

### 4.4 pi-subagents 0.84.0（2026-10-28）

- 版本序列：`0.84.0 - 2026-10-28`(:5)、`0.83.1 - 2026-10-27`(:22)。
- `0.84.0` 是**安全修复版**：`CHANGELOG.md:9-16`「Workflow scripts could reach the Pi process outside their sandbox. Upgrade to this version; see GHSA-6v8j-6w28-2w8r」。
- **peer 声明 `@earendil-works/pi-ai >=1.2.0`（package.json）**；桌面实际宿主 = 嵌套 pi-ai **1.5.0**（满足），但顶层残留的 1.1.0 若被解析则不满足（FACT：两种副本并存；INFERENCE：Node 从 pi-coding-agent 内解析优先拿 1.5.0）。
- 历史兼容声明：`:854`「requires Pi 0.85.0 or newer」；`:667`「Pi hosts compiled with Bun are found from Pi's package directory…」。

### 4.5 两个 rpiv 包 2.15.0（无 CHANGELOG.md）

目录清单（`Get-ChildItem`）：只有 `README.md/LICENSE/docs/locales/state/tool/view/*.ts`，**无 CHANGELOG.md**；`package.json.files` 也未列 CHANGELOG。README 只描述功能（rpiv-todo README:58「The overlay never eats your terminal」:84 配置表），**无 pi 版本兼容声明**。

---

## 5. 移动端侧事实（Flutter 宿主 + 内嵌引擎）

### 5.1 协议覆盖：9/9 命中（FACT，利好）

pi 1.5.0 `docs/rpc-extension-ui.md:7-8`：对话框 `select/confirm/input/editor`（阻塞等回执）+ fire-and-forget `notify/setStatus/setWidget/setTitle/set_editor_text`；`:25`「`ctx.mode` is `"rpc"` and `ctx.hasUI` is `true`」；`:16-24` 列出 RPC 限制（`custom()` 返回 undefined、`setFooter/setHeader/setEditorComponent/addAutocompleteProvider/setToolsExpanded` 全 no-op、`getEditorText()` 返回空串、`getTheme` 未定义）。
代码级确认（pi 1.5.0 `dist/modes/rpc/rpc-mode.js`）：`:230-232 session.bindExtensions({ uiContext, mode: "rpc" })`；`:84-86` select/confirm/input → `createDialogPromise`；`:123-136 setWidget` **仅接受 `undefined` 或字符串数组，工厂函数被忽略**；`:137-142 setFooter/setHeader` 空实现；`:152-155 custom()` 返回 undefined；`:169-173 getEditorText()` 返回 `""`。

移动端 `pipocket/app/lib/extension_ui.dart`：`:149-177` 解析 9 种 method（`select/confirm/input/editor/notify/setStatus/setWidget/setTitle/set_editor_text`），未知 method `:175-176 return null`（只落盘不崩）；回执 `:204-210` 组 `extension_ui_response`；`:216-224 cancelAll()` 引擎停止时统一回 cancelled。`pipocket/app/lib/extension_ui_host.dart`：`:46-61` 分发 → `:66-96 select`（bottom sheet）、`:98-114 confirm`、`:116-140 input`、`:142-143 editor`、`:145-158 notify`（SnackBar）。全局宿主挂在 MaterialApp.builder（`:1-4` 注释）。

⇒ **协议层无缺口**，六个包用到的对话框方法都在覆盖范围内。

### 5.2 引擎侧：App 跑的是 1.3.0，且用私有 pihome（FACT）

- `pipocket/app/assets/engine/engine_manifest.json` = `{"assetVersion":12,"piVersion":"1.3.0"}`；`assets/engine/pi.tgz` 内 `pi-apk/package.json` = `"name":"@earendil-works/pi-coding-agent","version":"1.3.0"`，`engines.node>=22.19.0`，deps 含 `@earendil-works/pi-ai: 1.3.0`。⇒ 移动端内嵌引擎是 **pi 1.3.0 / pi-ai 1.3.0**，不是 1.5.0（与计划 W3 目标一致）。
- `pipocket/app/lib/engine_service.dart:679-686`：启动 env 含 `'PI_CODING_AGENT_DIR': home`，`home = '${support.path}/pihome'`（:644）；`:681` `'HOME': support.path`。
- ⇒ 桌面 `C:\Users\12648\.pi\agent\npm` 下的六包**不在** App 的 pihome 里。

### 5.3 扩展输入通道：`--extension` 只来自 engine_args，不是 npm 包（FACT）

- `engine_service.dart:669-671`：`for (final e in ((extra['extensions'] as List?) ?? const [])) ... ['--extension', e.trim()]`；`:673-678` 追加 `--mode rpc`。`settings_manager.dart:148-167` 的 `engineExtensions/setEngineExtensions` 维护 `engine_args.json` 的 `extensions`（界面：`settings_page.dart:1110-1112`）。
- npm 包走 **pihome/settings.json 的 `packages`**（pi 自己装载）；`settings_page.dart:1105-1107` 可编辑 `packages`，`:1129-1132` 的内嵌 node 面板执行 `pi install / remove / list`，并注明「npm 来源可用…git 来源仍不可用」。

### 5.4 扩展命令可达（FACT）

- `engine_service.dart:404-414` 拉 `get_commands` 存 `piCommands`；`chat_page.dart:986-1005`：命中 `piCommands` 的命令名 → 以 `prompt` 帧原样转发（`/name args`，`rpcNoWait`，注释说明「扩展命令在 pi 进程内跑」）；未命中 → `:1006-1011` 本地提示、**不发模型**。
- ⇒ 六包注册的 `/todos`、`/websearch`、`/search`、`/curator`、`/google-account`、`/lens-*`、`/powerline`、`/reply`、`/queue`、`/vibe`、`/stash-history`、`/bash-mode`、`/bash-reset`、`/powerline-perf`、`/lens-health` 等都能从手机输入框转发执行。

### 5.5 fire-and-forget 的落地现状（FACT/P1）

- `extension_ui.dart:125-129` 存 `statusText/widgets/lastTitle/editorText`；`ui/engine_page.dart:898-916` 只在**引擎页的卡片**里渲染 `lastTitle/statusText/widgets`（文本行）。聊天页不渲染。
- `widgets` 的键是 **placement**：`extension_ui.dart:165-170` 解析时不读 `widgetKey`；`:188-193` `widgets[w.widgetPlacement] = w.widgetLines` / `widgets.remove(w.widgetPlacement)`。pi 协议帧 **带 `widgetKey`**（`docs/rpc-extension-ui.md:138`、`rpc-mode.js:130`）⇒ 两个扩展同 placement 会互相覆盖；某扩展 `setWidget(key, undefined)` 会清空同 placement 的**所有** widget。
- `editorText`：全 `lib/` grep 只有 `extension_ui.dart:129,197,222` 三处（写/清），**没有任何消费者**（composer 不读它）⇒ 扩展 `setEditorText`（如 powerline 的 `/reply`、引用回复）在移动端无效。
- `lastTitle` 同理只有引擎页展示，不影响。

---

## 6. 移动端可达性分级（逐包，双侧证据）

分级定义：**RPC 可用** = 无需改 App 即可用；**需适配** = 现有代码有缺口/降级；**不可用** = 本机环境下无法工作；**仅终端** = 功能依赖 TUI，RPC 下必然不可见。

| 包 | 分级 | 扩展侧证据 | 移动端侧证据 | 说明 |
|---|---|---|---|---|
| pi-web-access | **RPC 可用（工具）/ 需适配（交互）** | 工具注册 `index.ts:1429,1984,2005,2196`；`setWidget("web-activity", lines)` 字符串数组 703（RPC 会发帧）；`notify` 可用；`select` 2686/2696 可用 | `extension_ui.dart:149-177`（notify/select 解析）+ `extension_ui_host.dart:66-96,145-158`；widget 仅引擎页 `engine_page.dart:911-915` | 工具本身在引擎进程内，联网即可用；活动 widget 只在引擎页可见；`/curator` 打开浏览器（`index.ts:540,556-557`）Android 无 `open/cmd` ⇒ 需适配 |
| rpiv-ask-user-question | **RPC 可用** | `ask-user-question.ts:508-526` 显式 rpc 分支；`rpc-fallback.ts:88-204` 仅用 select+input；`rpc-fallback.ts:50-53` 门槛 = select+input 是函数 | `extension_ui_host.dart:66-96 select`、`:116-140 input`；`rpc-mode.js:84-86` 发帧 | 每题一个对话框、多选退化为「输入序号/自定义文本」；长标题/选项需滚动（见 §7.2） |
| rpiv-todo | **RPC 可用（工具）/ 仅终端（覆盖层）** | 工具 `todo`（`tool/types.ts:11`）、命令 `todos`；覆盖层是**工厂函数 widget** `todo-overlay.ts:64-79` | `rpc-mode.js:123-136` 丢弃工厂函数；`engine_page.dart:898-916` 只渲染字符串数组 widget | 模型能读写 todo（工具结果可见），但「常驻 todo 面板」在 App 内不可见；`registerShortcut` 无效（`index.ts:163`） |
| pi-lens | **不可用（1.5.0 未认证）/ 需适配（Android 原生）** | `docs/release-qa-baseline.md:174` 认证 `>=0.86.1 <1.5.0`；`:179-188` 无 1.5.0 行；`CHANGELOG.md:308` 同 | 移动端引擎将升 1.5.0（`engine_manifest.json` → W3）；`@ast-grep/napi` 本机只有 win32 二进制（§2.4） | ①必须先确认上游是否有支持 1.5.0 的新版 pi-lens（本机 CHANGELOG 无此条目）；②Android 上 `@ast-grep/napi` 无匹配二进制（INFERENCE，需设备验证）；③LSP 子进程依赖主机装有 typescript-language-server 等 |
| pi-powerline-footer | **仅终端** | 核心 = `setFooter`(3560)/`setHeader`(3630)/`setEditorComponent`(3454)/工厂 widget(3180-3230) | `rpc-mode.js:137-142` setFooter/setHeader 空实现；`docs/rpc-extension-ui.md:18`；widget 工厂被丢 `rpc-mode.js:123-136` | 状态栏/编辑器美化全部不可见；命令仍可转发但 `/powerline`、`/vibe` 内用 `ctx.ui.custom`（1469/3656）⇒ RPC 返回 undefined；`setEditorText` 也被 App 丢弃（§5.5） |
| pi-subagents | **需适配/未验证** | 工具 `subagent`；子进程解析 `chunk-LNRJCP2Y.js:1446+`；`pi.exec` 探测 `chunk-235AWJUQ.js:2873-2889`；`ctx.ui.custom`(4495,5355) | `rpc-mode.js:152-155` custom 返回 undefined；`engine_service.dart:679-686` 沙盒 env；`engine_setup.dart:58-63` 只有 libnode.so 可 exec | 前台子 agent 需 spawn `pi`（Android 上 execPath=libnode.so + cli.js，`resolvePiCliScript` 能否命中 = UNKNOWN）；后台跑需要装设备侧依赖；对话框（select/confirm）可用 |

**横向结论（INFERENCE）**：**「扩展能不能被模型当工具用」与「扩展 UI 能不能看见」是两件事**。六个包里工具/命令类能力在 RPC 下大多可用（引擎进程内），而「终端外观类」能力（todo 覆盖层、powerline 状态栏、todo 快捷键）在 RPC 下结构性地不可见——这是 pi 的设计（`rpc-extension-ui.md:14-24`），不是 PiPocket 的缺陷。**反证条件**：若某扩展改用字符串数组 widget 或对话框实现同样功能，则结论需改写。

---

## 7. `magpie.ts` 与 `extensionChangelogVersions` 缺项

### 7.1 magpie.ts 是什么（FACT）

- 路径 `C:\Users\12648\.pi\agent\extensions\magpie.ts`（85 行），文件头注释自述由 magpie 写入（`:1-7`）。
- 内容：`export default async function (pi)`（`:10`）→ 动态 `import("@earendil-works/pi-ai/providers/all")` 取 `builtinProviders().find(p=>p.id==="typesafe")`（`:15-16`），据此 `pi.registerProvider("magpie-systemone", ...)`（`:23-33`）与 `pi.registerProvider("magpie-images", ...)`（`:35-41`）；`draw()` 向 `http://127.0.0.1:3425/v1/images/generations` 发 POST（`:46-58`）。
- 性质：**本地扩展（非 npm 包）**，靠 `~/.pi/agent/extensions/*.ts` 自动发现（`docs/extensions.md:131`）；它**不在** settings.json `packages` 中，所以按「packages 清单」盘点会漏；它注册的是 **provider**（codemode classify / 图像生成），不是工具/命令。
- 兼容性：有防御（`:14-20` 拿不到 `typesafe.classify` 就 return）；依赖 pi-ai 的 `providers/all` 子路径与 typesafe provider。pi 1.5.0 的 `@earendil-works/pi-ai` exports 含 `./providers/*`（§3.2），但 `builtinProviders` 与 `typesafe.classify` 是否仍在 1.5.0 保留 = **UNKNOWN**（需 W1/W4 用隔离配置加载 magpie.ts 验证；本轮未运行扩展）。
- 对移动端：App 的 pihome 里没有此文件；若用户在设备上也不需要 magpie 本地网关，则**与移动端无关**；但 W1 清单必须把它算进「已安装扩展」并标来源=本地。

### 7.2 为什么两个 rpiv 包不在 extensionChangelogVersions（FACT，已回源）

pi 1.5.0 代码路径：
- `dist/core/package-manager.js:482-499 resolvePackageChangelogPath`：`const changelogPath = manifest?.changelogPath ?? "CHANGELOG.md"`，**文件不存在则返回 undefined**；
- `:1957-1962`：只有在 changelogPath 存在时才写 `metadata.changelogPath`；
- `dist/modes/interactive/interactive-mode.js:1037-1058`：遍历扩展，`if (sourceInfo.origin !== "package" || !sourceInfo.baseDir || !sourceInfo.changelogPath) continue;`，首次装记录版本、有更新才升级记录。
⇒ 两个 rpiv 包目录**没有 CHANGELOG.md**、`package.json.pi` 也**没有 `changelogPath`**（`pi` 只有 `image`+`extensions`）⇒ 永远不进入 `extensionChangelogVersions`。这与「有没有升级」无关，**不能用该字段的 4 条记录推断只装了 4 个包**（计划/审计若这么推会错）。

### 7.3 扩展更新日志在 RPC 不可见（FACT）

`getExtensionChangelogUpdates()` 在 `dist/modes/interactive/interactive-mode.js:1034-1058`（交互模式）。命令 `Get-ChildItem 'F:\Pi\node_modules\@earendil-works\pi-coding-agent\dist\modes\rpc' -Filter *.js | Select-String -Pattern 'changelog|Changelog'` → **0 命中**（FACT：RPC 模式无 changelog 实现）。⇒ 计划 W4 第 3 条「扩展更新记录如 RPC 不暴露，先提出证据和实现边界」——**证据已到手：RPC 模式不暴露，属上游终端专属**；移动端要做只能在 App 侧自读 pihome/settings.json + 包内 CHANGELOG（自研，成本另计）。

---

## 8. 给 W1 的「直接可用」输入清单（建议，非计划修改）

### 8.1 清单（可直接粘进 W1 交付）

| 包名 | 实际版本 | 来源 | 安装路径 | 资源类型 | 可达性分级 | 需要的移动端证据 |
|---|---|---|---|---|---|---|
| pi-web-access | 0.46.0 | npm（settings.packages） | `C:\Users\12648\.pi\agent\npm\node_modules\pi-web-access` | 扩展 + 4 工具 + 4 命令 | RPC 可用（工具）/需适配（widget、浏览器） | 设备上 `get_commands` 含 `websearch/search/curator/google-account`；工具调用帧；引擎页 widget 行 |
| @juicesharp/rpiv-ask-user-question | 2.15.0 | npm | `...\@juicesharp\rpiv-ask-user-question` | 扩展 + 工具 `ask_user_question` | RPC 可用 | 真机弹 select + input 并回执，取消路径 |
| @juicesharp/rpiv-todo | 2.15.0 | npm | `...\@juicesharp\rpiv-todo` | 扩展 + 工具 `todo` + 命令 `todos` | RPC 可用（工具）/仅终端（覆盖层） | 工具成功 + 明确「overlay 不可见」的截图 |
| pi-lens | 4.4.8 | npm | `...\pi-lens` | 扩展 + 7 工具 + 6 命令 + skills | **不可用（1.5.0 未认证）** | ①上游是否有支持 1.5.0 的新版本（npm metadata）；②设备上加载是否报错 |
| pi-powerline-footer | 0.22.0 | npm | `...\pi-powerline-footer` | 扩展 + 8 命令 | **仅终端** | 引擎页「扩展状态」是否有残留 status；无则证明空转 |
| pi-subagents | 0.84.0 | npm | `...\pi-subagents` | 扩展 + 工具 `subagent` + skills + prompts | 需适配/未验证 | 子进程能否 spawn（日志）+ 前台/后台各一次 |
| magpie.ts | 无版本（本地文件） | 本地自动发现 | `C:\Users\12648\.pi\agent\extensions\magpie.ts` | 扩展（注册 2 个 provider） | 桌面：待验证；移动端：N/A（pihome 无此文件） | 桌面隔离配置加载是否报错 |

**共同前提（FACT，必须写进 W1）**：以上 6 个 npm 包在桌面 `~/.pi/agent/npm`；移动端 App 用 `PI_CODING_AGENT_DIR=<app support>/pihome`（`engine_service.dart:644,681`）⇒ **不会自动可见**。设备侧要复现，必须在 App 内 `pi install`（`settings_page.dart:1105-1132`，npm 可用/git 不可用）或把包拷进 pihome 的 npm 根。

### 8.2 计划 W1 提示词的模糊处（对应原文行号）

| # | 位置 | 问题 | 建议改法（供 lead 定夺） |
|---|---|---|---|
| A1 | 计划 `:56`「检查资源管理、引擎资产、项目配置及可安全读取的已安装包来源；只输出包名、版本、来源、锁定信息和路径」 | 未给**扩展实际安装根**。按 `F:\Pi\node_modules` 或 `settings.json.npmCommand`（prefix `F:\Pi`）都会**找错**（FACT：六包不在那里） | 明确写出三个候选根：`<pihome>/npm/node_modules`（用户 npm 包）、`<pihome>/settings.json.packages`（登记表）、`<pihome>/extensions/*.ts`（本地扩展）；并注明 `npmCommand.prefix` 是 CLI 位置、不是扩展位置 |
| A2 | 计划 `:20`「W1 扩展清单与兼容审计」+ `:56`「区分内置、项目、自装及设备不可访问」 | 分类**漏掉「本地扩展文件」**（`~/.pi/agent/extensions/*.ts`），会漏 magpie.ts（7 个实例只数到 6） | 分类加一类「本地扩展（文件，无 npm 版本）」 |
| A3 | 计划 `:60`「每个实际发现的包都有状态与证据」 | 未要求区分**桌面主机安装**与**设备 pihome 安装**——本轮已证明是两套目录（§5.2/§5.3） | 验收加一列「安装位置/是否在设备 pihome」，并要求写明「设备未装=未验证」而不是「不兼容」 |
| A4 | 计划 `:57`「查询维护者的发布记录和 1.5.0 兼容声明」 | 六个包里只有 pi-lens 有**机器可读的认证范围且显式排除 1.5.0**；其余 5 个无 1.5.0 声明。若验收要求「有声明」，5/6 会被判不合格 | 验收允许三态：`已声明兼容` / `已声明不兼容` / `未声明（UNKNOWN，需跑 P-E）`；并要求引用**包内文件**（pi-lens 是 `docs/release-qa-baseline.md:174`），不能只引 README |
| A5 | 计划 `:58`「扩展交互」验收 | **「扩展交互」未定义**：pi 有 9 种 `extension_ui_request`，其中 4 种是阻塞对话框、5 种是 fire-and-forget；「通过」判据不同。计划也没说用哪个宿主（桌面 TUI / 桌面 RPC / 移动端） | 拆成三条可判据：①4 种对话框各弹一次并回执（含取消）；②`notify/setStatus/setWidget(字符串)/setTitle/set_editor_text` 各自落到哪里（移动端现状：前 2 可见、widget 仅引擎页、editor_text 丢弃——见 §5.5）；③工厂函数 widget 与 `setFooter/setEditorComponent/custom` 必须判「RPC 不支持」而不是失败 |
| A6 | 计划 `:58`「在临时隔离配置中运行」+ 共用提示词 `:36`「测试不得产生真实计费调用」 | 运行扩展隔离测试需要**启动真 pi 进程**（临时 `PI_CODING_AGENT_DIR`），但计划未说明「是否允许在桌面机上起隔离 pi」「是否允许 `pi install` 到临时目录」；也没说设备上是否允许装测试扩展 | 明确：隔离目录 + 只装本机已装包的**同版本 tarball**；设备侧仅允许用 `probe-` 前缀且同轮删除（对齐 AGENTS.md §5.3⑦） |
| A7 | 计划 `:11`「UNKNOWN：实际已安装扩展清单…」/ `:125` | 该 UNKNOWN 现在**可以被本文件部分关闭**（清单+版本+证书），但计划未写「W0/W1 谁负责回填这条 UNKNOWN」 | W1 验收加一条：回填计划 §一 的 UNKNOWN 条目并给出 `file:line` 证据（本文件即模板） |
| A8 | 计划 `:125`「不要把『所有插件升级』解释为升级未知来源或实际用户配置」 | 与用户「插件已经升级了很多版本」的表述**不矛盾**：本机六包版本都是 10-25 之后发布（≤6 天），确属「近期版本」；但「是否最新」需要 npm registry（另一位核查员负责） | 计划此处可补一句：**本机已装版本已接近上游最新（除 pi-lens 需查是否有 1.5.0 支持版）**；升级动作仍需 `pi install` 逐个固定版本，不做盲升 |

---

## 9. UNKNOWN 清单（含判定所需证据）

1. **pi-lens 是否有支持 pi 1.5.0 的新版本**：本机 CHANGELOG 最高 4.4.8（2026-11-01，认证 <1.5.0）。需要 `npm view pi-lens versions --json` / GitHub releases（公开元数据；另一位核查员 upstream-scout 范围）。
2. **安卓上六个包能否加载**：需要设备（或 Android node 环境）真实 `pi --mode rpc` 启动 + `get_commands` + 引擎日志；本轮未操作设备。
3. **`@ast-grep/napi` 在 Android 是否可用**：本机只有 `win32-x64-msvc` 二进制；`@ast-grep/napi` 的 targets 列表包含 `aarch64-unknown-linux-gnu`（package.json），**不含 android**（bionic）。需要设备验证或查 pi-lens 对 Android 的说明。
4. **pi-subagents 子进程在 Android 能否 spawn `pi`**：`getPiSpawnCommand`（`chunk-LNRJCP2Y.js:1446+`）依赖 `process.execPath`/`resolvePiCliScript`；移动端是 `libnode.so` + `dist/bundle/cli.js`（`engine_setup.dart:85-95`），是否被识别为 standalone/可执行 = UNKNOWN。需要 W4 在设备上跑一次 `subagent`。
5. **pi-lens LSP 在设备上的可用性**：需设备上存在 language server 可执行文件（App 沙盒只有内嵌 bash + libnode，见 `engine_setup.dart:58-63`）；未验证。
6. **magpie.ts 在 pi 1.5.0 是否仍注册成功**：需要隔离配置加载并看 `get_state`/provider 列表；未运行。
7. **上游 1.5.x 是否改了 `pi.exec` 之外的扩展 API**：本轮只核对了 `extensions.md`/`rpc-extension-ui.md`/changelog 1.5.0 段；更深变更需 W0 全量矩阵（另一位核查员）。

## 10. 复核命令附录（全部只读）

```powershell
Get-Content 'C:\Users\12648\.pi\agent\settings.json' -Raw
Get-Content 'C:\Users\12648\.pi\agent\npm\package.json' -Raw
Select-String -Path 'C:\Users\12648\.pi\agent\npm\package-lock.json' -Pattern 'node_modules/(pi-web-access|pi-lens|pi-powerline-footer|pi-subagents|@juicesharp/rpiv-(ask-user-question|todo))"'
foreach($p in @('pi-web-access','pi-lens','pi-powerline-footer','pi-subagents')){ Get-Content "C:\Users\12648\.pi\agent\npm\node_modules\$p\package.json" -Raw }
Get-ChildItem 'C:\Users\12648\.pi\agent\npm\node_modules\@ast-grep' -Force
Get-ChildItem 'C:\Users\12648\.pi\agent\npm\node_modules' -Recurse -Filter '*.node'
Get-Content 'C:\Users\12648\.pi\agent\extensions\magpie.ts'
# pi 1.5.0 协议与实现（桌面已装）
Get-Content 'F:\Pi\node_modules\@earendil-works\pi-coding-agent\docs\rpc-extension-ui.md'
Get-Content 'F:\Pi\node_modules\@earendil-works\pi-coding-agent\dist\modes\rpc\rpc-mode.js'
Get-Content 'C:\Users\12648\.pi\agent\npm\node_modules\pi-lens\docs\release-qa-baseline.md'
# 移动端宿主
Get-Content 'F:\workspace\pi-mobile\pipocket\app\lib\extension_ui.dart'
Get-Content 'F:\workspace\pi-mobile\pipocket\app\lib\extension_ui_host.dart'
Get-Content 'F:\workspace\pi-mobile\pipocket\app\assets\engine\engine_manifest.json'
tar -xOzf 'F:\workspace\pi-mobile\pipocket\app\assets\engine\pi.tgz' pi-apk/package.json
```

（完）