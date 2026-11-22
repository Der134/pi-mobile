# DS4 交付报告：六包剩余主功能与 C4 配置消费者

> worker：DeepSeek DS4｜日期：2026-11-05（Asia/Singapore）｜交付目录：`docs/pi-1.5-handoff/deepseek-workers/DS4/`
> 独占 TEMP 根：`C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923`
> 共享仓只读：`F:/workspace/pi-mobile`（根 HEAD 69ec483…）、`pipocket`（HEAD 7182ed9…）——收尾复核两仓状态行数与本轮开工一致，**未写入**。
> 纪律：本报告每条实质结论标 **FACT / INFERENCE / ASSUMPTION / UNKNOWN**；设备层全部 UNKNOWN（DS4 零设备操作）。

## 0. 一句话结论

**FACT**：在固定 pi 1.5.0 资产（W3 `pi.tgz`，SHA 65fb4a06…）与固定六包 npm 树（C3 `fixed-npm.tgz`，SHA 44fdbe62…）上，
六包全部加载；宿主合计注册34 tools / 44 commands，其中内建基线10 / 2，六包新增24 tools / 42 commands（逐包差集归因）；powerline 0.22.0 的 RPC 后像经真实引擎红→绿（未打补丁：0 弹层/0 editorText/无状态组件，exit 1；
打完：5 弹层/2 editorText/queue sent/状态组件四行字段，exit 0）；web-access 三工具真实结果 + 一个无凭证公网站点；
ask/todo 真实往返与四类 RPC 弹层（select/confirm/input/editor，含并发与 timeout）。
**同时发现两处「静态文案与实际 RPC 能力不一致」**（web-activity 组件从不发出；subagents 前缀帧 App 不解析）——已列 OPEN-ITEMS 交 leader，不自行改产品。
**设备层、真实付费供应商、lens Android 原生闭包仍是 UNKNOWN，分别归 DS6/用户授权/DS2。**

## 1. 开工归属与输入

**FACT**：`verify-dispatch.py` 只读复核通过：`{"dispatch":"PASS","primaryInputs":49,"promptCount":8,"deliveryFiles":16,"doubleReadHashCheck":true,"manifestSha256":"7f276630…"}`。
**FACT**：DS4 任务输入 12 项逐文件 SHA 与预期一致（`checks/P1-inputs-and-baseline.json`，allMatch=true），
含 baseline `candidate-source.zip` 9cba3213…、powerline patch 52fc1d0c…、原 index 17a0223e…、后像 006a9b6d…、
C4-R2 三补丁、W1 报告 7e8eda7e…、W3 pi.tgz 65fb4a06…。
**FACT**：baseline 解包 600 文件；与 C4-R2 最终 602 文件清单比对 = 4 改（3 产品 + 1 既有测试）、2 增（2 个 runtime 测试）、0 多 0 少，与 `SOURCE-MANIFEST.json` 逐字节一致。
**FACT**：zip 路径安全（无绝对路径/..）、`testzip()` 通过。
**FACT（基线身份）**：600 文件源内含 `app/assets/engine/engine_manifest.json` = `{"assetVersion": 13, "piVersion": "1.5.0"}`；
`pi.tgz` SHA = 65fb4a06…（与 W3 candidate 输入相同）、`npm.tgz` SHA = d596315b…、`app/pubspec.yaml` = `1.4.4+253`。
DS4 的真实引擎测试因此**就是**该 pi 1.5.0 资产（W3 tgz 解包后 `dist/cli.js`），测试与源码同源。
**FACT**：Powerline 补丁在固定 0.22.0 上 `git -c core.autocrlf=false apply --check` exit 0、apply exit 0，后像 SHA = `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51`，与 C4-R1 交付后像**逐字节相同**。

## 2. 步骤1：FEATURES.json（六包五层状态）

