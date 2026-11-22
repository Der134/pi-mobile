# W4-PROTOCOL — 协议与宿主适配交接

日期：2026-11-04，Asia/Singapore。作者：w4-proto（task-1）。范围：派发 v3 W4 第 1/2/3 条与协议/宿主相关第 6 条。**FACT**：所有探针在系统临时目录 %TEMP%/w4-proto-d930a096 的隔离副本执行；pipocket 零跟踪文件修改、未提交；本会话 adb devices 为空，**没有任何设备 PASS**。结论分类按 AGENTS §5.7。

## 1. 结论摘要

- **FACT**：pi 1.3.0 → 1.5.0 的 RPC 帧协议**未变**：dist/modes/rpc 下 rpc-mode.js、jsonl.js、rpc-client.js、rpc-types.js 四个文件两版 SHA256 逐一相同（§5.1）。App 需要改的是**帧语义适配**（setWidget.widgetKey、dialog timeout），不是 JSONL 格式。
- **FACT**：目标 pi 1.5.0 引擎 + W1 固定六包实测：六包加载成功；会话命令表 **56 条**（44 extension-source，其中六包 42、另 2 条内置 llama/mcp；另 prompt 6 + skill 6）；对话框 select/confirm/input/editor/cancel/并发倒序/超时/重启全部按预期（§4 P-E）。
- **FACT**：App 宿主补丁 17 个文件（9 个库/测试改动 + 新增 5 个测试/逻辑文件 + 3 个真实夹具），已生成 **v2** patches/app-proto/app-proto.patch（SHA256 ca4bd775…09282，72,370 B；9 个 lib 文件 = 8 改 1 新、5 个测试文件 = 4 新 1 改、3 个真实 0.84 夹具），对 pipocket HEAD 7182ed9 的 git apply --check **退出 0**，另以 GIT_INDEX_FILE + read-tree HEAD + git apply --cached --check 做 index-only 校验**退出 0**（均只检查未应用）。
- **FACT**：隔离副本 dart analyze = No issues found!（退出 0）；tools/run-logic-tests.ps1 = **62/62 文件通过**（退出 0，stderr 0 字节），其中新增/更新 5 个测试文件（§7）。
- **UNKNOWN**：Android/手机/平板运行时、六包主功能设备证据、P-Q/Q-C/Q-S 冻结材料、P-I 视觉/图片路径——均未验证，缺什么见 §8。

## 2. 输入与绑定

**FACT**：开工/关键节点实测值（完整见 [INPUTS.json](INPUTS.json)；证据副本见 evidence/）：

| 输入 | 绑定值（任务） | 实测值 | 判定 |
|---|---|---|---|
| 根仓库 HEAD | —（要求记录） | 69ec483749f2139a548b6e2de4df968ca04e81b9 | FACT |
| pipocket HEAD | 7182ed947b97aba909dd39858d0ac0455b53262f | 同 | MATCH；跟踪文件改动 0 |
| W0-F 修订审计 | 3f8c932c…d56205ee | 同 | MATCH |
| W1 修订报告 | 7e8eda7e…bd66a9b | 同 | MATCH |
| W3 candidate pi.tgz | 65fb4a06…7baf8b8c（15,340,586 B） | 同 | MATCH |
| 派发 v3 | 开工实测 6ed0c2fc…cdc21c7 | 同 | MATCH；收尾 lead 并发更新为 8c0754d5…a53a34（只读快照，未改） |
| W3-ENGINE.md | 797c3beb…a99b9 | **0a57a2497f62d4ad…95bedee** | **MISMATCH→已按 lead 确认权威值执行** |

**FACT（W3-ENGINE 漂移处理）**：任务绑定值 = lead/W3-review-evidence/W3-ENGINE.before.md（补正前快照）；当前 W3/W3-ENGINE.md 与它逐行比较仅多出顶部一段「FACT（lead 直接补正）」（run.py inspect smoke2→smoke4、非零退出即终止）。lead 2026-11-04 回复确认当前权威值 0a57…，本报告引用/执行均按 0a57 版；旧值与差异原因同时记录于 INPUTS.json。

**FACT（收尾实测）**：pipocket 跟踪文件修改 0、未跟踪 128（既有 verification 等，非本任务）；根仓库 status 6307 条（绝大多数既有 _scratch/.scratch 未跟踪资料 + lead 维护的 CHANGELOG/TODO 修改）。不称工作树干净。

## 3. 环境与隔离（FACT）

