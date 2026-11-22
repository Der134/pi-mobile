# DS4-after-lead16 交付报告：六包主功能与配置消费者核验（FINAL16 组合）

> **FACT leader补注**：原P2/P4/P7/P8启动dist/cli.js，属于未打包入口；leader以原断言改用App实际dist/bundle/cli.js独立复跑，结果另归lead/ds4-after-lead16-review-2026-11-06/。不能把两种入口混称。注册表与format策略的实施决定以该复审SCHEMA-DECISION.md为准；显式formats是现有API策略，不直接判为产品缺陷。


> worker：DS4（DeepSeek worker）｜时间：2026-11-06（Asia/Singapore）｜交付目录：docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/
> **FACT 模型与工具记录**：本会话运行标识为 deepseek-v4.1-flash（DSH harness），思考开启；入口是否暴露推理档位无法从壳内确认，故档位记 **UNKNOWN**，不虚构 high。可用工具：run_code（Node 24.21 + 子进程）、pwsh、read/write/edit、git、python 3.14、flutter/dart（F:/flutter-sdk）。设备类 CU 工具虽在壳内声明，但按本轮规则 **零设备调用**。
> **FACT 共享边界**：根仓 HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9（status 2275 行）、pipocket HEAD 7182ed947b97aba909dd39858d0ac0455b53262f（status 53 行）；开工与收尾相同，DS4 未写入两仓（checks/REPO-STATUS.json）。
> **FACT 独占 TEMP**：C:/Users/12648/AppData/Local/Temp/ds4a16-20261106-7f3a9c（实际工作根；另有同轮早期根 pi-ds4-20261106-0250-7f3a 因文件缺失事件（原因未归属）弃用）。

## 0. 一句话结论

**FACT**：在 FINAL16 唯一源码输入（candidate-source.zip，7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659，622 文件；pi.tgz 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505、npm.tgz cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866、manifest 16/1.5.0）上，本轮完成并实测：
- npm 真 CLI 11.19.0 + 嵌套六包扩展的**双闭包**（2406 CLI 成员 / 14879 扩展成员 / 17286 总成员；六包精确版本；powerline 最终 index.ts = ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973，同时含 RPC 出口与共同 writer 锁）；
- 六包逐包真实加载/注册归因（新增 24 工具/42 命令，全量 34/44；明确注册≠功能通过）与 FEATURES.json 分层；
- powerline 真实引擎矩阵 21/21：状态组件 model/context/cost/cwd/git、独立 queue key、5 次真实弹层、editorText 两条、队列 sent、取消仍 queued、切会话/重启清理、禁用不复活、偏好保留；原版 index（17a0223e）红例 exit 1/0 弹层；
- 配置写者回源：settings/auth/mcp 继承 DS1 共同锁，mcp.json 真实跨进程交错 5 轮双侧存活、无锁对照丢更新；models.json / engine_args.json 回源证明为单写者，**未加锁、未另造 writer**；
- C4 44 路径 44/44 解析且 14 文档行一致；accepted 组件测试 + 自产假 provider/model 字段的保存/清除/选择→落盘→重开消费（含磁盘等值断言）与真实 powerline 帧→App ExtUiBridge 解析测试全绿；
- web-access 真实三工具（受控本地 + 无凭证公网 IANA）+ /curator//websearch 边界；rpiv-ask 三类真实调用 + 四类协议弹层（并发/timeout）；rpiv-todo 四项 CRUD；
- schema 九反例逐原编号映射、asset16 pi-schema 50 文件与 fixed 后像逐字节一致（继承 4213 包级证据）、真实消费者（pi-ai validateToolArguments）**无 registry 通道**的证据：vocabulary 案例红、最小接口 shim 后绿；交付精确接口缺口与最小方案；
- DS6 设备步骤与 DS5 窄增量/按包回归清单。