**FACT**：`FEATURES.json` 六包条目齐备，字段 = package / coreOperations / layer1_load / layer2_registration /
layer3_realCall / layer4_rpcFrames / layer5_appVisible / layer6_device / gaps / evidence（含证据文件 SHA）。
**FACT**：逐包单独加载（无扩展 baseline 差集法）得到精确归因：
web-access 5 tools + 4 commands；ask 1 tool；todo 1 tool + 1 command；lens 13 tools + 9 commands；
powerline 0 tools + 9 commands；subagents 4 tools + 19 commands。六包同时加载时宿主合计34 tools / 44 commands，扣除内建10 / 2后六包新增24 tools / 42 commands，
且单包并集 == 全量集合（无串包、无丢失未知工具）。全部 8 次运行 exit 0、stderr 空。
**FACT**：第 7 实例 `magpie.ts` 不加载、不测量、不计入（见 `FEATURES.json.notIncluded`）。

## 3. 步骤2–3：powerline RPC 后像与真实引擎矩阵

**FACT（因果）**：同一脚本、同一引擎、只差 index.ts 字节：
- 原 0.22.0：`/queue`+`/stash-history` → 0 个选择弹层、0 个 editorText、队列保持 queued，状态组件无帧，node exit **1**；
- 后像：5 个真实选择往返、editorText = `["probe-C4-queued-text","probe-C4-stashed-text"]`、队列落盘 **sent**，exit **0**。
**FACT（状态组件字段）**：真实 `pi 1.5.0` + faux 模型下 `powerline-status` 四行：
`model w1faux/w1-model · thinking off`、`context 1355/128000 · cost $0 · subagents $0`、`cwd <隔离cwd>`、
`git probe-C4 staged=0 unstaged=0 untracked=1` —— 来自包自身 `buildSegmentContext`，不是 App 统计冒充。
**FACT（队列独立 key）**：`powerline-queue-preview` 携带真实活动队列文本；与 `powerline-status` 不同 key。
**FACT（取消/切会话/重启/清除）**：弹层取消后队列仍 queued；`new_session` 后同 key 无 select、notify "No queued items"、
按 key 清除；重启后无旧会话条目泄漏。
**FACT（禁用门禁）**：`/powerline` 禁用后打开 `/queue`，非空 widget = 0；`editorPerf.options.widgets=false` 时非空 widget = 0（两条独立门禁）。
**FACT（偏好保留）**：隔离 agent 的 `powerline.welcome=false`、`powerline.workingVibes.enabled=false` 在全部场景后原样保留。
**FACT（协议边界）**：全部场景中 `setFooter/setHeader/setEditorComponent/custom` 帧计数 = 0；
**不能**把 footer/header/editor 的终端内容说成"App 检测到但没显示"——它们从未发出。
**FACT（20/20 检查）**：`checks/P4-powerline-matrix.json` pass=true，failedChecks=[]；`P4-run-exits.json` 记录 7 次真实进程退出码（5×0、2×1 红例）。

## 4. 步骤4：App 副本重放（三产品 + 三测试）

**FACT**：从固定 600 文件 baseline 自建副本（自有 TEMP），依次 `check`→`apply` `aggregate-product.patch` 与 `aggregate-tests.patch`，
最终 602 文件与 `C4-R2/hint-fix/SOURCE-MANIFEST.json` **逐文件 SHA 全等**（missing/extra/mismatch 全 0）。
**FACT**：`pub get --offline --enforce-lockfile` exit 0 且 `pubspec.lock` 字节不变（2.9 s）；
`dart analyze` exit 0 且 stdout 含 `No issues found!`（4.2 s）；
三例真实组件测试 exit 0 且 `All tests passed!`（13.1 s）：
- `provider_form_lifecycle_test.dart` 两例（保存/清除）断言真实 `ProviderCatalogPage` + 真实 `SettingsManager` 写盘 `models.json` 与期望字节全等、无异常；
- `model_picker_lifecycle_test.dart` 断言真实 `ChatPage` 列表显示 override 名与自定义模型、选择后 `set_model` 帧 + `settings.json`
的 `defaultProvider/defaultModel` 实际写回。
**INFERENCE**：控制器释放仍发生在实际 `ModalRoute.completed` 之后，写入仍走 `SettingsManager`（补丁未改写入路径）；
两条红例（生命周期）在本轮未复现，是因为修复已在后像里——红例原始证据沿用 C4-R2 归档，不重造。
**FACT**：本轮未新增 App 产品补丁；交付的是"冻结待审核候选后像 + 重放证据"。

## 5. 步骤5：44 路径与两行消费者