- 引擎：W3 candidate pi.tgz 解压 → %TEMP%/w4-proto-d930a096/engine/pi-apk（@earendil-works/pi-coding-agent 1.5.0）；旧基线 = pipocket 现资产 pi.tgz 解压 → engine130/pi-apk（1.3.0）。
- 启动参数与 App 一致：node dist/cli.js --mode rpc --no-session --offline；PI_CODING_AGENT_DIR/HOME/USERPROFILE 指向隔离目录；环境变量名匹配 API_KEY|TOKEN|SECRET|CREDENTIAL 的一律删除；无真实凭证、无真实模型请求（P-A/P-E 用本地 faux w1faux 或临时扩展，零计费）。
- 六包：只读复制 W1 隔离 npm 树 → probes/w1/agent（版本逐一核对：web-access 0.46.0、rpiv-ask 2.15.0、rpiv-todo 2.15.0、pi-lens 4.4.8、powerline 0.22.0、subagents 0.84.0）。
- App：pipocket git ls-files app tools 的 265 个跟踪文件 + app/.dart_tool/package_config.json → work/（pipocket 的 rootUri 为 ../，天然指向隔离 app）。所有 App 改动只在此副本。
- 工具链：node v24.21.0；Dart 3.13.4（F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe）。

## 4. 探针表（来源 / 入口 / 固定输入 / 预期 / 环境 / 结果 / 证据）

> 全部无模型、无网络、无计费（P-A/P-E 仅本地进程）。App 侧项若需 Flutter 运行时（本机 flutter test 起不来，AGENTS §5.3）则以纯逻辑测试/源码回源标注，**不冒充运行 PASS**。

### P-R RPC 帧健壮性 — **FACT（引擎侧执行）**
- 来源：W0-F §6 P-R；入口：目标 1.5.0 rpc-mode.js + jsonl.js；输入：JSONL 命令流。
- 结果（evidence/probes/p-r.json、raw/p-r-case*.json）：
  1. **任意字节切分 + 两 id 交错**（按 1/7/4096 字节写、含 4096 块内多行）：chunk-a/chunk-b/chunk-a2/chunk-b2 **各恰好 1 个 response，success=true**。
  2. **未知字段 + U+2028/U+2029 在 JSON 字符串内**：get_state success=true（严格 LF 分帧，未把 Unicode 分隔符当换行）。
  3. **无 pending 的 extension_ui_response**：被忽略，后续 get_state 正常（不崩溃）。
  4. **EOF 无换行**：最后一帧 {"type":"get_state","id":"eof-no-newline"} 不带换行即关 stdin ⇒ **收到 1 条 response 且退出码 0**（jsonl.js onEnd 处理缓冲尾巴）。
  5. **旧代退出→新代**：杀进程后新进程 get_state success；引擎进程本身无跨代状态。
- 未执行/边界：App 侧 EngineService._onLine 的 _owns/_publishes 代际守卫与「扩展 response 不进普通 rpc pending」为源码回源（engine_service.dart:1027-1133,1141-1155）+ 纯逻辑测试（extension_ui_test），Flutter 运行时**未运行** ⇒ 该半项标 **UNKNOWN（设备/Flutter 运行时）**，不写 PASS。

### P-S 工具参数校验成对（1.3.0 vs 1.5.0）— **FACT（执行）**
- 来源：W0-F P-S；入口：两版 pi-ai 的 validateToolArguments；输入：固定 tool schema（required string/integer/array/boolean/optional、额外字段、嵌套、union、悬空 $ref）。
- 结果（evidence/probes/p-s.json，9 用例，3 同 6 异）：
  - 1.5.0 语义改由 **@earendil-works/pi-schema compile(parse,{coerce:true,unresolvedRefs:"reject"})** 实现（pi-ai/dist/utils/validation.js）；1.3.0 为旧 TypeBox 校验。
  - {s:null,n:"3.5",a:"x",b:"true",optional:null}：1.5.0 强制转换成功 → {s:"null",n:3,a:["x"],b:true}（optional 删除）；**1.3.0 拒绝**（must be integer / must be array）。
  - 缺参错误：1.5.0 逐属性 - s: missing；1.3.0 - s: must have required properties …。类型错误：1.5.0 - n: expected integer, got string（与 W0-F 要求句式一致）；1.3.0 must be integer。
  - 悬空 $ref：1.5.0 仅拒绝该位置 - e: unresolved reference #/$defs/missing；1.3.0 schema is false。
  - argumentsError 路径两版一致。
- **INFERENCE**：App 不直接调用该函数；影响面是扩展工具参数（六包经引擎校验），W6-A 需回归扩展工具卡。

