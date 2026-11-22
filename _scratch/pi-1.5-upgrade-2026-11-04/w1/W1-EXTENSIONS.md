# W1-EXTENSIONS.md — 桌面六扩展清单、源码事实与隔离运行审计

日期：2026-11-04（Asia/Singapore）。任务：dispatch v3 的 W1；输入绑定见 [PLAN.md](PLAN.md) 与 `evidence/ENVIRONMENT.json`。本文只做**读源码 + 隔离运行**；未改桌面 `.pi`、未改 App 代码、未安装设备、未做真实计费调用。结论标 **FACT／INFERENCE／ASSUMPTION／UNKNOWN**。


> **FACT（lead 补正，2026-11-04）**：原报告保留在 [W1-EXTENSIONS.before.md](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/W1-corrections/W1-EXTENSIONS.before.md)；原始日志/脚本已归档到 [补正材料](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/W1-corrections/README.md)。下文所有降级/工具子集路线均为缺口处理候选，不代替用户要求的六包主功能验收；必要扩展适配允许。桌面记录经回源复核，本轮 lead 未独立重跑。

## 0. 结论边界与三个环境（不可互相替代）

**FACT（三环境定义）**：

| 环境 | 实际对象 | 本轮状态 | 能证明什么/不能证明什么 |
|---|---|---|---|
| E1 桌面 1.5.0 | `F:\Pi\node_modules\@earendil-works\pi-coding-agent` **1.5.0**（嵌套依赖 pi-ai 1.5.0）；Node **v24.21.0**；Windows x64 | **实际运行**（隔离 `PI_CODING_AGENT_DIR`，复制桌面 npm 树，日志见 §8） | 能证明扩展在 **pi 1.5.0 + 本机 npm 树**下的加载、工具/命令注册、RPC 帧与部分工具/对话框调用；不能证明 Android arm64、旧引擎、设备 UI |
| E2 旧移动引擎 1.3.0 | `pipocket/app/assets/engine/pi.tgz` 内 `pi-apk` **1.3.0**（App v1.4.4 / 253 / assetVersion 12）；Android 真机 | **本轮无设备**；只读提取 `rpc-mode.js` 对照 | 能证明旧引擎的 RPC 扩展 UI 语义与 1.5.0 **相同**（工厂丢弃/no-op）；不能证明扩展在 1.3.0 上真机加载 |
| E3 目标 Android 1.5.0 | W3 尚未产出资产；无设备 | **UNKNOWN** | 任何“手机/平板可用”结论都必须由 W4/W6-A 在 E3 上补验；E1 通过不能替代 |

**FACT**：`adb devices` 返回空列表（无设备连接）；App 当前 `engine_manifest.json` = `{"assetVersion":12,"piVersion":"1.3.0"}`，`pubspec.yaml` = `version: 1.4.4+253`。故本文所有设备项只能是 **UNKNOWN / UNVERIFIED**，不是“通过/不兼容”。

**FACT（只读保证）**：桌面 `.pi/agent` 的 settings.json、npm/package.json、package-lock.json、第 7 实例 magpie.ts 与六包 package.json 的 sha256 开工/收尾一致（值见 `evidence/ENVIRONMENT.json` 的 `desktopAgent.guardHashesAtStart`；worker 收尾说明见 ENVIRONMENT.json 的 note；lead 当前 guard 复核见补正记录）。未读取 `auth.json`、未复制任何凭证。隔离运行只发生在系统临时目录 `C:\Users\12648\AppData\Local\Temp\pi-w1-2026-11-04`。

**INFERENCE**：E1 的扩展运行时解析到的是 **nested pi-ai 1.5.0**，不是 `F:\Pi\node_modules\@earendil-works\pi-ai` 顶层的 **1.1.0 残留**（probe 扩展 `PI_AI_VERSION=1.5.0`）；依据是 pi 1.5.0 自身带嵌套依赖、且探针实测。若后续 W4 把引擎装成“无嵌套依赖”的裁剪资产，该结论会被推翻，必须重测。

## 1. 实例清单：实际版本、来源与完整性

**FACT（桌面已装实例 = 7）**：6 个 npm 包 + 1 个本地文件扩展 `C:\Users\12648\.pi\agent\extensions\magpie.ts`（4,395 B；不在 `settings.json.packages`，按 `extensions/*.ts` 自动发现）。

用户级 npm 安装根 = `C:\Users\12648\.pi\agent\npm\node_modules`；`settings.json` 的 `packages` 六条如下（原文）：

```json
["npm:pi-web-access","npm:@juicesharp/rpiv-ask-user-question","npm:@juicesharp/rpiv-todo","npm:pi-lens","npm:pi-powerline-footer","npm:pi-subagents"]
```

| 包（完整包名） | 精确版本 | 来源 | 入口（`pi` 字段） | integrity（package-lock sha512） | 1.5.0 兼容声明 |
|---|---|---|---|---|---|
| `pi-web-access` | **0.46.0** | npm 用户级 | `./dist` | `sha512-UfeJKU0TPmQU/3hmfAC5Ot/e5Ib0uHkg2+VHM7Ae4kVilLZf7ocGqHFzBzOkYuGLZ87LobzkrhwTAq8lO/N7cQ==` | 声明最低 Pi 0.86.0（需动态工具激活；0.46.0 未标注上限） |
| `@juicesharp/rpiv-ask-user-question` | **2.15.0** | npm 用户级 | `./index.ts` | `sha512-Gm6de5IZF52BaSeh9dnDqJBn821Z5XfJkCmhkCmqTzvNv3SCpSv1mA4Gj5VBcfrSe+xTtWSVQzJwIqJFQHH3Lg==` | 未声明；peer `pi-coding-agent/pi-tui/typebox = *` |
| `@juicesharp/rpiv-todo` | **2.15.0** | npm 用户级 | `./index.ts` | `sha512-8WfYssdgQgSWzFNsRzdw5Z6ZJIjO2ecM/YqEzYpR/ore+Hh5aNmafGVy94uFbIofAv2wGGitx5e3J/ucRrViXQ==` | 未声明；peer `*` |
| `pi-lens` | **4.4.8** | npm 用户级 | `./dist/index.js` + `./skills` | `sha512-SfUKD8VbYdgOq9tBvEgO2BvY8aoN8HG242RSm4gMl5/nhOiid35UJKDCyC/WMQ0Q+FuFgknlNkF3XtDDZsd4WA==` | **已声明不含 1.5.0**：认证主机 `>=0.86.1 <1.5.0`；无运行时硬拦截（见 §3.4） |
| `pi-powerline-footer` | **0.22.0** | npm 用户级 | `./index.ts` | `sha512-DTcAlgiHEa+/6JdYHfxMwlnoBK+//s14LXLHekyONKae45OD0Tk6QaGIpnWP9+Ftg2k3VQOT+kJoTxalTEGT3Q==` | 未声明上限；peer `>=0.81.0` |
| `pi-subagents` | **0.84.0** | npm 用户级 | `./bundle/index.js` + skills + prompts | `sha512-IagE1hcBxLi82jTxTmcy/pIWckBuqhMH1GfAOe6/aIMVfnopMybCbcTMUS5K0CNy4tqSwHGleaXabaDmJS1QOg==` | README 声明需 **Pi 1.2.0 或更新**（1.5.0 含在“更新”内） |
| **（第 7 实例，本地）** `magpie.ts` | 无版本号（本地生成） | 本地文件自动发现 | — | 文件 sha256 `8aac4270…86ddc` | 不属六包范围；只记录，不要求手机可用 |

**FACT（传递依赖）**：两个 rpiv 包共享 `@juicesharp/rpiv-config@2.15.0`（integrity `sha512-S2BAGX4dJjQ2AyNYOEjC6ha04p9f6CdEfmtxpdxzSKrfDMwqIvOjjO9HiHc1IPY7jDY1q2Q8cGCtpIZWV6Y8NQ==`）。`npm ls --all --offline` 在隔离副本中报告 **12 个 missing peer**，全部是 pi 宿主提供的包（`@earendil-works/pi-* / typebox`），不是缺包；6 个顶层包的 `problems` 均为 0（完整列表见 evidence 的 `npmTree`）。

**INFERENCE**：六包都按“宿主提供 peer”方式安装，**不能直接 npm 进 APK 的普通 node_modules 后独立运行**；必须由 pi 的扩展 loader 映射宿主模块。E1 的 6 包全部加载成功证明该映射在 1.5.0 桌面成立。