**FACT**：官方 schema（c9ed2141…）与生成文档（1eb60b0f…）SHA 与冻结值一致；44 行指针在**真实 schema 上逐条解析**，
44/44 解析成功且类别（1 元字段 / 21 容器 / 4 ref / 18 标量）与原分类一致；行序与 C1-R5、C4-R1、C4-R2 完全相同。
**FACT**：14 处 exact-row 文档行逐行回源比对一致（行号 + 原文）。
**FACT**：App 消费者链在**重建的 602 源码**上重新取行：供应商表单 `SettingsManager.saveProviderCredential` 与
`sheetRoute.completed`；`chat_page.dart` 模型列表读取；`model_picker.dart` 搜索字段。
**FACT**：行 2/3/4 追加 `indirectConfigConsumer`（引擎读 models 配置 → registry → RPC → App 列表显示），
且明确 `schemaVersionConsumed=null`、`generatedReferenceVersionConsumed=null`——App 未加载 schema/生成文档做提示。
**FACT（落盘→重开读取）**：组件测试留下的真实磁盘状态单独取证（`checks/P5c-disk-readback.json`，9/9）：
保存后 `models.json` 的 `baseUrl=http://127.0.0.1:1/c4-r2-ui` 存在；清除后该键消失；
两次都保留 `$schema`、sentinel、`models[probe-c4-r2-model]`、`modelOverrides.gpt-4o-mini`；
模型选择器另写 `settings.json` 的 `defaultProvider=openai` / `defaultModel=probe-c4-r2-model`。
模型选择器测试本身以一份完整 `models.seed.json` 作为**新开页面**的输入，构成"落盘 → 重开读取"两侧证据。
**FACT**：`FIELDS-44.json` 保留原编号/owner/分类，未加行、未把"没有 44 个直接 description"判成 44 个缺陷。
**UNKNOWN**：外部语言服务 71 位置证据为继承，DS4 未重跑；GUI 悬浮像素仍未测。

## 6. 步骤6：web-access 真实调用

**FACT（受控本地）**：本地 `127.0.0.1` 受控 server（SearXNG 形态）：
`fetch_content` 得 222 字符正文（marker DS4-LOCAL-731）；`web_search(searxng)` 得 1 个来源；
`source_check` 得 1 源/≥1 段，状态 **unclear（0.30）** —— 不写成"主张已证实"。
**FACT（无凭证公网）**：`fetch_content https://www.iana.org/domains/reserved` 成功：3200 字符/154 行/标题 “IANA-managed Reserved Domains”。
**FACT（失败路径）**：`web_search(provider=openai)` 无凭证 → isError，0 successfulQueries；保留为失败，不冒充通过。
**FACT（/curator vs /websearch）**：`/curator off` 只把隔离 `web-search.json` 的 `workflow` 写为 `none`，未写任何浏览器降级键；
`/websearch` 返回 handled 并发出 notify “Opening web search curator...”，本场景**未**产生额外模型轮次；
但固定包源码里 curator 返回结果后会 `pi.sendMessage({...},{triggerTurn:true,deliverAs:'followUp'})` ⇒ **不能**把 /websearch 标成"纯本地零模型费用"。
**FACT（重要缺口）**：5 次工具调用 + curator 流程中，`setWidget widgetKey=web-activity` 帧 **0 个**。
源码：`widgetVisible=false` 初始化，`updateWidget()` 只在 TUI 快捷键 `registerShortcut(activityKey)` 切换后调用；RPC 无快捷键通道。
⇒ `engine_page.dart:911` 的静态文案与实际 RPC 能力不一致（DS4-O1）。
**FACT**：`checks/P7-web-access.json` 12/12 检查通过（包括"noWebActivityFrameEmitted"这一条事实断言）。

## 7. 步骤7：ask 四类弹层与 todo 真操作