### P-E 扩展加载与对话框 — **FACT（目标引擎 + W1 六包，桌面进程）**
- 入口：宿主 extension loader（--extension / settings packages）；输入：W1 隔离 npm 树 + 本地临时扩展 probes/ext/w4-dialogs.ts（命令 /w4-dialog 触发，零模型）。
- 结果（evidence/probes/p-e.json、raw/p-e-*.json）：
  - 加载/注册：会话命令表 **56 条**（44 extension-source = 六包 42 + 内置 llama/mcp 2；另 prompt 6 + skill 6）；启动帧 7 个 powerline key clear + pi-lens-lsp/stash status + subagent-async（与 W1 记录一致）。
  - **检测口径（复核 MINOR-12）**：evidence/probes/p-e.json 是**处理后摘要**（只保留 10 条启动帧、ansiPresent 以处理后字符串判定）；原始权威是 raw/p-e-load.json（11 条帧，含 pi-lens-lsp 的 ANSI statusText 与 subagent-async）。报告正文不依赖摘要中的帧数/ANSI 标志；原始事实以 raw 为准。
  - 对话框：select→"Alpha"、confirm→true、input→"typed-answer"、editor→"edited 换行 text"、cancel→null（cancelled）。
  - 并发：confirm + input 同时挂起，**先回 input 再回 confirm（倒序）** → {confirm:true,input:"conc-input"}。
  - timeout：帧带 timeout:400；扩展侧 **412 ms** 收到缺省 undefined（引擎 auto-resolve）；客户端此后发的迟到回执被引擎忽略（无 error/崩溃），随后新 confirm 正常完成 → 引擎状态未坏。
  - 重启：挂起 confirm 时杀进程；新进程正常服务（旧 pending 不跨进程复活）。App 侧弹层关闭由 cancelAll 广播 + 纯逻辑测试覆盖。
- 边界：Android 设备未跑 = UNKNOWN；multiSelect 走 ask 包的 input 退化文本路径（源码 FACT，本轮未再跑）。

### P-H 会话（旧 1.3 副本 → 1.5.0）— **FACT（执行）**
- 输入：_scratch/f3-verify-2026-10-09/f3probe.jsonl（SHA256 923d2f4f…61fa41，W3 同源；4 行 = session header + 3 条 user message，分叉 f3a→f3b/f3c）只读复制，副本头行 cwd 改为隔离工作区。
- 结果（evidence/probes/p-h.json、raw/p-h-session-run.json）：switch_session success；get_entries 4 条；get_tree 分支结构可读；get_messages **2 条**（复核 MINOR-1 回源 raw 更正）；get_session_stats success；export_html 生成 289,797 B 文件；get_fork_messages 有可 fork 用户消息；fork success；clone success；set_session_name 后 get_state.sessionName=W4-PH-RENAMED。
- **FACT**：源夹具哈希前后不变；副本哈希变化（引擎把 thinking_level_change 写进副本，属预期写入）。
- 未覆盖：v1/v2/v3 全格式、压缩条目、truncated toolcall、图片、扩展条目、写盘失败注入 ⇒ **UNKNOWN**（夹具无这些形态；不写 PASS）。

### P-A 大工具参数流式 — **部分 FACT**
- 输入：本地 faux provider 脚本让模型发起 write 工具，参数 content = 90KiB / 500KiB；入口 prompt RPC。
- 结果（evidence/probes/p-a.json）：**90KiB**：tool_execution_start/end 各 1，文件实际 90,000 B，最终 toolCall 参数 content 长度 90,000（结构等于输入），帧内 **无 partialJson 泄漏**，末帧顺序 message_end…→turn_end→agent_end→agent_settled，提示后 73.7 s 完成（faux 逐 token 流式）。**500KiB**：120 s 窗口内未 settled（message_update 已 9,159 帧、tool_execution_start 未出现），文件未写出 ⇒ **UNKNOWN（未完成，不判 PASS）**。
- 边界：W0-F 要求的两版各 5 次耗时/峰值内存未做全（内存无法测量；只 1.5.0 单次/尺寸）；App 侧卡片去重归 chat_reducer 纯逻辑测试（既有 tool_delta_test 等通过）。

### P-I 图片 — **UNKNOWN**
- 缺：可执行的视觉/图片供应商受控响应夹具（本地 faux 可跑文本路径但本轮未构造图片消息）、设备端 App 6MiB 拾取限制运行环境。**FACT（源码回源）**：SafePickedFile.kt 非图片默认 64KiB、图片 6MiB（W0-F 复核已引）；未运行。

### P-C MCP 配置面 — **FACT（引擎侧）**
- 入口：目标引擎 + 最小本地 stdio MCP server（记录收到的 JSON-RPC 方法）；输入：agent 目录 mcp.json。
- 结果（evidence/probes/p-c.json）：普通 JSON → 引擎实际连接：initialize、notifications/initialized、tools/list 均观察到；**BOM 前缀 mcp.json 同样连接成功**（stripBom）；非法 file: URL 配置下引擎不崩溃且合法 server 仍启动（拒绝文本 stderr 为空 = 观测边界，标 UNKNOWN 具体错误文案）；项目 .pi/mcp.json 在未信任时**未启动**（符合文档/config.js）。
- **FACT**：D23 写入例外（mcp add 同名整体替换会丢 url/env/headers ⇒ 直读写 mcp.json）属 App mcp_config.dart 既有纯逻辑，本轮 mcp_config_test 通过（在 62/62 内）；本轮未改该文件。