## 2. 总表：六包现状（E1 实测 / E2 代码 / E3 未知）

“可用档位”沿用计划 v2 §3 的 T1/T2/T3：T1 现状即可用；T2 需 App 宿主重构（不改引擎）；T3 需引擎侧改造或上游支持（决策点）。**本表是逐包输入，不是“六包可用”结论。**

| 包 | E1 加载/注册（FACT） | E1 调用/交互（FACT） | E2 旧移动 1.3.0（证据/状态） | E3 目标 Android 1.5.0 | 档位 |
|---|---|---|---|---|---|
| pi-web-access 0.46.0 | 加载成功；注册 5 工具 + 4 命令（§3.1） | 未调用联网工具（避免真实出网）；源码/RPC 帧已核 | pi 1.3.0 RPC 语义同 1.5.0；设备未装/未验 → **UNVERIFIED** | **UNKNOWN** | T1+T2 |
| rpiv-ask 2.15.0 | 加载成功；注册 `ask_user_question` | **select 对话框往返成功**（问题→帧→应答→工具结果） | 旧引擎 RPC 对话框子协议相同（rpc-mode 对照）；设备未验 | **UNKNOWN** | T1 |
| rpiv-todo 2.15.0 | 加载成功；注册 `todo` + `/todos` | 工具 create 成功；`/todos` 命令成功；overlay 工厂未上屏 | overlay 在 1.3.0 同样是工厂 → 不可达（源码对照） | **UNKNOWN** | T1 + T2（overlay） |
| pi-lens 4.4.8 | 加载成功；注册 13 工具 + 9 命令 | 惰性激活 + `ast_grep_outline` 在 Windows 成功；status 帧到达 | 1.3.0 在认证范围内，但设备未验 | **UNKNOWN** | **T3** |
| pi-powerline-footer 0.22.0 | 加载成功；注册 9 命令 | `/powerline` 命令成功；footer/header/editor/custom 全 no-op，widget 工厂零内容 | 1.3.0 RPC no-op 同 1.5.0 | **UNKNOWN** | **T3** |
| pi-subagents 0.84.0 | 加载成功；注册 4 工具 + 19 命令 | `subagent({action:"guide"})` 成功；异步 spawn 路径仅源码 | 旧集成基于 0.77 有真机证据，**0.84 未验** | **UNKNOWN** | T2/T3 |
| （本地）magpie.ts | 桌面加载（第 7 实例） | 未在隔离中加载（不在六包范围） | 不在手机范围 | 不要求 | — |

### 2.1 手机/平板目标（设计输入；本轮无设备，均为 UNKNOWN 证据）

**INFERENCE（目标，不是验收）**：六包都在“同一 App、同一引擎资产”上工作，手机/平板差异只应在**布局与触控**，不应出现功能分支；若 W6-A 发现同一功能在一端不可达，按缺陷处理，而不是按设备能力降级。

| 包 | 手机目标（窄屏） | 平板目标（宽屏/横屏） | 本轮证据状态 |
|---|---|---|---|
| pi-web-access | 工具可用；/websearch、/curator 有明确 Android 降级提示；web-activity 行在扩展面板折行显示 | 工具可用；扩展面板可多列显示活动；降级提示同样存在 | 工具注册 E1 已证；设备/布局 UNKNOWN |
| rpiv-ask | 底部弹层 select、confirm/input/editor 对话框逐题；多选退化输入可用 | 同左；宽屏可把题目/预览并排（非必需） | select 往返 E1 已证；设备/其他对话框 UNKNOWN |
| rpiv-todo | todo 工具 + /todos 通知；overlay 明示不可显示或 App 面板 | 同左；面板可显示任务列表 | 工具/命令 E1 已证；设备/overlay 方案 UNKNOWN |
| pi-lens | 可用子集工具 + 明确降级；pi-lens-lsp 状态可见 | 同左；可展示更多诊断/健康信息 | 桌面 ast-grep 已证；Android 原生 UNKNOWN |
| pi-powerline-footer | 不渲染 footer；App 自身模型/上下文/成本信息 + 明确说明 | 同左；可放状态卡 | 命令 E1 已证；最终形态 UNKNOWN |
| pi-subagents | 前台委派 + 团队页；后台 spawn 待验证；失败须明示 | 同左；fleet/运行列表更宽 | 加载/guide E1 已证；委派/设备 UNKNOWN |
## 3. 逐包审计

> 三环境标记：**E1** = 桌面 pi 1.5.0（本轮隔离实测）；**E2** = 旧移动引擎 pi 1.3.0（App v1.4.4/253）；**E3** = 目标 Android pi 1.5.0（W3 产出前 = UNKNOWN）。
>
> **标注约定**：每段的「最小适配」「W4 文件需求」是**建议（INFERENCE/建议）**，不是已实现事实；其余结论按所在段 FACT/INFERENCE/UNKNOWN 标签。

### 3.1 pi-web-access 0.46.0

**主功能与可见验收**：给模型提供联网搜索/抓取/来源核验工具；另有交互式 search curator（终端浏览器 UI）。不是纯展示包 ⇒ 验收必须覆盖工具注册与至少一次真实调用；本轮只完成注册，真实联网调用明确留给 W4。

**FACT（入口/工具/命令）**
- 入口：package.json 的 pi.extensions=["./dist"]；源码 index.ts:757 导出 default function (pi)。
- 工具（默认名）：web_search / source_check / fetch_content / get_search_content（web-tool-core.ts:151-156；注册点 index.ts:1429,1984,2005,2196）；动态激活工具 web_enable（tool-activation.ts:11,73，Pi ≥0.86 时才注册）。
- 命令：/websearch index.ts:2306、/curator index.ts:2573、/google-account index.ts:2615、/search index.ts:2663。
- 快捷键（仅 TUI）：registerShortcut index.ts:1373,1388。

**FACT（对话框/状态/组件）**
- ctx.ui.select：index.ts:2686,2696（RPC 会走 select 帧）。
- fire-and-forget widget：ctx.ui.setWidget("web-activity", lines)，lines 为字符串数组，index.ts:703；清除 index.ts:1398。行内容由 theme.fg(...) 生成 ⇒ 含 ANSI 转义。
- ctx.ui.notify 多处（index.ts:1382,2323,2348,2487,2519,2568,2589,2597,2669,2701,2727）。

**FACT（直接依赖 pi-ai 的符号；全部 type-only）**：JsonValue（field-extract.ts:2）、ClassifierContext（offtopic-judge.ts:3）、ModelThinkingLevel/ThinkingLevel（summary-review.ts:1）、complete/Api/Message/Model（summary-review.ts:2，来自 @earendil-works/pi-ai/compat，type-only）。⇒ 运行时没有对 pi-ai 值导出的硬依赖（类型编译期擦除）；风险在 compat 行为而非导入失败。

**FACT（子进程/原生/联网/权限）**
- 联网：直接依赖 undici，大量搜索/抓取 provider；工具本体必须出网。App 已有 INTERNET 权限，但代理/企业网络/Android 出网策略另验。
- 本地服务：curator 默认 bind=127.0.0.1、host=localhost（utils.ts:186-220）；配置 curatorRemote:true 会改成 0.0.0.0/本机名（utils.ts:211-218）——Android 上是本地端口暴露风险。
- 子进程：非 darwin/win32 分支 spawn("xdg-open",[url])（index.ts:536-552；Android 该命令不存在 → ENOENT，被调用方捕获）；win/mac 走 pi.exec("open"|"cmd")（index.ts:555-560）；可选 execFileSync("npm",["root","-g"])（index.ts:581，失败被 catch）。
- 原生模块：包内无 .node（实测 0）；engines.node >=22.19.0。

**E1 实测（FACT，evidence/runtime-a-probe.json、runtime-a-load.json）**：6 包一起加载成功，stderr 为空；工具表中出现 web_search/source_check/fetch_content/get_search_content/web_enable（5 个），get_commands 有 4 条 extension 命令。启动期未产生 web-activity widget 帧（该 widget 只在活动更新时发）。
**E2（FACT，源码对照）**：旧 pi-apk/dist/modes/rpc/rpc-mode.js 的 setWidget 同样“只支持字符串数组、工厂丢弃”（1.3.0 文件 L123-135），select/notify 语义相同 ⇒ 该包在旧引擎上的 RPC 通道语义与 1.5.0 一致。设备未装/未验 = UNVERIFIED。
**E3**：UNKNOWN（需 W3 资产 + W4/W6-A）。