**FACT 边界**：本候选仍不是发布通过版。六包设备层、真实付费供应商/OAuth、lens 真实 13 工具与 Android 原生闭包、subagents 真实异步终态均 **UNKNOWN**（分别归 DS6/DS2/DS3）。schema 九项也不得扩大为“全部 JSON Schema 规范通过”。

## 1. 输入完整性与环境事件

**FACT**：candidate-source.zip 大小 427334154、SHA256 = 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659，testzip 无坏成员，622 成员（无绝对路径/越界/链接），解包 622 文件 546271380 B。内部资产：pi.tgz 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505（15063211 B）、npm.tgz cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866（51181628 B）、engine_manifest.json 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2，解析 assetVersion 16 / piVersion 1.5.0。依据：checks/extract-verify.log、inner-assets.json、INPUTS.json。

**FACT｜环境事件（不隐瞒）**：第一次解包树在 02:39–02:48 本地之间发生文件缺失（原因未归属）：runtime/pi（6422 文件）与 npm 树大部分消失，src（622）与 tools 仍在；无进程/删除事件可归因（FINAL16 已记录同类 TEMP-ATTRIBUTION 现象）。DS4 记录 checks/ENV-TEMP-INCIDENT.json，未归咎其他 worker/App，改用独立根 C:/Users/12648/AppData/Local/Temp/ds4a16-20261106-7f3a9c 重建并以该树完成全部证据；本交付不依赖丢失树。

## 2. 步骤1：npm.tgz 双闭包与 powerline 身份（checks/P1-npm-double-closure.json，18/18）

**FACT（CLI 闭包）**：npm CLI package.json version=11.19.0；真实运行 node npm/bin/npm-cli.js --version → 11.19.0、exit 0；bin/npm-cli.js、bin/npx-cli.js、lib/cli.js、index.js、node_modules 齐备；bundleDependencies 全部存在；CLI 树未混入六包（0 处）。
**FACT（扩展闭包）**：npm/pipocket-extensions/node_modules 下六包精确版本 = pi-web-access 0.46.0、rpiv-ask 2.15.0、rpiv-todo 2.15.0、pi-lens 4.4.8、pi-powerline-footer 0.22.0、pi-subagents 0.84.0；六包声明 dependencies 全部可解析（缺 0）；缺的 optional 仅 @ast-grep 的 win32/darwin/linux 平台包（无 android 平台包，lens Android 仍 UNKNOWN）；peer 为宿主 pi 提供，由真实引擎加载路径验证。
**FACT（成员）**：npm.tgz = 17286 成员（CLI 子树 2406 + 根目录项、扩展子树 14879），与 NPM-V2-REPACK.json 预期一致；无链接成员。
**FACT（powerline 身份）**：最终 index.ts = ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973（141298 B）；原版 0.22.0 = 17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd（136105 B）；C4 单补丁后像 = 006a9b6d…（138184 B）；最终 vs C4 后像 diffstat = 94 insertions/18 deletions，内容为 DS1 共同 writer 锁（withSettingsLock/acquireSettingsLockSync/stale 10000/拒绝无锁移动端写）。判据通过：**未退回**未加共同锁或未加 RPC 出口的原版。

## 3. 步骤2：FEATURES.json（六包分层）

**FACT**：FEATURES.json 六包齐备，字段 = 版本/入口/入口哈希/pi manifest/coreOperations/layer1 加载/layer2 注册/layer3 真实调用/layer4 RPC 帧/layer5 App 可见/layer6 Android/layer7 物理设备/gaps。第 7 个 magpie 实例明确不扩入、不加载、不计数。
**FACT**：注册数 = 新增 24 工具/42 命令（全量 34/44，逐包 5/4、1/0、1/1、13/9、0/9、4/19）。文件内明确写注册不是功能通过；功能状态逐包分层记录（web-access/ask/todo/powerline 有真实调用；lens/subagents 真实调用归 DS2/DS3，记 UNKNOWN）。

## 4. 步骤3：powerline 真实引擎矩阵（checks/P4-powerline-matrix.json，21/21）