### P-F 配置面 — **FACT（引擎侧）+ 真实错误**
- 结果（evidence/probes/p-f.json）：全局 settings.json 带 BOM + 未知键：引擎启动成功，未知键/未知 provider/model **保留**（bytes 190→190，BOM 保留）；项目 .pi/settings.json 未信任时**未生效**（thinkingLevel 仍 off、model unknown）；settings 引用不存在 npm 包时引擎**启动成功**（2 条 builtin 命令，stderr 0，未联网自动安装）。
- **FACT（真实错误）**：pi install … --offline 返回 **exit 1**：Unknown option --offline for "install" ⇒ 原计划的「离线显式安装缺包必须失败」未按设计执行，**安装路径未验证**（不联网尝试）；原始错误在 evidence/probes/p-f.json。
- App 侧：SettingsManager 统一配置入口未改所有权；写入改为读-改-写（mergeSettingsPatch）并有回归测试（§6/§7，对应 W4-PACKAGES §E）。

### P-D pi-ai 直接消费者（W1 清单回源）— **FACT（静态+运行态导出），动态请求路径部分 UNKNOWN**
见 §5.4 表；搜索范围 = W1 六包目录全部 .js/.ts/.mjs/.cjs（746 文件）+ 两版引擎 dist。**结论**：六包对 pi-ai 的**值导入**只有 declarationsEqual/getCurrentSystemMessage/getCurrentTools/toToolDeclaration/clampThinkingLevel/StringEnum（1.3/1.5 均导出，不破）；telemetryContext（D1）在 pi-lens 是其**本地变量**，不是 pi-ai 选项消费者；before_provider_headers（D4）在 pi-subagents 0.84 有真实消费者（onRuntimeEvent，为 forkCacheKey），动态头部断言需 P-Q 类请求捕获 ⇒ **UNKNOWN**；formatUserAgent 1.5.0 新增、1.3.0 无（无扩展导入）；resolveTranscriptTools 1.5.0 签名由 (messages, supportsToolAdditions:boolean) 改为 (messages, support)（无外部消费者，App 不受影响）。

### P-Q / P-Q-C / P-Q-S — **UNKNOWN（未准备材料）**
- 缺：**用户授权的可执行会话副本 + 冻结 provider/id/api/compat/contextWindow + compaction enabled/reserveTokens/keepRecentTokens + retry 配置 + 扩展清单 + 受控 overflow/成功响应夹具 + usage**。本轮无真实凭证、未获真实计费授权，不伪造会话/模型；**不套用总数 3 或 4**。P-Q-S（分裂轮次 2/1/1=4）同样单列前提，未执行。
- 现有可复用：probes/w1/w1-faux.ts（本地 faux provider）+ P-H 的会话副本机制可作为后续补齐起点，但均非「真实授权会话+真实模型设置」。

### P-B 分支摘要 — **FACT（消费者判定：不适用）+ UNKNOWN（SDK 能力）**
- 搜索：六包 401+148+101+46+33+17 文件中 navigateTree|generateBranchSummary|session_before_tree **0 命中**；App session_files.dart:12-14,278-281 明确注释「navigateTree 只对扩展开放、不在 RPC 命令表，App 只能只读 get_tree + fork」；session_manager.dart:708-715 仅 get_tree。
- **结论**：App/六包**无分支摘要消费者** ⇒ 按 W0-F「无消费者须附搜索范围后标不适用」判 **不适用**；SDK 一般能力**未验证（UNKNOWN）**，不新增界面。

### 清单外/未执行（透明记录）
- P-S2（Refine/BigInt/Codec/Format 等 pi-schema 深水区）、P-X（扩展 pi.exec 进程组）、P-H2（摘要 max_tokens/effort）、P-T（Flutter 入口终端组件不适用）、P-O（durable/chord/env/telemetry 直接消费包）**不在 task-1 指定清单**（派发 v3 W4 第 1 条列出的探针为 P-R/P-S/P-E/P-H/P-A/P-I/P-C/P-F/P-D/P-Q/P-B；W4 派发另提 P-M 仅目录级）。本轮**未执行**，标 **UNKNOWN（未安排/未准备材料）**，不写 PASS；其中 P-D 消费者搜索已顺带覆盖 pi-ai 面，P-B 已按无消费者判不适用。

### P-M 模型目录（仅目录级）— **FACT**
- 结果（evidence/probes/p-m.json）：无凭证隔离配置下 get_available_models success、**0 条**；set_model 无效 provider/model → success:false，"Model not found: …"；set_thinking_level low success 但 get_state.thinkingLevel 仍 "off"（无可用模型时的实际行为，如实记录）。
- 边界：只证明目录/选择入口，不证明请求参数/重试/SDK 兼容（W0-F 限制）。