**最小适配（W4）**
1. 工具本体可走 RPC；Android 需要的是浏览器打开降级：/websearch、/curator 不能依赖 xdg-open/open/cmd，应显示明确“Android 无系统浏览器打开通道，请用工具检索”提示（或后续做 App 内 curator 视图，非最小）。
2. web-activity widget 是唯一可传输的真实 widget 内容（字符串数组）；App 应按 widgetKey 隔离渲染并 strip ANSI。
3. Android 不建议允许 curatorRemote 的 0.0.0.0 配置（W4 设置面/信任提示）。

**W4 文件需求**：extension_ui.dart（widgetKey 语义 + ANSI 清理）、ui/engine_page.dart 或新扩展面板（显示 web-activity）、chat_page.dart（命令转发已有，需按 Android 能力拦截/提示）。优先不改包；主功能需要时允许最小扩展适配并记录补丁。

**未验证**：真实 web_search/fetch_content 调用与出网；/curator 本地 server + 浏览器交互；Android 上 npm root -g 行为；代理/OAuth 凭证路径。

---

### 3.2 @juicesharp/rpiv-ask-user-question 2.15.0

**主功能与可见验收**：模型向用户提出 1–4 个结构化问题（2–4 选项/题），TUI 用自定义问卷；RPC 宿主自带回退通道，用 select/input 逐题走。纯交互包：验收 = 一次真实问题→应答→工具结果。

**FACT（入口/工具/命令）**
- 入口 index.ts:57 导出 default；index.ts:57-60 注册 ask_user_question 工具与 reconciler。
- 工具 ask_user_question，exposure: "model-only"（ask-user-question.ts:476-481）；无命令；无快捷键。
- 可选 i18n peer @juicesharp/rpiv-i18n 动态导入，失败不影响加载（index.ts:35-40）。

**FACT（对话框/状态）**：无 widget/status。主路径 ctx.ui.custom（TUI 问卷）+ onTerminalInput（ask-user-question.ts:172 附近）；RPC 路径判定 = ctx.mode === "rpc" && hasDialogUI(ctx.ui)（ask-user-question.ts:508-522）→ runRpcPath → rpc-fallback.ts:88-98 逐题；hasDialogUI 只要求 select/input 是函数（rpc-fallback.ts:44-53）。多选在 RPC 退化为“输入编号/自定义文本”（rpc-fallback.ts:30-33）。
- 事件：答案通道 answer-channel.ts:3 的 ASK_USER_ANSWER_EVENT；before_agent_start 对账 reconcile.ts:32。
- 外部编辑器 TUI 路径 spawn（state/external-editor.ts:19，仅 TUI；RPC 不走）。

**FACT（pi-ai 直接符号）**：无 @earendil-works/pi-ai 导入（peer 也不含 pi-ai）；仅依赖 pi-coding-agent/pi-tui/typebox 类型与 rpiv-config。
**FACT（子进程/原生/联网/权限）**：无网络、无原生模块；RPC 路径无子进程（只有 TUI 外部编辑器 spawn）。

**E1 实测（FACT，evidence/runtime-d-ask.json）**：faux provider 让模型发起一次 ask_user_question（1 题 2 选项），pi 1.5.0 实际输出扩展 UI 帧：method=select、title="[Probe] Which option should the probe choose?"、options=["1. Alpha — first option","2. Beta — second option","3. Type something."]。客户端回 {"type":"extension_ui_response","id":…,"value":"1. Alpha — first option"} 后，工具结果 = "User has answered your questions: … = Alpha"，模型第二轮返回 "Answer recorded."。⇒ select 对话框往返在 pi 1.5.0 RPC 上成立。证据同时显示 ctx.mode="rpc"、hasUI=true（probe）。
**E2**：旧 1.3.0 的 select/input 子协议代码相同（rpc-mode.js L83-96）；设备未验 = UNVERIFIED。
**E3**：UNKNOWN。

**最小适配（W4）**：App 宿主已支持 4 种对话框；本包无需改包。W4 需补：
1. 4 种对话框都做真实往返（本轮只测 select；confirm/editor 由其他包触发补齐）。
2. multiSelect 的退化文本输入正确回传；cancel（cancelled:true）路径。
3. 若扩展带 timeout 字段，App 目前忽略（extension_ui.dart:146-177 无 timeout 处理）；超时后用户再点会回执到已失效 id（App pending 不会随引擎超时自动清除，仍可能发出迟到回复；引擎因对应 pending 已删除而忽略，弹层状态仍须补验）。

**W4 文件需求**：extension_ui_host.dart（对话框队列/超时提示，可选）、extension_ui.dart（timeout 字段，可选）。优先不改包；主功能需要时允许最小扩展适配并记录补丁。

**未验证**：confirm/editor 真实往返；多选路径；用户取消；两个对话框并发；Android 设备 UI。

---

### 3.3 @juicesharp/rpiv-todo 2.15.0

**主功能与可见验收**：模型维护任务清单（tool todo），TUI 在编辑器上方显示 overlay；用户可用 /todos 查看。验收 = 工具调用成功 + /todos 有可见反馈；overlay 为 TUI 组件，RPC 下“明确降级提示”只记录缺口，不关闭主功能验收，不静默消失。

**FACT（入口/工具/命令）**
- 入口 index.ts:128 导出 default；工具 todo（tool/types.ts:11，注册 todo.ts:70-111）；命令 /todos（tool/types.ts:13，注册 todo.ts:117-156）；快捷键 registerShortcut index.ts:163-170（TUI）。
- 状态持久化：pi.appendEntry("rpiv-todo-state", …)（todo.ts:91；STATE_ENTRY_TYPE 见 tool/types.ts:22），随会话分支可回放。
- 事件：session_start index.ts:194、session_compact 219、session_tree 223、session_shutdown 227、tool_execution_end 264、agent_start 287。

**FACT（widget 工厂）**：todo-overlay.ts:64-79 调用 uiCtx.setWidget("rpiv-todos", (tui, factoryTheme) => ({render, invalidate}), {placement:"aboveEditor"})；清空 todo-overlay.ts:57；WIDGET_KEY="rpiv-todos" todo-overlay.ts:23。这是工厂函数（闭包 + TUI 句柄），不可 JSON 传输。
**FACT（pi-ai 直接符号）**：StringEnum（tool/types.ts:1，值导入，运行时依赖）；pi-ai 1.5.0 dist/utils/string-enum.js 存在（E1 加载成功即证明可解析）。
**FACT（子进程/原生/联网/权限）**：无网络、无原生、无 child_process；只写 session entry（引擎权限内）。

**E1 实测（FACT，evidence/runtime-c-todo.json）**
- 工具 todo 调用 {action:"create", subject:"W1 probe task"} 实际返回 "Created #1: W1 probe task (pending)"，并产生 entry_appended customType="rpiv-todo-state"。
- /todos 命令经 RPC prompt 返回 disposition="handled" + notify "No todos yet. Ask the agent to add some!"。
- 工具执行后观察到 setWidget widgetKey="rpiv-todos" 帧，但没有 widgetLines（工厂被丢弃；该帧是清除形态）。启动期/结束后都没有带内容的 rpiv-todos 帧。
**E2（FACT，源码对照）**：1.3.0 rpc-mode 同样只发字符串数组（L123-135）⇒ overlay 在旧引擎同样不可达；设备未验。
**E3**：UNKNOWN。

**最小适配（W4）**：T1 工具/命令已可用；T2 为 overlay：
- 方案 A（推荐最小）：App 按 widgetKey 渲染字符串数组 widget；本包工厂永远不产出字符串数组，因此对 rpiv-todos 只会有 clear 帧 ⇒ App 应把“收到某 key 的 clear 但没有内容”如实视为“该扩展无可见 widget”，不与其他扩展的 placement 清空混同；同时在设置/扩展面板给“终端组件，App 不可显示”的明确说明。
- 方案 B：App 侧新增 todo 面板，从 todo 工具卡/entry 数据渲染（类似团队页做法）；不改包。
**W4 文件需求**：extension_ui.dart（按 widgetKey 存/清，而不是 placement）、ui/engine_page.dart（key 隔离 + 降级提示）、可选 chat_page.dart（todo 工具卡派生面板）。优先不改包；主功能需要时允许最小扩展适配并记录补丁。

**未验证**：Android 设备上的工具/命令；overlay 在 App 的最终呈现方案；会话 compact/tree 后 todo 回放（桌面 RPC 可测但本轮未测）。
---

### 3.4 pi-lens 4.4.8