**FACT（绿例，exit 0）**：
- queue-stash：5 个真实 select 弹层；set_editor_text 依序 = probe-C4-queued-text、probe-C4-stashed-text；队列落盘 sent；powerline-queue-preview 与 powerline-status 是不同 widgetKey，队列内容含真实队列文本。
- state：powerline-status 四行 = model w1faux/w1-model · thinking off；context 1356/128000 · cost $0 · subagents $0；cwd <隔离 cwd>；git probe-C4 staged=0 unstaged=0 untracked=1。字段来源是扩展自身 buildSegmentContext，**不是** App 自带统计（App get_session_stats/get_state 只作旁证）。
- 取消：取消后队列仍 queued；new_session 后同 key 无 select、notify No queued items、按 key 清除；重启后无旧会话条目泄漏。
- 禁用：/powerline 禁用后 /queue 不得再发非空 widget（leaked=0）。
- widgets-off：editorPerf.options.widgets=false 时非空 widget=0（独立门禁）。
- 偏好：powerline.welcome=false、workingVibes.enabled=false 原样保留。
- 协议边界：footer/header/editor-component/custom 四类工厂面在所有场景 0 帧（不能把终端内容说成 App 没显示）。
**FACT（红例，同一引擎只把 index.ts 换成原版）**：queue-stash-before 0 弹层/0 editorText/exit 1；state-before exit 1。证明绿例来自后像字节，不是 App 或宿主脚本自造。
**FACT（真实消费者）**：App 侧 extension_ui.dart（SetWidgetRequest/SetEditorTextRequest、widgetKey 隔离、takeEditorText 一次性消费）与 ui/engine_page.dart（bridge.statusText/widgets 按 key 渲染、stripAnsi）为实际消费者；chat_page.dart:287/295/329 消费 editorText。P5d 的 ds4_extension_ui_frames_test.dart 把本轮真实 raw 帧喂给 ExtUiBridge，断言 status/queue/editor/pending select/按 key 清除与回执构造全部成立。

## 5. 步骤4：models / engine_args / mcp 写者与消费者（checks/P9-config-writers.json，6/6）

**FACT（逐文件回源，不是“文件名像配置”就加锁）**：
- settings.json：三写者（App SettingsManager→EngineService.settingsTransaction→Node helper proper-lockfile；pi FileSettingsStorage.withLock；powerline writePowerlineSetting）——跨进程合同存在，**继承 DS1 共同锁**，未另造 writer。
- auth.json：App 凭证写（同 helper，auth 用 stale 30000）与 pi auth-storage（lockSync/async stale 30s）——继承共同锁。
- mcp.json：App _updateMcpText（transaction→helper，stale 10000）与 pi editMcpServers（lockSync path realpath:false stale:10000）——继承共同锁；本轮真实交错：5 轮 App helper 与引擎 addMcpServerConfig 并发，**每轮双方键都存活**（最终 11 键）、无锁残留；无锁对照两进程读-改-写出现丢更新（2 键）→ 证明竞争真实且锁是区分项。
- models.json：App 唯一写者（_updateModels，无 transaction，ConfigStore 进程内队列+原子写）；引擎 model-config.js 只读（无 writeFileSync）——**本轮审查路径未发现对同一 models.json 的第二写者，未增加锁**（不涵盖任意自定义扩展或外部编辑器）。
- engine_args.json：App 私有唯一写者；引擎 dist 对 engine_args 引用数 = 0——**不加锁**。
**FACT**：本轮无产品改动；无需改共同写入口，因此未提交 DS1 接口请求（若未来引擎/扩展出现 models 写入，需先交 DS1 接口）。

## 6. 步骤5：C4 44 路径与自产假 provider/model 往返（P5b/P5c/P5d/P6）