## 5. 1.3.0 → 1.5.0 差异核对

### 5.1 RPC 帧（FACT）
dist/modes/rpc/rpc-mode.js、jsonl.js、rpc-client.js、rpc-types.js 两版逐字节相同（SHA256 见 evidence/engine/version.json）⇒ 帧格式/JSONL 分帧/extension_ui_request 各 method 的**发出语义**不变（setWidget 仍「工厂丢弃、字符串数组发送」，setFooter/setHeader/setEditorComponent no-op，custom 返回 undefined）。App 无需改帧解析格式，只适配字段（widgetKey/timeout）。

### 5.2 引擎内部差异（影响面判定）
evidence/engine/engine-tree-diff.json：1.5.0 6,418 文件 vs 1.3.0 6,291；新增 188 / 删除 61 / 变更 493 / 相同 5,737。与 App 相关的变更（非 node_modules）：core/session-manager.js、core/agent-session.js、core/compaction/{compaction,branch-summarization}.js、core/settings-manager.js、core/settings-schema.js、core/model-config.js、core/model-resolver.js、core/model-runtime.js、core/usage-totals.js、core/mcp-servers.js、extensions/mcp/{config,oauth,cli}.js、core/extensions/{loader,virtual-modules}.js、core/export-html/*、utils/pi-user-agent.js；新增 core/pi-ai-schemas.js、core/client-identity.js、core/pi-ai-extension-view.js、docs/models-configuration.md；删除 core/provider-attribution.js。
- **INFERENCE**：App 不直接 import 引擎内部模块 ⇒ 以上变更加载到既有 RPC 面即被隔离；**唯一确认的可见语义变化**是 §5.4 的 extensions/pi-ai 面与 §4 P-S 的工具参数校验。
- **FACT**：未改 EngineService（唯一进程入口）、SessionManager、SettingsManager 所有权/工作区链路、一次性 CLI 通道；SettingsManager.writeSettings 仅把 cur.addAll 抽成纯函数 mergeSettingsPatch（语义等价 + 明确保留未知键）。

### 5.3 会话 / 配置 / MCP / 用量
- 会话：RPC 命令表与 1.3 一致（switch_session/fork/clone/get_entries/get_tree/export_html/set_session_name…）；P-H 实测旧副本可读、可 fork/clone/rename，写盘新增 thinking_level_change 条目（预期迁移行为）。
- 配置：settings-schema.js/settings-manager.js 变更；P-F 实测 BOM/未知键/项目信任/缺包启动；App 写路径保留未知键（§6）。
- MCP：mcp.json 仍 mcpServers 形状、stripBom、项目仅 trust 后读取；P-C 实测连接。D23 例外（exposure 不能走 CLI、mcp add 同名整体替换丢字段）未变，App mcp_config.dart 既有实现/测试未改。
- 模型用量：usage-totals.js、model-*.js 变更 ⇒ 仅影响引擎内部统计/目录；App 展示字段（tokens/cost/contextUsage）无帧格式变化（get_session_stats 结构两版同源 RPC）。**INFERENCE**（未构造双版成对 usage 帧，W6-A 可补）。

### 5.4 扩展 pi-ai 直接消费者（P-D 表）
| 消费者 | 包/文件 | 1.3.0 | 1.5.0 | 判定 |
|---|---|---|---|---|
| StringEnum 值导入 | rpiv-todo/tool/types.ts | 导出 | 导出 | 兼容（P-E 实测加载成功） |
| clampThinkingLevel | web-access/dist/index.js（动态 import） | 导出 | 导出 | 兼容 |
| declarationsEqual/getCurrentSystemMessage/getCurrentTools/toToolDeclaration | subagents 0.84 bundle（运行时值导入） | 导出 | 导出 | 兼容（P-E 加载成功） |
| complete/streamSimple | web-access /compat 动态 import | compat 导出 | compat 导出 | 兼容 |
| resolveTranscriptTools | 无包消费者 | 布尔参数 | (messages, support) | App 不消费 ⇒ 无影响；引擎内部已改 |
| formatUserAgent / getPiUserAgent | 无包消费者 | 无 formatUserAgent | 新增 formatUserAgent，内置 getPiUserAgent(version) | 仅引擎内部 UA；App 无影响 |
| telemetryContext | pi-lens 本地同名变量（非 pi-ai 选项） | — | — | 非消费者 |
| before_provider_headers | pi-subagents 0.84 onRuntimeEvent | 事件存在 | 事件存在 | **真实消费者**；动态头部断言 UNKNOWN（P-Q 类材料） |
| appendGrammarToolInputJsonDelta/close… | 无包消费者；两版均非公开导出 | 内部 | 内部 | 不适用 |

## 6. App 宿主改动（补丁逐项；file:line 为补丁后隔离副本新行号）

| 文件 | 改动 | 依据 | 测试 |
|---|---|---|---|
| app/lib/extension_ui.dart | ① SetWidgetRequest 增 widgetKey（缺省 (no-key)，**不回落 placement**）② bridge.widgets: Map<String,ExtWidget{lines,placement}>，clear 只删该 key ③ stripAnsi（CSI/OSC/Fe 最小集，仅显示层）④ editorText 一次性 takeEditorText()/discardEditorText()/hasEditorText ⑤ forget(id)（超时不发迟到帧）⑥ cancelledAll 广播 ⑦ dialog timeoutMs 解析 | W1 R3/R4、W4 派发第 3 条、w4-pack A1/A2/A3/A4 | extension_ui_test（widget 同 placement 两 key 并存/分行清除/ANSI/一次性消费四场景/超时字段） |
| app/lib/extension_ui_dialogs.dart（新） | 纯逻辑 ExtDialogTracker：超时到期、并发独立、重启 cancelAll、迟到回执判定 | W1 R4、w4-pack A4/B | extension_ui_dialogs_test |
| app/lib/extension_ui_host.dart | 按 timeout 起本地计时器 → 关闭对应弹层 + forget（不回迟到帧）；cancelledAll → 关所有旧代弹层；并发按 id 独立；_DismissOn 单订阅流保证先判后建不丢 | W1 R4、w4-pack B | 纯逻辑 tracker + P-E 引擎侧实测（宿主 UI 运行 = UNKNOWN） |
| app/lib/chat_page.dart | ① initState 订阅后回读 takeEditorText()（未挂载期间不丢）② 实时接收后消费（重挂载不覆盖新草稿）③ 会话切换 discardEditorText() ④ statusText: status.json 传给 parseAsyncRun ⑤ web-access Android 提示（见 P2 状态） | W1 §4.2/R4、w4-pack A3/D | extension_ui_test（消费语义）、async_runs_084_test、local_commands_test |
| app/lib/async_runs.dart | parseAsyncRun(statusText:)；_state 先读 status.json.state：failed/error/timeout→异常、queued→启动中、running→运行中，其余回落既有日志/terminal 判据；损坏 status 且无其他判据→状态未知 | w4-pack D（真实失败 run 的 process-terminal exitCode=0 曾被误判已完成） | async_runs_084_test（真实 0.84 run 夹具：旧判据=已完成 → 新判据=异常；四态 + 兼容旧 run） |
| app/lib/settings_merge.dart + app/lib/settings_manager.dart | 新增纯函数 mergeSettingsPatch（读-改-写浅合并），writeSettings 改用它 ⇒ App 写入保留 powerline 等未知键 | w4-pack E（扩展直写 settings.json） | settings_preserve_test |
| app/lib/ui/engine_page.dart | ① widget 按 widgetKey 渲染（含 placement）② status/widget/title 显示层 stripAnsi（原始帧仍由 EngineLog 落盘）③ 静态能力清单（powerline/todo/lens/web-access/subagents 各一条，依据固定版本源码，非 clear 帧推断） | W1 §6.1、w4-pack C1/C3、R3 | extension_ui_test（数据面）+ 源码回源 |
| app/lib/local_commands.dart | **v2**：commandPathOf 读 sourceInfo.path（真实 get_commands 形状；顶层 path 兼容兜底）+ webAccessAndroidHint 仅对 **/websearch** 提示（终端 curator + xdg-open），**/curator 为配置读写、不降级**；命令仍转发 | W1 §3.1、W4-PACKAGES §3.1/§5、w4-pack F（P2） | local_commands_test（12 断言，真实条目契约） |
| app/test/logic/fixtures/subagents084/* | 真实 0.84 后台 run 样本（status.json/process-terminal.json/subagent-log），随补丁进测试 | w4-pack D | async_runs_084_test |

**P0/P1/P2 对账（对 w4-pack proposals-for-app.md）**
- **P0 全部已实现**：A1 widgetKey（(no-key) 缺省、key 级清除、不以 clear 判工厂）；A2 ANSI 显示层 + 原始帧保留；A3 editorText 一次性消费 + 挂载回读（四场景测试）；A4 dialog timeout 解析 + 宿主超时关单层 + pending 清理（forget 不回迟到帧）+ 并发按 id + 停止 cancelAll（引擎侧已实测 auto-resolve≈412ms/迟到被忽略）。
- **P1**：① async_runs 0.84 status.json 权威判定**已实现**（真实夹具，旧误判已复现并修正）；② SettingsManager 读-改-写保留未知键**已实现**+回归；③ engine_page 按 key/ANSI/固定能力说明**已实现**。
- **P2（仅记录，未扩范围）**：web-access **命令级拦截**（/websearch、/google-account 本地提示不发送；/search 放行）**未实现**——v2 补丁只有 **/websearch** 提示后照常转发（不改变转发语义，避免以提示冒充主功能）；/curator 不做提示（配置读写命令，与 web_search 的 curator 浏览器视图**不是同一路径**）。subagents async 快照面板（PI_SUBAGENT_ASYNC_JSON 渲染）**未实现**（属 W6-A/后续）。