**主功能与可见验收**：代码智能扩展：AST 搜索/重写/大纲、LSP 导航、诊断/健康、符号/模块报告；终端里另有诊断 widget。不是纯展示包 ⇒ 验收需工具注册 + 至少一个真实工具调用（本轮完成 ast_grep_outline）。

**FACT（入口/工具/命令）**
- 入口包内只有 dist 打包：pi.extensions=["./dist/index.js"] + skills；package.json 无源码入口（仅 dist）。
- 21 个注册表条目（TOOL_REGISTRY，dist/index.js:5940-6077）：其中 13 个有 pi 工具名 —— ast_grep_search、ast_grep_replace、ast_grep_outline、lsp_navigation、lens_diagnostics、lens_diagnostic_mark、symbol_search、module_report、project_report、read_symbol、read_enclosing、effective_config、pi_lens_activate_tools；另 8 个仅 MCP（analyze/health/latency/project_scan/rebuild/session_start/turn_end/session_end）。pi 工具注册循环 dist/index.js:156699。
- 命令 9 条：lens-toggle 156250、lens-context-toggle 156257、lens-widget-toggle 156264、lens-tdi 156282、lens-map 156314、lens-health 156337，以及运行期命令表出现的 lens-perf/lens-tools/lens-allow-edit（总表见 §8）。
- 惰性/情境工具：pi_lens_activate_tools（注册 145994）；实测模型直接调 ast_grep_outline 会得到 "Tool ast_grep_outline not found"，先激活才可用（本轮 evidence/runtime-f 与 runtime-e 对照）。

**FACT（状态/组件）**：status key "pi-lens-lsp"（dist/index.js:156052 清除、156067 设置；启动实测帧 statusText 含 ANSI）；widget 工厂 mountLensWidget（156193-156230）→ setWidget("pi-lens", (tui,theme)=>…, {placement:"belowEditor"})，但入口有 mode 门禁：supportsTuiWidget(mode) 只对 tui/unknown 为真（136767-136769）⇒ RPC 下不挂 widget（156194-156196 直接 return）。