**FACT（44 路径）**：官方 models.schema.json c9ed2141… 与生成文档 1eb60b0f… 哈希一致；44/44 指针在真实 schema 上解析成功且类别与冻结分类一致（1 元/21 容器/4 ref/18 标量），行序与 C1-R5/C4-R1/C4-R2 相同；14 处 exact-row 文档行逐行回源一致；App 消费者行在新源码上重新取到（providers_page/chat_page/model_picker）。FIELDS-44.json 保留原编号/owner/分类，未加行。
**FACT（accepted 组件测试）**：pub get --offline --enforce-lockfile exit 0 且 lock 字节不变；dart analyze exit 0 且 No issues found（64.5 s）；provider save/clear + model picker 两文件测试 exit 0、All tests passed（18.7 s）；fixture 使用 passthroughSettingsTransaction（真实 ConfigStore 读改写+原子写），未使用 skip，未改回 skip。
**FACT（自产假字段）**：用自产 models.seed（provider=openai 但 baseUrl/models/modelOverrides 与 sentinel 均为 DS4 自产值）跑保存/清除：save 后磁盘 models.json baseUrl=http://127.0.0.1:9/ds4-produced-url，clear 后该键消失，sentinel/模型/override 保留；重开页面卡片显示/不显示“Base URL 已覆盖”。自产 fake RPC transport（ds4prov/ds4-base-model）选择 ds4-target-model 后 settings.json defaultProvider=ds4prov/defaultModel=ds4-target-model、commands.jsonl 有 set_model；重开聊天页消费到 ds4prov · ds4-target-model。P5c 9/9 磁盘读回检查通过。
**FACT**：新测试文件仅应用于 TEMP 源码副本，共享源码未动；以证据文件交付，见 CHANGED_FILES.json。

## 7. 步骤6：web-access / ask / todo（P7、P8）

**FACT（web-access，P7 14/14）**：受控本地 127.0.0.1 server：fetch_content 得 222 字符正文含 DS4-LOCAL-731；web_search(searxng) 1 个来源；source_check 1 源/≥1 段、状态 unclear(0.30)（不写成已证实）。无凭证公网：fetch_content iana.org 成功（3200 字符/154 行/标题 IANA）。失败保留：web_search(openai) 无凭证 → isError、0 successfulQueries。
**FACT（/curator 与 /websearch）**：/curator off 只写隔离 web-search.json workflow=none，未写浏览器降级键；/websearch 返回成功并 notify Opening web search curator…，本场景未额外触发模型轮次；但固定包源码在 curator 返回后会 sendMessage(triggerTurn:true, deliverAs:followUp) ⇒ 不能把 /websearch 说成纯本地零模型费用。
**FACT（web-activity）**：两轮真实运行均 0 个 web-activity setWidget 帧；源码 gate 在 TUI 快捷键。当前资产16的 engine_page.dart:927 已明确“RPC 默认不发送活动组件，检索结果见工具卡”；DS4A16-4 为旧判断，应按现有源码撤销提示错误，不新增 RPC 功能。
**FACT（ask）**：rpiv-ask 2.15.0 三次真实调用：select→Alpha；multiSelect 在 RPC 退化 input→1,3→含 One/Three；select 取消→declined/cancel。协议层四类弹层（自有 fixture、真实引擎）：select/confirm/input/editor 值分别 Beta/True/ds4-input/edited-ds4；并发两弹层均完成；select(timeout:600) 帧带 timeout=600，宿主不答约 600ms 后 resolve undefined。包级只产 select/input，confirm/editor 是宿主协议，不冒充包功能。
**FACT（todo）**：create→Created #1；list 含 DS4 probe task；update→completed；delete→删除；/todos→No todos yet；entry_appended customType=rpiv-todo-state ×3；overlay 只有 clear 帧（与固定包工厂语义一致）。
**FACT（边界）**：subagents 前后台/取消/终态归 DS3/DS6，lens 13 工具归 DS2/DS6；本轮只交注册与消费者约束，不拿 guide 顶主功能。

## 8. 步骤7：schema 九反例与注册表可达性（checks/P10-schema-registry.json，7/7）