## 7. 静态检查与测试（FACT，隔离副本实测）

- dart analyze（隔离 work/app）：No issues found!，退出 0（evidence/tests/dart-analyze.*）。
- tools/run-logic-tests.ps1（隔离副本，按目录发现规则）：**62/62 文件通过**，退出 0，stderr 0 字节（**v2 补丁后复跑**：evidence/tests/logic-tests.stdout.txt / logic-tests.exit.txt / logic-tests.stderr.txt；v1 同结果另存 logic-tests.v1-62of62.*）。
- 本次新增/更新测试（PASS 断言数按实际 stdout 计）：extension_ui_test **46**（widgetKey 隔离/ANSI/一次性消费四场景/timeout/forget/既有回归）、extension_ui_dialogs_test **15**（超时/并发/重启/迟到）、local_commands_test **12**（Android 降级判定 + 真实 get_commands 形状契约；/curator 必须 null）、async_runs_084_test **10**（0.84 状态判定，含真实夹具）、settings_preserve_test **7**（settings 保留未知键）。
- 未跑：flutter test（本机 Unable to connect to flutter_tester，AGENTS §5.3）；无设备测试。

## 8. UNKNOWN / 未验证 / 真实错误（保留原始错误）

1. **UNKNOWN（本会话发现并绕开的真实错误）**：扩展在 session_start 里直接 await ctx.ui.select(...) 会**死锁**——此时 RPC stdin reader 尚未 attach（rpc-mode.js 在 runtime/session 初始化之后才 attachJsonlLineReader），客户端回执无法被读取。探针改为「session_start 只登记、命令 /w4-dialog 触发对话框」后全部通过。**这是宿主/扩展时序限制，不改变 App 侧结论**；设备上的扩展若在 session_start 弹对话框同样会卡住（W6-A 可复验）。
2. **UNKNOWN**：P-Q/Q-C/Q-S —— 缺真实授权会话副本 + 冻结模型/压缩参数/retry/扩展清单 + 受控响应夹具 + usage；无真实凭证与计费授权，**未套总数 3/4**。
3. **UNKNOWN**：P-I（图片/视觉）——缺受控视觉响应与设备端 6MiB 拾取运行；只有源码 FACT。
4. **UNKNOWN / 不完整**：P-A 500KiB 在 120 s 窗口未完成（90KiB 通过）；W0-F 要求的双版各 5 次耗时/峰值内存未做全。
5. **UNKNOWN（设备）**：Android/手机/平板上的六包加载、对话框回执、widgetKey/ANSI/editorText、MCP、设置、会话迁移全部未跑；W1/W3/W4 的桌面证据不能当设备 PASS。
6. **FACT（真实错误）**：pi install … --offline → exit 1 Unknown option --offline for "install"（P-F），离线显式安装未验证。
7. **UNKNOWN**：web-access 真实联网工具调用/curator 本地 server/google-account cookie 路径；curatorRemote 暴露面；均为 P2/设备级。
8. **UNKNOWN**：/powerline 与 App 并发写的设备侧同文件确认（桌面证据 ≠ 设备路径；W6-A 需确认 PI_CODING_AGENT_DIR 与 SettingsManager 指向同一文件）。
9. **FACT（输入漂移）**：W3-ENGINE.md 绑定值 797c… ≠ 实测 0a57…（lead 补正），已按 lead 确认权威值执行并记录差异（§2）。
10. **工作区边界（非本任务缺陷）**：本机 flutter test 起不来、无 Android 设备、adb devices 空——这些限制使 App UI 运行时与设备项只能 UNKNOWN，不得写 PASS。
11. **FACT（测试自身缺陷，已修）**：async_runs_084_test 初版用进程 cwd 相对路径找夹具，套件从仓库根启动时 7 个断言失败；改为 `Platform.script.resolve('fixtures/subagents084/...')` 后从仓库根复跑通过。真实失败日志保留在 evidence/tests/logic-tests.round1-61of62.stdout.txt（61/62 那一轮）。
12. **FACT（环境 flake）**：同一轮套件里既有的 asset_transaction_test 曾因磁盘/杀软争用长时间未完成并计一次失败；单独复跑 `dart run test/logic/asset_transaction_test.dart` → PASS。最终整套复跑 62/62 见 evidence/tests/logic-tests.*（不隐藏首轮 61/62 失败记录）。
13. **UNKNOWN（P-A 子项缺口，复核 MINOR-7）**：W0-F P-A 还要求「工具 start→部分结果→abort→end/message_end/settled、两种末帧顺序、中断、双版各 5 次耗时/峰值内存」；本轮只做 1.5.0 单次 90KiB 完成 + 500KiB 120s 未完成。**abort/中断、末帧顺序对照、1.3.0 成对与 5 次样本均未执行**；内存未测量。
14. **UNKNOWN（P-E 子项缺口，复核 MINOR-8）**：W0-F P-E 要求「先宿主 pi extension loader，再独立 Node SDK 导入」；本轮只做宿主 loader 路径（目标引擎 + W1 六包 + 临时扩展）。**独立 Node SDK 导入/执行路径未做**（仅 P-D 做了库导出级探测，不能替代）。
15. **UNKNOWN（P-C 子项缺口，复核 MINOR-9）**：W0-F P-C 还含 direct/deferred/hidden/codemode 与工具覆盖、OAuth auto/dcr 与既有 client、恶意 file:/custom URL、配置写回不丢 url/env/header、codemode 同时 3 任务/中文搜索；本轮只做 stdio 连接、BOM、非法 file URL 不崩、项目未信任忽略四例。**其余子项未执行**（App 侧 mcp_config 的 D23 写回由既有 mcp_config_test 覆盖，不等于引擎 MCP 全链验证）。
16. **UNKNOWN（P-F 子项缺口，复核 MINOR-10）**：W0-F P-F 的「保存不信任项目」「离线 -e 固定版本包」未做成对验证；本轮做了项目未信任**读取忽略**与 BOM/未知键/缺包启动，**写入侧不信任语义与离线 -e 固定版本包加载未成对验证**。
17. **UNKNOWN（用户桌面配置外部变更，非本 worker）**：复核期间（00:18–00:21）用户 `C:/Users/12648/.pi/agent/` 的 models.json（91,214→116,952 B）、mcp.json、magpie.ts 被**外部进程**改动；W1 十个 guard 文件内容仍 MATCH。**本 worker 的调用面已自证隔离**（22:40–22:55 无 pi 调用、首次引擎启动 23:05:51、所有 spawn 显式 PI_CODING_AGENT_DIR+HOME+USERPROFILE、临时树无 91,214 B 文件、证据目录无该文件，且未读取其内容），归属 UNKNOWN，由 lead 对账；后续继续不访问/不触碰。