**FACT（rpiv-ask 2.15.0）**：`ask_user_question` 三次真实调用：① select 题（响应选项行 → 工具结果含 Alpha）；
② multiSelect 题退化为 input（输入 `1,3` → 工具结果含 One/Three）；③ select 取消（cancelled → 问卷取消结果）。
**FACT（四类弹层协议）**：用自有 fixture 扩展（明确非产品）在真实引擎上验证 select/confirm/input/editor 四类
`extension_ui_request` 与 `extension_ui_response` 关联：值分别回 True/Beta/ds4-input/edited-ds4；
并发两个弹层（select+confirm）同时到达宿主且都完成；`select(...,{timeout:600})` 帧携带 `timeout:600`，
宿主不答时引擎 ~600ms 后 resolve undefined（记录 elapsedMs）。
**INFERENCE**：ask 包自身 RPC 路径只用 select/input（源码 `rpc-fallback.ts:88-98`），confirm/editor 由宿主协议提供，
不是 ask 缺功能；因此"四类"分两层记录：包级 2 类、协议级 4 类。
**FACT（rpiv-todo 2.15.0）**：create → “Created #1”；list → 含 DS4 probe task；update → completed；delete → 删除；
`/todos` → “No todos yet”；状态入口 `entry_appended customType=rpiv-todo-state` ×3（create/update/delete）。
overlay 只有 clear 帧（2 个，无 widgetLines）——与固定包工厂语义一致。
**边界**：subagents 前后台/取消/状态归 C3/DS6；lens 13 工具真实使用归 DS2/DS6；DS4 只交注册与夹具。

## 8. 步骤8：DS6 设备交接

**FACT**：`DS6-DEVICE-STEPS.md` 给出六包逐包步骤与断言（前台包名/截图实际尺寸/每次点击重 dump/开关枚举复读/收尾清 probe 配置），
含 powerline 后像 SHA 读回、web-activity"不应期待"、todo overlay"不应期待"、44 两行消费者设备复测、跨包回归。
**FACT**：DS4 零 adb 调用（OPERATIONS 无设备命令）。

## 9. 步骤9：门禁

| 门禁 | 结果 | 证据 |
|---|---|---|
| `dart analyze`（重建 602 源） | **FACT**：exit 0，stdout 含 `No issues found!` | `checks/P5b-gates.json`、`P5b-analyze.stdout.txt` |
| 三例 C4 定向真实组件测试 | **FACT**：exit 0，`All tests passed!`（13.1 s） | `P5b-widget-tests.*` |
| 完整逻辑套件 `tools/run-logic-tests.ps1` | **FACT**：干净重跑 exit 0，`逻辑测试：63/63 全部通过`，**819.8 s**（63 个文件全部跑完） | `checks/P5e-logic.json`、`P5e-logic.stdout.txt`（SHA c56d071b…）、`P5d-logic.json` |
| 真实引擎六包回归 | **FACT**：8 次隔离启动 exit 0 / stderr 空（单包×6 + baseline + 全量） | `checks/P2-six-load.json` |
| 真实包回归（web/ask/todo/powerline） | **FACT**：P4/P7/P8 全通过 | 见上 |

**FACT（逻辑套件的失败历史，不隐瞒）**：首跑用 PowerShell 管道 `powershell -File … 2>&1 | Out-File` 时，
`asset_bundle_test.dart` 与 `asset_transaction_test.dart` 两个文件被以 exit **-1** 杀死（日志 61/63，`checks/logic-first-run-61of63.txt`），
当时本机同时有 DS1/DS2/DS3 三个 worker 在跑同重量资产测试（单机 4 个 Dart VM 并发）。
**FACT**：两个文件单独重跑、以及按 C4-R2 同法（python → `powershell -File`，输出直接写普通文件、无管道阶段）的干净全量重跑均 **PASS**
（`asset_bundle_test: PASS`、`asset_transaction_test: PASS`、63/63）。
**INFERENCE**：-1 是并发资源压力下的进程被杀，不是被测源码缺陷；判据是同一字节源码在低并发时全绿，且失败发生在测试程序开始输出之前。
**UNKNOWN**：-1 的确切外部原因（系统/杀软/DSH 看门狗）未取证；该现象已记录为环境事实，不作为产品结论。

## 10. 步骤10：合并边界与 DS5 登记

**FACT**：`MERGE-BOUNDARIES.md` 明确：DS4 无新增 App 产品补丁；与 DS1（writer，仅改同后像写点）、DS3（chat_page，
必须保留 completed-wait）、DS2（EngineService/lens 不动）、DS5（重打 pi.tgz 必须用后像，不能只改 manifest）、DS6（设备）逐条规则。
**INFERENCE**：若 DS1 合并 writer 导致 powerline 后像字节变化，DS5 必须用新后像重打并重跑 P4 六场景+P5b 闸门。