**FACT（继承与映射）**：asset16 pi-schema 包 50 个文件逐字节等于 lead/schema-nine-fix runtime-package-changes.json 的 after（changed 9 路径：coerce/compiler/content/explain/policies/resolver/formats/index + README + pipocket-patch.json）；因此 4213 包级套件（failures=[]，watched 九项 expected=actual）按字节继承。九行 originalId/原文/expected 原样保留，逐行给出 packageEvidence/relatedAdaptedCliCase/externalRegistryRequired/currentCliCoverage。
**FACT（两种范围）**：本轮/既有 CLI 11 项是改编工具用例，不是原九项重放；不得用 11/11 宣称九项在动态消费者通过。
**FACT（注册表可达性调查）**：pi-schema compile(schema,{schemas}) 确实支持按 URI 注册文档/meta-schema（README:93-94、resolver.js:28、policies.js:32）；但真实消费者只有 pi-ai/dist/utils/validation.js:12 一处 compile，参数仅 {formats, coerce, unresolvedRefs:'reject'}，validateToolArguments(tool,toolCall) 无 registry 参数；唯一调用点在 pi-agent-core agent-loop.js:498；动态 MCP 工具在 extensions/mcp/tools.js:249 把 inputSchema 映射为 parameters、:250 另建 outputSchema（供 codemode 输出形状，不参与 compile 注册表）；pi-ai/agent-core/mcp dist 对 'schemas:' 选项匹配 0。
**FACT/INFERENCE（真实三项）**：用官方公开用例文件（已 vendored 并记 URL/哈希）构造消费者形状：vocabulary 案例在现有消费者下**红**（期望 valid，实际报 ≥10 断言失败）；两个 format-assertion 案例**结果碰巧绿**，但机制是 pi-ai 无条件传 formats（默认 dialect 下 format 本应是 annotation-only）——这不是 meta 注册表可达，且暴露一个语义偏差（DS4A16-3）。用最小接口 shim（仅把 schemas 传入 compile）后三项全绿 → 证明缺口恰在“注册表无法到达消费者”。
**FACT（最小方案，交 leader；本轮不改产品）**：推荐给 ToolDefinition 增加可选 schemas 注册表并让 validateToolArguments 读取后传入 compile（缓存需按 registry 身份或旁路）；备选模块级 registerSchemaDocuments。边界：现有pi的MCP转换未传外部元schema文档；本轮未验证文档传入约定，不能断言整个协议无法承载元信息。扩展注册工具的新接口仍须实际贯通验证。

## 9. 步骤8：交接

**FACT**：DS6-DEVICE-STEPS.md 给六包逐包设备步骤与断言（资产哈希读回、powerline 五类场景、web-activity 不应期待、ask/todo provider 条件、44 两行设备复测、跨进程设置写复读、清理与隐私门）。DS5-NARROW-INCREMENT.md 给“只基于 16”的窄增量：无产品补丁、必须保持的 pi/npm/powerline 哈希、按包回归清单与重打后强制复跑。

## 10. 门禁汇总

| 门禁 | 结果 | 证据 |
|---|---|---|
| 输入哈希/解包 | **FACT**：全部匹配，622 文件、testzip 通过、无危险成员 | extract-verify.log、INPUTS.json |
| npm 双闭包 | **FACT**：18/18；CLI 11.19.0 可运行、成员 2406/14879/17286、六包版本与闭包通过、powerline ffb03250 | P1-npm-double-closure.json |
| 六包加载 | **FACT**：15/15；8 次运行 exit 0/stderr 空；新增 24/42，全量 34/44 | P2-six-load.json |
| powerline 矩阵 | **FACT**：21/21；绿例 5 次 exit 0，红例 2 次 exit 1 | P4-powerline-matrix.json、P4-run-exits.json、checks/raw/ |
| App 门禁 | **FACT**：pub get exit 0/lock 不变、analyze No issues、accepted 组件测试全绿 | P5b-gates.json、P5b-*.txt |
| 自产往返/帧解析 | **FACT**：exit 0、All tests passed（4 项）；磁盘读回 9/9 | P5d-produced-tests.json、P5c-disk-readback.json |
| C4 44 路径 | **FACT**：7/7；44/44 指针、14 文档行 | P6-fields44-verification.json、FIELDS-44.json |
| web-access | **FACT**：14/14 | P7-web-access.json |
| ask/todo/四类弹层 | **FACT**：21/21 | P8-ask-todo-dialogs.json |
| 配置写者 | **FACT**：6/6；5 轮交错双侧存活、无锁对照丢更新 | P9-config-writers.json |
| schema | **FACT**：7/7；50 文件继承、vocabulary 红、shim 绿、registry 不可达 | P10-schema-registry.json |