**FACT（直接依赖 pi-ai 的符号）**：无。依赖 pi-coding-agent/pi-tui/typebox（peer optional）与 @ast-grep/*、js-yaml、minimatch、pidusage、vscode-jsonrpc。

**FACT（Android 子进程/原生依赖）**
- 原生：@ast-grep/napi 0.51.0（运行时）与 @ast-grep/cli 0.51.0（子进程 CLI）。两者 optionalDependencies 只列 win32/darwin/linux-gnu/musl 平台包，**没有任何 android 平台包**（node_modules/@ast-grep/napi/package.json、@ast-grep/cli/package.json）。本机实际装的是 win32-x64-msvc 二进制（ast-grep-napi.win32-x64-msvc.node 7.94 MB）。
- 运行期加载有 try/catch 降级：loadAstGrepNapi（dist/chunk-35WKJWO5.js:66-85）解析失败返回不可用；ast_grep_outline 的 CLI 不可用会返回 "ast-grep CLI not found…"（dist/index.js:151707-151709）。
- 子进程：LSP/linter/formatter 大量 spawn/exec（node:child_process 14 处、spawn 103 处、execFile 217 处；如 dist/chunk-WMDUT4KH.js:5380 的 spawn(spawnCmd,…)）。设备上这些命令（typescript-language-server 等）是否随资产提供 = UNKNOWN。
- 联网：仅按需下载 grammar/opengrep rule pack（chunk-BHWW6FAX.js:334、chunk-XOMGO63G.js:629）；离线时降级。

**FACT（认证/兼容范围）**：pi-lens 4.4.8 的**认证主机范围** = >=0.86.1 <1.5.0，验证表最后一行是 1.4.0，**不含 1.5.0**（CHANGELOG.md:308、312-322；docs/release-qa-baseline.md:172-189："The certified policy is >=0.86.1 <1.5.0 … the whole verified set"）。package.json 的 peer 仍是 open 的 *（CHANGELOG.md:317-319 明说），dist 代码中**没有**版本硬拦截（grep 0.86.1/PI_HOST_SUPPORTED_RANGE 在 dist js 无命中）⇒ **可加载、越界未认证**，不是“拒绝运行”。

**E1 实测（FACT，evidence/runtime-a、runtime-e、runtime-f）**
- 6 包一起加载成功；工具表出现 13 个 lens 工具、get_commands 9 条 lens 命令；启动即发 setStatus(pi-lens-lsp, "LSP Inactive")，statusText 带 ANSI 转义。
- 先 pi_lens_activate_tools 激活，再 ast_grep_outline（paths=["sample.ts"], items=structure, view=signatures）→ 成功返回 sample.ts 的 2 个符号（1-1 export function alpha、2-2 export class Beta），isError=false。证明 pi-lens 的 AST/CLI 路径在 Windows 桌面可用。
**E2（FACT，源码对照）**：1.3.0 rpc-mode 同样丢弃工厂、no-op footer/header；但 pi-lens 4.4.8 本身是否装在旧 App = UNVERIFIED；旧认证范围包含 1.3.0（release-qa-baseline 表内），设备未验。
**E3**：UNKNOWN。Android arm64 上 @ast-grep/napi 无平台包、@ast-grep/cli 无 android 包 ⇒ **本轮证据只能说明“Android 原生依赖供应链缺口需 W4 实测/决策”，不能写“可用”或“不可用”**。

**最小适配（W4/T3 决策点）**：三条路必须由 W4 实测后选一，不能静默降级：
1. 仅保留不依赖 ast-grep/LSP 的纯工具（effective_config、symbol_search 等可能仍依赖 LSP；需逐工具实测），并把不可用工具/健康状态显式告知用户；
2. 资产侧补 Android 可用的替代（@ast-grep 无 android 包；纯 JS 语法路径 web-tree-sitter 为 optional，需验证 Android 兼容）；
3. 明确标“桌面能力，手机降级”，App 显示降级提示（不显示 widget 不静默，命令 /lens-toggle 等仍可用）。
另：RPC 下 lens widget 被自身 mode 门禁抑制（不是 App 丢弃），App 只能消费 pi-lens-lsp 状态文本；W4 应确认并显示该状态（strip ANSI）。

**W4 文件需求**：extension_ui.dart/engine_page.dart（status 显示 + ANSI 清理 + 明确降级）；如需改引擎/资产，交由 W3/W4 决策并记录补丁；必要时允许 pi-lens 最小适配并记录补丁。

**未验证**：Android arm64 加载、13 个工具逐个可用性、LSP 服务器/原生二进制存在性、离线 grammar 行为、1.5.0 上除加载/1 工具外的行为（certified 范围外）。

---

### 3.5 pi-powerline-footer 0.22.0

**主功能与可见验收**：终端底部 powerline 状态栏 + header/welcome + 自定义编辑器/队列/暂存/bash 模式等；其“立身功能”全部是 TUI 组件。验收若按可见主功能 = footer/header/editor 的可见性；在 RPC 下这些 API 是 no-op ⇒ 明确降级只能告知缺口；信息等价映射须逐项验证数据和操作后验收，不能静默算通过。

**FACT（入口/命令）**：入口 index.ts:1236 export default function powerlineFooter(pi)；命令 9 条：/cd（cd-command.ts:183 + index.ts:2518）、/reply 2520、/queue 2528、/powerline 2623、/stash-history 2711、/bash-mode 2724、/powerline-perf 2744、/bash-reset 2760、/vibe 2784。

**FACT（UI 调用来源与形态）**
- setFooter：index.ts:3560 传入工厂 (tui, theme, footerData) => {render}；清除 2652。
- setHeader：index.ts:3630 传入 () => header；清除 2236/2653。
- setEditorComponent：index.ts:3558/3454 传入 editorFactory；清除 2651。
- custom：index.ts:1469（queue select overlay）、3656（welcome overlay）。
- setWidget 工厂 7 个：powerline-status 3180、powerline-top 3191（非 tui 也挂，但工厂仍被 RPC 丢弃）、bash-transcript 3204、pending-send 3213、queue-preview 3221、last-prompt 3230；清除 2654-2660/3271-3277。
- setStatus：stash 1904/2443/2451/2644；setEditorText 8 处（1804、2051、2334、2342、2349、2409、2441、2450）；onTerminalInput 3247（TUI 输入钩子）。

**FACT（直接依赖 pi-ai 的符号；全部 type-only）**：AssistantMessage（index.ts:7、token-stats.ts:1）、AssistantMessage/Context/Model/ProviderStreamOptions（working-vibes.ts:5）。⇒ 无运行时 pi-ai 值依赖。

**FACT（子进程/原生/联网/权限）**
- 子进程：git-status.ts:1,129（spawn git）；bash-mode/shell-session.ts:4,135（spawn shell）；bash-mode/completion.ts:2,214（execFile git）。
- 联网：currency-rates.ts:22,77（jsdelivr 汇率）；auto-follow-up.ts:1,15（api.typesafe.ai JEV 端点）；仅当使用对应功能时。
- 配置写入：writePowerlineOptionSetting（index.ts:650）会写 settings.json（/powerline placement/preset 等）——与 App 的 SettingsManager 写入口存在并发/所有权冲突风险，W4 必须处理（禁用持久化或代理到 SettingsManager）。
- 原生模块：无 .node。

**E1 实测（FACT，evidence/runtime-a、runtime-b）**
- 加载成功；get_commands 9 条（含 cd）；/powerline 命令返回 disposition="handled"，notify "Powerline disabled"；toggle 关闭时发出 7 个 setWidget 清除帧 + setStatus(stash) 清除帧，**没有任何带 widgetLines 的帧**。
- 启动期同样只有清除帧（powerline-top/secondary/bash-transcript/status/pending-send/queue-preview/last-prompt），没有 footer/header/editor/custom 帧——pi 1.5.0 rpc-mode 对这些 API 根本不发帧。
**E2（FACT，源码对照）**：1.3.0 rpc-mode 的 setFooter(L137)/setHeader(L140)/setEditorComponent(L197)/custom(L152) 全 no-op，setWidget 只支持数组（L123-135）⇒ 与 1.5.0 相同。设备未验。
**E3**：UNKNOWN。

**最小适配（W4/T3 决策点）**：
- 方案 A（推荐最小）：把“手机可用”定义为功能等价信息面 —— 包可加载、不崩、命令可用；App 已有模型/上下文/成本/状态信息，footer 不再重复；对 /powerline 的“已禁用/已启用”给通知，并在扩展面板明确写“powerline 状态栏为终端组件，App 不渲染”。
- 方案 B：引擎侧补丁/RPC 扩展协议，把 footer/header/editor 的**可序列化数据**（或引擎端渲染结果）转发给 App；需 W3/W4 明确补丁归属与维护方式，不能只改包。
- 无论 A/B，都不允许“没有任何提示地消失”。

**W4 文件需求**：extension_ui.dart/engine_page.dart（显式降级提示 + setStatus stash 渲染）、settings_page.dart/扩展面板（说明）；若选 B 另需引擎补丁文件（W4 记录 upstream 基线）。优先不改包；主功能需要时允许最小扩展适配并记录补丁。

**未验证**：Android 设备命令/通知；电源栏信息等价映射的 UI 设计；settings.json 写入冲突；/queue、/stash-history、/bash-mode 等命令在 RPC 下的完整行为（部分依赖 custom，会拿 undefined 后走不同分支）。

---

### 3.6 pi-subagents 0.84.0

**主功能与可见验收**：委派子代理（前台同进程子会话 / 后台 detached runner / workflow / fleet 观察）。验收 = 一次真实委派（前台或后台）成功，或明确失败原因；纯加载不算。

**FACT（入口/工具/命令）**
- 入口 bundle/index.js + skills + prompts；README:17 声明 needs Pi 1.2.0 or newer（1.5.0 在内）。
- 工具（probe 实测 4 个）：subagent、contact_supervisor、bg_wait、subagents_enable；主工具定义 src/extension/index.js:693（name "subagent"）；另有 subagent_supervisor/watchdog 系列按子会话/配置注册。
- 命令 19 条（运行期 get_commands，见 §8）：subagents-watchdog、subagents、run、subagent-cost、subagents-doctor、subagents-inspect-rpc、subagents-guide、subagents-refine、subagents-fleet、subagents-detach、subagents-stop、subagents-steer、prompt-workflow、subagents-models、subagents-profiles、subagents-load-profile、subagents-refresh-provider-models、subagents-generate-profiles、subagents-check-profile。

**FACT（直接依赖 pi-ai 的符号；值导入）**
- declarationsEqual、getCurrentSystemMessage、toToolDeclaration（src/extension/declaration-pinning.js:1）。
- declarationsEqual、getCurrentSystemMessage、getCurrentTools（src/runs/shared/subagent-prompt-runtime.js:4）。
- isRetryableAssistantError（src/shared/provider-diagnostics.js:1）。
- 后台 runner 额外别名 @earendil-works/pi-ai/compat、/oauth、/providers/all（src/runs/background/runner-aliases.js:22-25）。
以上符号在 pi-ai 1.5.0 的 dist 中均存在（utils/transcript、utils/retry、index 导出链），E1 加载成功亦佐证。

**FACT（Android 子进程/原生/联网/权限）**
- 前台子代理：同一 pi 进程内的 child AgentSession（见 DECISIONS D26 的事实记录；包内 child-session 路径）⇒ 不需要 spawn。
- 后台/异步：spawn node runner。resolveNodeExecutable 在非 win32 且 process.execPath 文件名不是 node/nodejs 时回退字面量 "node"（src/shared/node-executable.js:16-20）；async-execution.js:135 比较 nodeExecutable === process.execPath，:532 spawn(spawnCommand, spawnArgs, …)。Android 上 process.execPath = nativeLibraryDir/libnode.so ⇒ 回退 "node" ⇒ 依赖 App 的符号链接垫片（engine_service.dart:556-595：<support>/bin/node → nativeDir/libnode.so；:659/683 注入 PATH）。D27 记录旧版 0.77 真机验证过该垫片；**0.84 的设备 spawn 未验证**。
- 后台 runner 需要宿主 peer 包（pi-ai/pi-tui/typebox 等）与 pi package root：pi-spawn.js:190-210 解析 CLI；runner-aliases.js 把 peer 指到宿主；App 侧 pihome 无 node_modules 的问题在 D27 记录为“piPackageRoot 解析到 <support>/pi-apk，peer 别名 missing=0”。
- 联网：undici / runner-http-dispatcher（后台 runner 的 provider 请求传输）；无 .node 原生模块。
- 写盘：<agentDir>/extensions/subagent/config.json（src/extension/config.js:242）、.pi/agents/*.md（项目作用域）、async run 目录（os.tmpdir()/pi-subagents-uid-<uid>/async-subagent-runs；resolveTempScopeId 见 src/runs/background/*.js）。

**FACT（异步状态可视化协议）**：RPC 下若存在 async jobs，包会发 setWidget，内容是**字符串数组**：[ `PI_SUBAGENT_ASYNC_JSON:` + JSON 快照 ]（src/runs/background/async-status-snapshot.js:4 前缀、:24 encodeAsyncStatusSnapshotWidget；tui/render.js:3016-3018 的 ctx.mode==="rpc" 分支）。这是六包里**除 web-access 外第二个可传输真实内容的 widget**，App 可解析（W4 机会）。

**E1 实测（FACT，evidence/runtime-a、runtime-f）**：加载成功；工具表有 subagent/contact_supervisor/bg_wait/subagents_enable；subagent({action:"guide", options:{topic:"overview"}}) 经 RPC 成功返回包 README 内容；启动期有 setWidget("subagent-async", 清除) 帧。未做真实委派（会 spawn/可能耗真实 token，留给 W4 受控环境）。
**E2（现有 App 集成，FACT/UNKNOWN）**：App 已有团队页/工具卡数据面（team_runs.dart:1-14、chat_page.dart:2087-2110 读 async run 目录、async_runs.dart:1-10），但既有真机证据针对 0.77.0（D26/D27），**0.84.0 的 run 目录格式/行为未验**；设备当前是否装 0.84 = UNVERIFIED。
**E3**：UNKNOWN（重点：前台委派 + 后台 spawn + node 垫片 + 0.84 run 格式）。

**最小适配（W4）**：
1. 前台委派：在 Android 1.5.0 上用官方工具路径跑一次 subagent（受控低成本，或 app 侧记录明确失败）；不改包。
2. 后台 spawn：验证 0.84 在 App node 垫片 + piPackageRoot 下能启动 runner；若失败，明确列为“后台不可用”，保留前台（不能静默）。
3. 解析 PI_SUBAGENT_ASYNC_JSON 快照 widget，替代/补充文件扫描（W4 新数据面）；run 目录格式按 0.84 复核 async_runs.dart。
4. 懒加载 subagents_enable 的激活链在 RPC 工具集下可用（probe 已见工具存在，但实际激活/调用待验）。

**W4 文件需求**：chat_page.dart/async_runs.dart/team_runs.dart（0.84 数据面）；engine_service.dart 仅在 spawn 失败需注入环境时改；extension_ui.dart/engine_page.dart（subagent-async widget 解析）。优先不改包；主功能需要时允许最小扩展适配并记录补丁。

**未验证**：Android 上 0.84 的真实委派、后台 spawn、node 垫片兼容性、run 目录格式、`/subagents-doctor` 等命令的设备行为。

---

### 3.7 第 7 实例（本地）magpie.ts — 不在六包范围，仅记录

**FACT**：文件 C:\Users\12648\.pi\agent\extensions\magpie.ts（4,395 B），不在 settings.packages，按目录自动发现。它通过 pi.registerProvider 注册两个 provider（magpie-systemone / magpie-images），依赖 @earendil-works/pi-ai/providers/all（dynamic import）与本地 http://127.0.0.1:3425/v1；含字面 apiKey "magpie"（本地占位）。
**INFERENCE**：这是桌面 magpie 运行环境的本地产物；与手机六包目标无关，不应被复制到设备，也不要求手机可用。

## 4. 扩展 UI 数据面：哪些能传、哪些 App 不可能检测到

### 4.1 pi 1.5.0 RPC 实际支持面（源码）

**FACT**（F:\Pi\node_modules\@earendil-works\pi-coding-agent\dist\modes\rpc\rpc-mode.js）：

| 方法 | RPC 行为 | 源码行 | App 现状 |
|---|---|---|---|
| select | 发 extension_ui_request 并阻塞等回执 | 83-84 | extension_ui_host.dart:66-96 底部弹层；extension_ui.dart:24-32 |
| confirm | 同上 | 85 | extension_ui_host.dart:98-114 AlertDialog；extension_ui.dart:34-42 |
| input | 同上 | 86 | extension_ui_host.dart:116-140 单行；extension_ui.dart:44-52 |
| editor | 同上（prefill） | 174-193 | extension_ui_host.dart:142-143 复用多行输入；extension_ui.dart:54-62 |
| notify | 只发帧，不回复 | 87-96 | SnackBar（extension_ui_host.dart:145-157） |
| setStatus | 只发帧 | 101-110 | bridge.statusText（extension_ui.dart:76-86,182-187）；engine_page.dart:907-910 显示 |
| setWidget | 只发帧；**content 必须是 undefined 或字符串数组**，工厂函数静默丢弃（135） | 123-136 | bridge.widgets 按 **placement** 存（extension_ui.dart:88-98,165-170,188-193）；engine_page.dart:911-915 逐行 Text |
| setTitle | 只发帧 | 143-151 | bridge.lastTitle（100-107,194-195）；engine_page.dart:903-906 |
| set_editor_text | 只发帧 | 160-168 | chat_page.dart:271-274 订阅后写输入框；bridge.editorText 仅存不读（extension_ui.dart:109-116,196-197） |
| setFooter / setHeader / setEditorComponent | **no-op** | 137-142 / 197-199 | App 无任何实现（lib 全量 grep 0 引用） |
| custom | **返回 undefined** | 152-155 | App 无实现 |
| onTerminalInput | 返回空 unsubscribe | 97-100 | App 无实现 |
| setWorkingMessage / setWorkingVisible / setWorkingIndicator / setHiddenThinkingLabel / addAutocompleteProvider / setToolsExpanded | no-op | 111-122、194-196、217+ | App 无实现 |
| getEditorText → ""；getEditorComponent → undefined；getTheme → undefined；getAllThemes → []；setTheme → 失败 | 169-173、200-216 | App 均未消费（无对应代码） |

**FACT（旧引擎对照）**：pipocket/app/assets/engine/pi.tgz 内 pi-apk/dist/modes/rpc/rpc-mode.js：setWidget L123-135（同“工厂丢弃”）、setFooter L137、setHeader L140、setEditorComponent L197、custom L152。⇒ 1.3.0 与 1.5.0 的扩展 UI 限制相同，不能把旧引擎行为当未知。

### 4.2 widget 工厂 / footer / header / custom：调用来源与所需数据

| 来源（包:文件:行） | API | 形态 | 需要的数据 | RPC 是否传 | App 能否凭空检测 |
|---|---|---|---|---|---|
| rpiv-todo: todo-overlay.ts:64-79 | setWidget("rpiv-todos", factory, aboveEditor) | 工厂：tui + theme → {render(width), invalidate()} | TUI handle、theme、todo state（render 时实时读）、宽度 | **否**（只可能收到 clear 帧） | **否**——没有内容帧就没有可渲染数据 |
| pi-powerline-footer: index.ts:3560 | setFooter(factory) | 工厂：(tui, theme, footerData) → {render(width), invalidate(), dispose()} | 模型/provider、cwd、git 分支/状态、context 用量、token/cost、thinking、queue/stash 状态、welcome 数据 | **否**（no-op） | **否** |
| powerline: index.ts:3630 | setHeader(factory) | 工厂：() → header 组件 | 模型/provider、recent sessions、已加载资源计数、初始 context tokens | **否** | **否** |
| powerline: index.ts:3558/3454 | setEditorComponent(factory) | 编辑器工厂 | 完整编辑器 render/输入状态、bash 模式、completion | **否** | **否** |
| powerline: index.ts:1469/3656 | custom(factory) | 自定义 overlay（queue 选择、welcome） | TUI 渲染函数 + 键位 + TUI 回调 done() | **否**（返回 undefined） | **否** |
| powerline: index.ts:3180-3237 | setWidget 工厂 ×7 | 同上 | 状态栏分段数据（模型/成本/context/queue/transcript） | **否** | **否**（只有清除帧） |
| pi-lens: dist/index.js:156210 | setWidget("pi-lens", factory, belowEditor) | 工厂 | 诊断/健康数据 + TUI | **否**（且被 supportsTuiWidget 门禁提前 return） | **否** |
| pi-subagents: tui/render.js:3016-3018 | setWidget("subagent-async", ["PI_SUBAGENT_ASYNC_JSON:"+JSON]) | **字符串数组（可传）** | async jobs 投影快照（JSON） | **是** | 可以（解析该前缀 JSON） |
| pi-web-access: index.ts:703 | setWidget("web-activity", lines) | **字符串数组（可传）** | 活动行（含 ANSI 颜色） | **是** | 可以（按 widgetKey 渲染 + strip ANSI） |

**FACT（App 当前 widget 键）**：extension_ui.dart:188-193 只按 widgetPlacement 存/清，**完全忽略 widgetKey**（SetWidgetRequest 未带 widgetKey 字段，165-170）。而 pi 帧同时给 widgetKey + placement（rpc-mode.js:130-132）。⇒ 多个扩展同 placement 会互相覆盖/误清。实测证据：启动时 powerline 的 7 个 key 都发“清除”帧，placement 均缺省 ⇒ App 侧都会算成 aboveEditor 的清除。

**FACT（RPC 未输出事件的硬边界）**：setFooter/setHeader/setEditorComponent/custom 与工厂型 setWidget 在 pi 1.5.0 RPC 中**不产生任何帧**。因此“要求 App 凭空检测/渲染这些组件”不可能成立；W4 只能（a）显式降级提示，或（b）改引擎/RPC 协议补丁把可序列化数据送出来。此条与 dispatch 第 4 条一致。

**FACT（App 侧丢事件风险）**：bridge.editorText 有存但无任何消费点（lib grep 仅 extension_ui.dart 内部）；chat_page 只在 initState 订阅流。若 set_editor_text 到达时聊天页未挂载，事件丢失、bridge 的缓存也不会被回读 ⇒ W4 应改为“页面挂载时读 bridge.editorText”或由 bridge 提供一次性消费。

**FACT（ANSI）**：启动实测 pi-lens statusText = "\u001b[39m\u001b[2mLSP Inactive\u001b[22;39m"；web-access widget 行由 theme.fg 生成也含 ANSI。App lib 全量 grep 无 ANSI 清理（仅 escape 键处理），engine_page.dart:911-915 直接 Text(line) ⇒ 需 W4 加 strip。

### 4.3 与既有 findings 的差异（回源核对）

**FACT**：`_scratch/pi-1.5-plan-review-2026-11-04/extensions/findings.md`（上一轮独立审计）的六包版本/路径/完整性、widget 工厂丢弃、powerline TUI-only、lens 认证范围、subagents Android spawn 依赖等结论，本轮回源复核**均成立**。差异与更正：
- findings S8「set_editor_text 只存不消费」**已被当前 App 推翻**：chat_page.dart:271-274 已订阅并写入输入框；但暴露出新问题——bridge.editorText 仍无回读，聊天页未挂载时事件会丢（见 §4.2 末）。
- findings S3「pi-lens 认证宿主范围排除 1.5.0」表述准确，但需补一句：**没有运行时硬拦截**（dist 无版本检查），所以是“未认证可加载”，本轮已实测加载成功。
- findings S10「桌面六包不会自动出现在设备」仍成立：设备用户级 npm 根 = `<pihome>/npm`（pi 1.5.0 package-manager.js:1845 对 user scope 返回 join(agentDir,"npm")），与桌面 `C:\Users\12648\.pi\agent\npm` 是两套目录。
- 第 7 实例 magpie.ts 仍是本地扩展，不在 packages 列表；手机不要求。

## 5. 三环境矩阵（逐包证据状态，不可互相替代）

| 包 | E1 桌面 1.5.0（本轮实测） | E2 旧移动 1.3.0（App v1.4.4/253） | E3 目标 Android 1.5.0 | 结论归属 |
|---|---|---|---|---|
| pi-web-access | 加载 + 5 工具/4 命令注册；未联网调用 | 设备未装/未验；RPC 语义源码对照一致 | UNKNOWN | W4 先做 Android 降级/工具调用；W6-A 设备验 |
| rpiv-ask | 加载 + ask_user_question；select 往返成功 | 对话框子协议源码一致；设备未验 | UNKNOWN | W4 补 confirm/editor/multi-select；W6-A 设备验 |
| rpiv-todo | 加载 + todo 工具调用 + /todos；overlay 工厂不可传 | 同 RPC 工厂限制；设备未验 | UNKNOWN | W4 定 overlay 方案；W6-A 设备验 |
| pi-lens | 加载 + 13 工具/9 命令；惰性激活 + ast-grep 成功（Windows） | 认证范围内但设备未装/未验 | UNKNOWN + Android 原生依赖缺口 | W4/T3 决策 + W6-A 设备验 |
| pi-powerline-footer | 加载 + 9 命令；footer/header/editor/custom/widget 工厂全不可传 | 同 no-op；设备未验 | UNKNOWN | W4/T3 决策（A/B）；W6-A 设备验 |
| pi-subagents | 加载 + 4 工具/19 命令；subagent guide 成功；未真实委派 | 0.77 有旧真机证据；0.84 未验 | UNKNOWN | W4 委派 + spawn + 0.84 数据面；W6-A 设备验 |

**INFERENCE**：E1 的“加载成功/帧行为”对 E2 的 RPC 语义有一定可迁移性（因为 rpc-mode 相同），但**对 Android 的进程/原生/权限/UI 无迁移性**；E2 的旧真机证据只覆盖 0.77 时代的 subagents，不能外推到 0.84 或其余五包。

## 6. 交给 W4 的文件需求与优先级（优先宿主最小改动，允许必要扩展适配）

> 本节全部是**建议/需求（INFERENCE）**，不是已完成的代码改动；W4 实施后须以 diff、测试和 E3 证据重新验收。

### 6.1 必改（App 宿主，T2）

| 文件（现基线） | 改什么 | 为哪几包 | 判据 |
|---|---|---|---|
| pipocket/app/lib/extension_ui.dart（228 行） | SetWidgetRequest 增加 widgetKey；bridge.widgets 改为 Map<widgetKey, {lines, placement}>；清除按 key；对 setWidgetLines/statusText 做 ANSI strip（或集中到显示层）；editorText 增加一次性消费接口 | web-access、todo、powerline、lens、subagents | 两扩展同 placement 的 widget 不互相覆盖；收到 key 清除只清该 key |
| pipocket/app/lib/ui/engine_page.dart（现 898-916） | 扩展状态卡改为按 widgetKey/statusKey 渲染；显示 pi-lens-lsp、stash 等；只依据固定包/版本的源码能力清单提示终端组件限制；clear 帧仅清对应 key，不能据此判断工厂组件；解析 PI_SUBAGENT_ASYNC_JSON 快照（若选） | 五包 | 每个扩展至少一条可见说明；无 ANSI 控制字符 |
| pipocket/app/lib/chat_page.dart（现 271-274、977-1005、2087-2110） | set_editor_text 挂载时回读 bridge 缓存；按 Android 能力拦截/提示 web-access 的浏览器命令；subagents 0.84 工具卡/异步数据面复核 | web-access、powerline、subagents | 聊天页挂载后能收到此前存下的 editorText；/websearch 有明确 Android 提示 |
| pipocket/app/lib/async_runs.dart / team_runs.dart | 按 pi-subagents 0.84 实际 run 格式/工具字段复核（本轮只读源码未见格式变更证据，需 W4 实测） | subagents | 0.84 真机 run 可解析；旧 0.77 用例不回归 |
| pipocket/app/lib/settings_page.dart（扩展安装区，424-570、991-1017） | 设备侧安装六包时复用 pi install 通道；安装/信任提示保持；不预装 | 六包 | W6-A 可安装并可复读命令表 |

### 6.2 可能改（T3 决策，需 W3/W4 联合）

| 包 | 决策点 | 需改哪里 | 不能做什么 |
|---|---|---|---|
| pi-lens | Android 原生依赖不可用时的路线：仅保留可运行子集 + 明确降级 / 补替代依赖 / 标记桌面能力 | 资产（W3）+ App 降级 UI；不建议改 pi-lens 源码 | 不能把“桌面 ast-grep 成功”写成 Android 可用 |
| pi-powerline-footer | A=信息等价映射 + 明确不渲染；B=引擎/RPC 补丁传 footer/header/editor 数据 | A：App 宿主；B：引擎补丁（记录 upstream 基线、维护方式） | 不能要求 App 检测未发的帧 |
| pi-subagents | 后台 spawn 若在 Android 失败：保留前台、明确后台不可用；或补环境（node 垫片已存在） | engine_service.dart 环境注入/App 提示 | 不能以“已加载/已注册”充委派成功 |

### 6.3 W4 的最小验收顺序（建议）
1. 桌面已证项回归：六包加载、42 条扩展命令、24 个扩展工具、ask select 往返、todo 工具、lens 激活+outline、subagent guide。
2. 宿主改动（widgetKey + ANSI + editorText 回读 + 降级提示）先做，单测覆盖。
3. Android 1.5.0 上逐包跑：web-access 工具（一次受控联网/或本地 mock）、ask 四种对话框、todo 工具+命令、lens 有无原生两种、powerline 命令 + 经过逐项证明的信息等价主功能；单纯降级仍列缺口、subagents 前台+后台。
4. 每包记录“加载/注册/调用/交互/降级”五格证据；缺一不算可用。

## 7. 未验证 / UNKNOWN 清单（交给 W4/W6-A 补验）

**设备侧（全部缺）**：手机、平板均无连接（adb devices 空）；E2 设备是否安装六包/版本 = UNVERIFIED；E3 资产不存在 ⇒ 设备项 UNKNOWN。

| 项 | 状态 | 缺什么证据/谁补 |
|---|---|---|
| 六包在 Android 1.5.0 的加载/注册 | UNKNOWN | W3 资产 + W4 隔离启动；W6-A 设备 |
| 六包在旧 1.3.0 设备上的加载 | UNVERIFIED | 设备可用时 W6-A/W4；本轮无设备 |
| pi-lens Android 原生（@ast-grep napi/cli、LSP 服务器） | UNKNOWN（供应链上无 android 平台包） | W4 实测 13 工具逐项 + 显式降级 |
| pi-subagents 0.84 前台/后台 Android 委派 | UNKNOWN（0.77 旧证据不可外推） | W4 受控低成本委派 + W6-A |
| pi-powerline-footer footer/header/editor 在 App 的最终形态 | UNKNOWN（T3 待拍板） | W4 选 A/B 并给证据 |
| web-access 真实联网工具/curator 本地 server/浏览器 | UNKNOWN | W4 受控网络 + Android 降级测试 |
| ask 的 confirm/editor/multi-select/cancel | UNKNOWN（仅 select 实测） | W4 构造四种对话框 |
| 对话框 timeout 字段 / 并发对话框 | UNKNOWN | W4 宿主健壮性测试 |
| pi-lens 在 1.5.0（认证范围外）除加载/outline 外行为 | UNKNOWN | W4 逐工具回归；风险已知 |
| 真实模型/供应商请求 | 未做（本轮选定模型路径使用本地 faux；整个进程树外网行为未观测） | W4 用受控本地响应；真实付费另行授权 |
| 桌面隔离是否完全隔离 | 已证不完全：pi 仍加载 ~/.agents/skills（117 条 skill）；隔离只覆盖 .pi/agent | 记录为方法限制，不当作六包行为 |

**ASSUMPTION（明确标注）**：六包在 E1 的注册/帧行为可作为 E3 的“预期基线”，但**不是**设备验收；若 E3 引擎 loader/依赖闭包与 E1 不同（例如裁剪资产缺 jiti/peer 别名），基线必须重测。

## 8. 附录：证据、命令表与复现

### 8.1 证据文件（本目录 evidence/）

| 文件 | 内容 |
|---|---|
| ENVIRONMENT.json | 仓库 HEAD/状态、输入哈希、桌面 .pi guard 哈希、pi 安装结构（顶层 1.1.0 残留 vs 嵌套 1.5.0）、六包元数据/integrity、npm ls 12 peer 缺失、设备空、App 版本/资产、pi.tgz 哈希 |
| runtime-a-load.json | 隔离启动：get_state/get_commands（44 extension-source / 167 总）、启动期 UI 帧、退出码 0、stderr 空 |
| runtime-a-probe.json | probe 扩展：ctx.mode=rpc、hasUI=true、pi-ai=1.5.0、pi-coding-agent=1.5.0、34 个工具名、cwd/execPath |
| runtime-b-commands.json | /todos、/lens-toggle、/powerline 的 disposition=handled 与 notify/clear 帧 |
| runtime-c-todo.json | todo 工具 create 结果 + entry_appended + rpiv-todos 无内容 clear 帧 |
| runtime-d-ask.json | ask_user_question 的 select 帧 → response → 工具结果 → 第二轮回答 |
| runtime-e-lens.json | pi_lens_activate_tools → ast_grep_outline 成功结果（sample.ts 2 符号） |
| runtime-f-subagents.json | ast_grep_outline 未激活时报 not found（对照）+ subagent guide 成功返回 README |

### 8.2 隔离运行复现命令（在临时目录，非仓库）

**FACT**：隔离根 = C:\Users\12648\AppData\Local\Temp\pi-w1-2026-11-04；只复制 C:\Users\12648\.pi\agent\npm → <root>\agent\npm；settings.json 仅含六条 packages；未复制 auth.json/models.json/sessions。

启动参数：D:\Programs\nodejs\node.exe F:\Pi\node_modules\@earendil-works\pi-coding-agent\dist\bundle\cli.js --mode rpc --no-session --offline（env PI_CODING_AGENT_DIR=<root>\agent，cwd=<root>\cwd）。

探针扩展（-e <root>\w1-probe.ts）在 session_start 读 PI_AI_VERSION 并写 JSON；faux provider（-e <root>\w1-faux.ts）用 pi-ai 的 createFauxCore 在**本地脚本**返回 assistant 消息/工具调用，set_model 到 w1faux/w1-model 后 prompt 触发工具链；模型响应由本地 faux 提供；未独立观测整个进程树网络，不能据此宣称所有扩展零外网。

### 8.3 命令与工具注册表（E1 实测 + 源码核对）

**工具 24 个（六包）**：
- web-access（5）：web_search、source_check、fetch_content、get_search_content、web_enable。
- rpiv-ask（1）：ask_user_question。
- rpiv-todo（1）：todo。
- pi-lens（13）：lens_diagnostics、symbol_search、effective_config、project_report、module_report、read_symbol、read_enclosing、pi_lens_activate_tools、ast_grep_search、ast_grep_replace、ast_grep_outline、lsp_navigation、lens_diagnostic_mark。
- powerline（0）：无工具（纯 UI/命令）。
- subagents（4）：subagent、contact_supervisor、bg_wait、subagents_enable（另有按需注册的 supervisor/watchdog 工具未在本轮会话出现）。
（对照：probe 总工具 34 = 上述 24 + 内建 8 + codemode/tool_search 2。）

**扩展命令 42 条（六包）**：
- web-access（4）：websearch、curator、google-account、search。
- rpiv-ask（0）。
- rpiv-todo（1）：todos。
- pi-lens（9）：lens-toggle、lens-context-toggle、lens-widget-toggle、lens-tdi、lens-map、lens-health、lens-perf、lens-tools、lens-allow-edit。
- powerline（9）：cd、reply、queue、powerline、stash-history、bash-mode、powerline-perf、bash-reset、vibe。
- subagents（19）：subagents-watchdog、subagents、run、subagent-cost、subagents-doctor、subagents-inspect-rpc、subagents-guide、subagents-refine、subagents-fleet、subagents-detach、subagents-stop、subagents-steer、prompt-workflow、subagents-models、subagents-profiles、subagents-load-profile、subagents-refresh-provider-models、subagents-generate-profiles、subagents-check-profile。
（get_commands 另有内建 llama/mcp 2 条 extension-source；总计 44；prompt 6、skill 117；167 总。）

### 8.4 引用抽检（FACT）

收尾按 AGENTS「证据必须回源」按下列文件与行号抽检引用，逐条读回原文一致：pi-web-access index.ts:540/703/757/1429；ask-user-question.ts:476/481/497/514；todo-overlay.ts:23/57/64/77；pi-lens dist/index.js:136767/156210/156699/151707；powerline index.ts:650/1236/3560/3630；subagents node-executable.js:16、async-status-snapshot.js:4/24、tui/render.js:3016、extension/index.js:693；App extension_ui.dart:165/188、chat_page.dart:271、engine_page.dart:898、engine_service.dart:570；pi package-manager.js:1845（设备 npm 根）。抽检全部通过，无转引行号。

### 8.5 输入哈希（FACT，开工绑定）


根 HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9；pipocket HEAD 7182ed947b97aba909dd39858d0ac0455b53262f；开工状态计数 2272/52；收尾根 2275（新增 docs/pi-1.5-handoff/ 与 _scratch/pi-1.5-upgrade-2026-11-04/w1 两个未跟踪目录），pipocket 仍 52，未改任何跟踪代码。
- AGENTS.md A7794BF5…1C42F1；PROJECT.md FE11EAC7…AD8F29；TODO.md 42102BB0…737F0；MEMORY.md 7AD7D595…BC8。
- dispatch v3 EDF5FDEE…B8646E；plan v2 0551E9CD…06BD1D；W0 审计 E6CE837B…0CA4A（与计划绑定值一致）；extensions/findings.md B63DE656…54A7F。
- extension_ui.dart 32926977…208D6；engine_service.dart 46215767…31FF。
- pi.tgz 14,712,812 B / sha256 8962943CD3E52349BE64543E0E5C5A4CADC503C94A1B93B605F11DF36A282B17（与 W0 审计一致）。

## 9. 结论边界

1. **FACT**：六包在 E1（桌面 pi 1.5.0、本机 npm 树、隔离配置）全部可加载，注册 24 个扩展工具 + 42 条扩展命令；四类交互（命令、工具、select 对话框、widget/status 帧）都有实际帧证据。
2. **FACT**：pi 1.5.0 RPC 对 setFooter/setHeader/setEditorComponent/custom 与工厂型 setWidget 不产生帧；这是协议边界，不是 App 缺陷。
3. **INFERENCE**：不做宿主/引擎改动的包（rpiv-ask、rpiv-todo 的工具/命令、web-access 的工具）在 App 侧最接近 T1；但**没有一包**在 E3（Android 1.5.0）上被验证。
4. **UNKNOWN**：设备侧全部；Android 原生依赖（lens/subagents spawn）；T3 两项（lens/powerline）的最终路线；真实联网/真实模型行为。
5. **边界**：本文的六条逐包结论是 **W4/W6-A 的输入**，不是“六包已可用”。六包可用必须由 W4 的宿主适配 + W6-A 的手机/平板证据回答；设备缺失时只能写 UNKNOWN/UNVERIFIED。

**下一步（交给 W4）**：按 §6 必改文件做宿主最小适配 → 在 E3 逐包跑 §6.3 顺序 → 把每包的“加载/注册/调用/交互/降级”五格证据交给 W6-A；lens 与 powerline 先给 A/B 决策与证据，不以加载充可用。