## 11. 关键发现（供 leader 决策）

1. **DS4-O1（P2）**：web-activity widget 在 RPC 从不发出，但 App 静态文案说"按 widgetKey 显示"。
2. **DS4-O2（P3）**：pi-subagents 的 `PI_SUBAGENT_ASYNC_JSON:` 前缀帧无 App 解析；实际异步视图走文件系统。
3. **DS4-O3（P2）**：Android 无浏览器打开通道，/websearch curator 页面不可见（App 有降级提示，不静默）。
4. 两处文案问题都属"可独立复现、影响局部"的小 bug，按分工由 **leader** 决定修或不修；DS4 不自行改产品文案。

## 12. 交付清单与复跑

- `FEATURES.json`、`FIELDS-44.json`、`REPORT.md`、`PLAN.md`、`LEDGER.tsv`
- `DS6-DEVICE-STEPS.md`、`MERGE-BOUNDARIES.md`
- `INPUTS.json`（输入绑定）、`CHANGED_FILES.json`（双仓未动 + 交付清单）、`OPERATIONS.jsonl`、`OPEN-ITEMS.json`（11 项）、`SHA256.json`（自排除、路径排序、双读）
- `patches/`：powerline-rpc.patch、aggregate-product.patch、aggregate-tests.patch（均与冻结待审核输入哈希相同）
- `after-images/`：powerline 后像 + 602 源的 6 个变动/新增文件
- `checks/`：P0–P9 脚本与结果 JSON、P5b 原输出、`raw/` 11 份真实 RPC 转录 + 6 份结果 JSON、`logic-full.txt`
- `checks/fixtures/`：DS4 自建夹具（`six-probe.ts`、`ds4-dialog-probe.ts`）与改编自 C4-R1 `main-task` 的 RPC 复放脚本
  （`replay-*.mjs`、`w4-rpc.mjs`、`w1-faux.ts`）——改编点仅为 `W4_ROOT` 与入口路径；C4-R1 原件保持只读未改。
- 复跑：解包固定 baseline → 应用三个补丁 → 按 `checks/*.py` 设置自己的新 TEMP 根与绝对路径（脚本内无旧 TEMP 硬编码除本轮根），
  先 `pub get --offline --enforce-lockfile` 再 analyze/test/logic；真实引擎侧用 W3 pi.tgz + C3 fixed-npm.tgz，不重跑会改原交付的 prepare 脚本。

## 13. 未验证 / UNKNOWN（不得写成通过）

**UNKNOWN**：六包设备层（DS6）；Android 上 ast-grep/LSP 原生闭包与 13 工具逐个可用性（DS2）；subagents 前后台/取消 Android 语义（C3/DS6）；
真实付费搜索供应商与 OAuth（需用户授权）；外部语言服务 71 位置未复跑、GUI 悬浮像素未测；真实长会话下 powerline context/cost 数值一致性。
**FACT（外部服务边界）**：本轮没有任何真实计费调用、没有读取用户凭证、没有设备操作。
**FACT（环境并发，影响解释首跑失败）**：本轮执行期间本机同时存在 DS1/DS2/DS3 三个 worker 的 Dart/Flutter 进程（测得 4 个并发 Dart VM），
逻辑套件两个重量资产文件出现exit -1；后续同命令重跑记录63/63。终止者及确切原因仍UNKNOWN。
**INFERENCE**：并发资源竞争可能有关，但并发存在与重跑通过不能单独证明杀死原因（DS4-O11）。

## 14. 清理与残留

**FACT**：独占 TEMP 根 `C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923` 在交付物归档完成后按原生方式删除并复读不存在；
删除前先核对绝对路径确在系统 TEMP 内、且没有存活进程引用该根（`checks/P10-cleanup.json`、`P10-deleted-manifest.json`）。
首次删除遇到 Windows 只读位拒绝（`git` 的 pack 文件 `WinError 5`，非审批拒绝，记录在 `P10-cleanup.json.firstDeleteError`），
清只读位后重试成功；复读 `Test-Path` = false，交付物目录不受影响。删除结果：**已删除并复读不存在**（`checks/P10-cleanup.json` pass=true）。