## 11. 失败保留 / UNKNOWN（不得写成通过）

**FACT（失败保留）**：① web_search(openai) 无凭证 isError 原样保留；② web-activity 0 帧原样记录；③ powerline 原版红例 exit 1 保留；④ P10 vocabulary 消费者红例保留；⑤ 初始 TEMP 树发生文件缺失（原因未归属）事件保留（ENV-TEMP-INCIDENT.json）；⑥ 早期一次 P4 首跑在文件缺失后缺 jiti 报 MODULE_NOT_FOUND，未掩盖，重建后全绿。

**UNKNOWN**：六包物理设备层（DS6）；真实付费搜索供应商与 OAuth（用户授权）；pi-lens 真实 13 工具/Android 原生闭包（DS2/DS6）；pi-subagents 真实异步终态与父界面（DS3/DS6）；真实长会话下 powerline context/cost 数值一致性；schema 外部 meta 注册表的产品级最小接口是否被 leader 接受；本会话实际推理档位（壳未暴露）。
**FACT（范围保持）**：134 行 coverage 原编号/owner/数量未改、未自行改 C1 封表状态（本轮只交逐行证据补丁材料）；文档第二期（本地文字/图片预览、用户明确进模型、手机/平板）保留，未被一期删除或改成只读。

## 12. 清理与交付

**FACT**：交付清单 = REPORT.md、INPUTS.json、CHANGED_FILES.json、OPERATIONS.jsonl、OPEN-ITEMS.json、FEATURES.json、FIELDS-44.json、DS6-DEVICE-STEPS.md、DS5-NARROW-INCREMENT.md、SHA256.json（不含自身）、checks/（脚本、结果 JSON、原始日志/stdout/stderr、fixtures、schema-registry 参考）、after-images/（powerline 最终字节副本与说明）。产品补丁：**无**（明确不造）。
**FACT**：设备操作 0；真实计费 0；未读用户 auth.json；未改 IME/系统无障碍设置；未卸载/覆盖正式包；未提交/发布。
**FACT**：自有 TEMP 根在交付物耐久化并 SHA 双读后按原生方法清理并复读不存在（见 checks/CLEANUP.json）；清理只针对本机系统 TEMP 下自己创建的两个绝对路径。

## 13. 复盘（给 leader 的可复用教训）

- **教训1**：同一台机上 TEMP 展开树可能在数分钟内发生文件缺失（原因未归属）（FINAL16 已见同类）。对策：先记录剩余子集/时间戳，再换独立根重建，并让所有证据指向耐久交付或可复算哈希；不要把“刚解包成功”当稳定前提。
- **教训2**：注册 ≠ 功能；本轮把 24/42 明确降级为注册层，功能层逐包逐证据填。
- **教训3**：schema 的“包级套件通过”和“真实消费者通过”是两种范围；这次进一步发现 format 两例的消费者结果相符是“无条件 formats”偶然所致，不是注册表可达——报告时必须区分结果与机制。
- **教训4**：写者判断必须回源到“谁写、谁读、是否跨进程”，本轮 models/engine_args 因此明确不加锁，避免“文件名像配置就加锁”。
- **教训5**：Flutter 组件测试的“重开消费”要选真实消费者：供应商卡片的覆盖标记是消费者，表单初始值不是（表单每次空白），断言要落在真实读取路径上。