## 9. 交付清单 / 应用方式 / W6-A 回归建议

- 本目录：W4-PROTOCOL.md、INPUTS.json、commands.jsonl、evidence/（原始探针 JSON/日志、引擎差异、测试/analyze 日志、补丁检查）。
- 补丁（**v2**，复核 MAJOR-1/2 修复后重新生成）：[app-proto.patch](../patches/app-proto/app-proto.patch)（SHA256 ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282，72,370 B）。应用：先核对 pipocket HEAD 7182ed9 与工作树跟踪修改为 0，再 git apply --check → git apply（本轮只做 check，未应用；worktree 与 index-only 两种 check 均退出 0）；改动文件完整副本与 SHA256 见 [files/SHA256.json](../patches/app-proto/files/SHA256.json)（LF 归一内容哈希；core.autocrlf=true 工作树 apply 后为 CRLF，W6-A 按内容/LF 归一比对，见复核 MINOR-16）。
- **设备证据绑定说明**：W4-E3 的设备实测证据绑定 **v1 补丁 dfbd73d2…273e0c**；v2 只改 web-access 提示的路径读取（sourceInfo.path）与语义（仅 /websearch，/curator 不降级），宿主 widgetKey/ANSI/editorText/timeout 行为未变，**设备未复测 v2**，交 W6-A 回归；W4-E3 报告不改。
- 探针可复现脚本已归档：[evidence/probes/repro/](evidence/probes/repro/)（lib/p-r/p-s/p-d/p-e/p-h/p-f/p-m/p-c/p-a、临时扩展 mcp server、tools-tree-diff），协议证据清单见 evidence/SHA256.json。
- **W6-A 回归建议**：① 合并后重跑 analyze + run-logic-tests.ps1（预期 62/62）；② 安装 APK 后用引擎页观察 widget 卡按 key 分区、无 ANSI；③ 用 rpiv-ask 触发 select/confirm/editor 与 timeout 字段，确认弹层到点关闭、无第二次回执；④ 用 pi-web-access 触发 web-activity widget 与 /websearch 提示；⑤ 用 pi-subagents 后台 run 验证失败 run 显示异常而非已完成（真实 run 目录）；⑥ 确认 App 设置页改一项后 settings.json 中 powerline 键仍在。以上设备项在 W4-E3/W6-A 补证前保持 UNKNOWN。
