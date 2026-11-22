# DS3 执行报告：large / 取消 / 生命周期与诊断保真

**Worker**：DS3（DeepSeek 执行 worker；本会话按用户最新分工只做本 worker 职责，不派发其他 worker、不操作设备、不提交发布）。
**交付目录**：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3/`，工作副本在自有系统 TEMP（见 work-root.json）。
**开关记录**：显示名 deepseek-v4.1-flash，协议与上游认证版本未由本 worker 观测（**UNKNOWN**）；思考档位无法从执行环境确认，不声称已设 max（**UNKNOWN**）。按 README §三只记录可见事实，不把显示名当上游认证版本。

## 结论（先看这里）

- **FACT**：本 worker 未操作任何手机/平板；设备用例、诊断 APK、185.17 秒归因仍留在设备侧，交 DS6/DS5。
- **FACT**：在固定源码 `9cba3213…5da2c`（解包 600 文件、manifest 600/600 逐字节匹配）上，真实 Node CLI→EngineService→SessionManager→ChatReducer 大输入链路本地收尾：557 帧、6,734,499 字节、最大行 797,605 字节；三张工具卡各 114 字符（7 字符 FINAL + 107 字符官方 Image 注记）、各 1 图、`running=false`；工具 ID 在三层（stdout 帧号 / EngineService seq / Reducer 卡 ID）逐项相等。
- **FACT**：最终源码 `dart analyze` 文本 **No issues found!**（增量 4.4 s）；受影响 runtime 套件 **71/71 All tests passed**（49.3 s，含从归档设备 trace 复原的 8 个 abort 用例）；完整逻辑套件本环境 **61/63 文件通过**，2 个资产工具测试在慢速解包/回滚路径上失败（详见 §5.1，不归因产品、不改 expected）。
- **FACT**：**无产品补丁**。未找到可复现且归因可靠的产品缺陷，因此没有改截断参数、超时上限，也没有禁用图片/高亮/可见功能。唯一代码变更是新增一个渲染层测量测试（测试补丁单独交付）。
- **UNKNOWN**：原 185.17 秒 large 未完成在本地未复现，归因未定；本文只给可复核对照与设备判据，不给“猜测修复”。

## 1. 输入与时间线（步骤 1）

**FACT**：固定主输入 49 项由文档化入口复核：`python -X utf8 .../verify-dispatch.py` 输出 `{"dispatch":"PASS","primaryInputs":49,...}`，原输出存 `checks/DISPATCH-VERIFY.json`。任务本地输入的 64 位哈希见 `INPUTS.json`。

**FACT**：`TIMELINE.json` 分列原 C3 设备、leader 宿主、leader 手机、主/诊断包四组，来源均带文件与哈希：

| 列 | 关键事实 | 来源 |
|---|---|---|
| 原 C3 手机（185.17 s 轮） | serial6 large/followup=false，请求 470,665 B、响应 641,425 B、504 个 SSE 帧、含 tool_calls 与 DONE；serial7 large/followup=true，请求 1,261,307 B、响应 263 B、含期望终稿；followup 三个 tool id = c1-r2-6-A/B/C（与白名单一致）；接口页 0/15/29 的三卡运行文案 4.0/96.0/184.0 秒，均 `hasFinalLarge=false`；`large-observation.json` found=false、seenRunning=true、elapsedSeconds=185.17 | `lead/C3-R4-latest-review/large/original-summary.json`、`C3-R4/large-followup-tool-evidence.json`、`C3-R4/final-v2/phone-recovery-and-cases/large-observation.json` |
| leader 宿主 | Agent JSON.stringify 268,514,289 B ≠ 真实 RPC 投影 6,252,763 B ≠ 实际 CLI stdout 6,716,458 B（最大帧 791,850 B）；真实 pipeline 7,955 ms settled、557 帧、6,734,530 B、最大行 797,615 B | `lead/C3-R4-latest-review/large/{agent,rpc}-result.json`、`pipeline/PIPELINE-RESULT.json` |
| leader 手机（本轮） | serial1 large 641,425 B 响应、serial2 followup 263 B 带 c1-r2-1-A/B/C；取消序列见 partial-X-3 与失败终态；serial8 large 641,425 B、serial9 followup 263 B 带 9 个 tool id；`finish.jsonl` 只记 serial 1/2/3/9 | `lead/direct-fixes/phone/server/{requests,finish}.jsonl`、PHONE-REVIEW.md |
| 主包/诊断包 | 主 APK c4e7e968…88cc6（asset13）；共同源码 9cba3213…5da2c；诊断叶子补丁 7c1d0e4b…4ab，前置 EngineLog 91889caa…、EngineService 8fec6601… | `INPUTS.json`、`lead/C3-R4-latest-review/README.md` |

**FACT**：本 worker 明确不把 268,514,289 B 的 Agent 对象当 RPC 字节，也不把旧 C3 轮与 leader 手机轮混为同一候选的证据（`TIMELINE.json.columns.*.runNumbering`）。

## 2. 测试自动化门（步骤 2）

**FACT**：新增 `tools/device_gate.py`：上一设备命令 `exit != 0` 或带未完成 `session_id` ⇒ 禁止下一次发送；每次发送前必须同时通过：设备序列号、前台包名、已装 APK sha256、假模型标签、输入框精确文本、case-id 唯一。自测 10/10 通过（`checks/logs/gate-selftest.stdout.log`），含两条“允许”分支与八条“阻断”分支。

**FACT**：历史失败已固化成门规则并保留记录（`FAILURE-RECORDS.json`）：① leader 在精确文本 layout 未自然结束前发送（PHONE-REVIEW lines 14-16）；② 输入法被临时换成 Gboard 后恢复（PHONE-REVIEW line 5、CLEANUP.json）；③ AndroidCLI idle 采集超时（单次 `--no-idle` 重试，不再无限轮询/双 dump）；④ 早期 XML `encoding='utf8'` 中文解析失败（改为标准 utf-8，JSON 为原证据）；⑤ finish 元数据只覆盖部分 serial（不能当接收 oracle）。

## 3. DS6 两套序列（步骤 3）

**FACT**：交付 `tools/ds3_device.py`（设备驱动）+ `tools/ds3_case_a.py`（A：新会话 large）+ `tools/ds3_case_b.py`（B：取消→部分→终态→应用内正常停/启→success→error→6 次上翻→large）。两脚本 `--dry-run` 均退出 0 并输出判据表（`checks/logs/case-*-dryrun.stdout.log`）。

**ASSUMPTION**：脚本调用的应用内标签来自已归档真机 dump（发送=Button「发送」、停止=Button「停止生成」、输入框=EditText 的 text、模型行=「引擎已就绪：c1-r2」、provider 按钮=probe-*）；引擎页「停止引擎/启动引擎/会话」标签在本轮归档中未全部直接观测到，脚本按候选标签集解析，找不到唯一目标时返回 PRECONDITION 失败而不是盲点。影响面：DS6 首次执行可能需要按实际标签做一次选择器修订；被证伪后只需改标签常量，不改判据。

**FACT**：每次采集只做一次 layout；超时仅一次 `--no-idle` 重试；XML 为 UTF-8 映射且转义控制字符；禁用 Android BACK；区分“完成但滚离底部”（`COMPLETE_OFFSCREEN/COMPLETE_AFTER_SCROLL/FINISHED_OFFSCREEN`）与“卡仍运行”（`STILL_RUNNING`）。用例矩阵 `PHONE-TABLET-CASES.json` 逐项给出验收与 red 条件。

## 4. 事件关联链（步骤 4）

**FACT**：真实链路关联在本机隔离假 provider 下完成（`checks/correlation/`）：
- 服务端元数据只记请求/响应元信息（2 次请求、第二次 followup、3 个 tool id、响应字节），不存 body/response。
- stdout 层 557 帧；EngineService 事件层按 `seq` 记录；SessionManager 内 `consumeRunEvent` 的 reduce 时间 104–1,497 µs（三个 tool_end）。
- **硬关联**：三张卡的 stdout 帧号 = EngineService seq = Reducer 卡 ID 对应，三者全部相等（`frameSeqIdentity=true`），模型代次一致、顺序单调、卡终态为 FINAL 且 1 图。
- 关联结果 `checks/correlation/CORRELATION-JOIN.json`、原始 `CORRELATION-RESULT.json`、`SERVER-METADATA.json`；判定 7/7 项通过。
- **INFERENCE（有边界）**：stdout 读到事件处理的时间差在毫秒级锚点噪声内（|Δ|<10 ms），只用于证明“同一帧在同一代内被消费”，不当作协议时延。

**FACT**：渲染层单独测量（`test/runtime/ds3_frame_latency_test.dart`，合成输入）：20 次 reducer 状态变更→下一完成帧，中位 1,002 µs、最大 4,001 µs、3 次零时长（测试时钟分辨率），结果 `checks/FRAME-LATENCY.json`。**不**把该值当设备 GPU/滚动时延。

## 5. 可复现层红例/绿例与完整检查（步骤 6、8）

**FACT**：未发现可复现产品缺陷 ⇒ **无产品补丁**；未改 expected 制造绿。改动仅为新增测试 `app/test/runtime/ds3_frame_latency_test.dart`（测试补丁 `patches/tests-ds3-frame-latency.patch`，`git -c core.autocrlf=false apply --check` 与 apply 均退出 0，应用后字节与源一致，见 `checks/PATCH-CHECK.json`；后像 `after/app/test/runtime/ds3_frame_latency_test.dart`）。

**FACT（运行证据）**：

| 检查 | 命令 | 退出 | 结果 | 日志 |
|---|---|---|---|---|
| 源码解包核验 | `tools/extract-source.py` | 0 | 600 文件，manifest 600/600 匹配，无路径穿越/符号链接 | `checks/EXTRACTION.json` |
| `dart analyze`（最终树） | `dart analyze`（cwd=app） | 0 | 文本 **No issues found!**（初版新测试曾报 2 条 info，已修：`library;` 与字符串插值） | `checks/logs/analyze-final-v2.stdout.log` |
| 受影响 runtime（最终字节） | `flutter test --no-pub` 8 文件（7 个基线 + 新增帧测量） | 0 | **71/71 All tests passed**（49.3 s） | `checks/logs/runtime-suite-v4.stdout.log` |
| 完整逻辑套件 | `tools/run-logic-tests.ps1` | 见 §5.1 | 见 §5.1 | `checks/logs/logic-suite.stdout.log` |
| 真实链路关联 | `tools/run_correlation.py` | 0 | 7/7 关联判据通过 | `checks/logs/correlation-v2.stdout.log` |

**FACT（trace 夹具复原与出处）**：runtime 的 abort 用例需要 `C3_ABORT_TRACE`。原始沙箱临时文件已不在，本 worker 用归档设备 trace 复原：`C3-R3/phone-c1-trace-abort/engine-rpc-trace.jsonl`（sha d00f00ae…，96 行）与 `…-success/…`（sha 983cd844…，96 行），二者与 `C3-R4/input-check/trace-verification.json` 记录的 sha/行数逐字一致；副本存 `checks/fixtures/`。未读取/复制不安全 trace-life 原帧。

### 5.1 完整逻辑套件

**FACT**：`powershell -NoProfile -File <work-root>/src/tools/run-logic-tests.ps1`（cwd=app，PUB_CACHE 显式）退出 1，输出 `逻辑测试：61/63 通过，2 个文件失败`，耗时 627.6 s。失败文件为 `asset_bundle_test.dart` 与 `asset_transaction_test.dart`（均为纯 Dart 资产工具测试，不在本 worker 改动路径上）。原输出 `checks/logs/logic-suite-v2.stdout.log`（PowerShell 自身行按 GBK 落盘、dart 子进程行为 UTF-8，字节级解析得到两个失败标记）。

**FACT（环境侧观察，未归因产品）**：单独运行 `asset_bundle_test.dart` 时，它在“真实资产安装 → 混合标记拒绝”之后于后续安装/回滚步骤长时间无输出（150 s 预算被本 worker 主动 kill；放宽预算后继续推进到 `PASS partial_or_mixed_bundle_rejected` 之后仍在运行，日志 `checks/logs/asset-tests-long.log`）。这两个测试依赖把 7,826 成员的 `pi.tgz` 反复解包/回滚，本机当前同时有其它 worker 负载，怀疑是解包/删除目录的 IO 或安全扫描耗时，而非断言失败。

**UNKNOWN**：本环境这两个资产测试的失败是否纯属耗时/环境，缺“无并发负载 + 放长预算跑完”的对照；归因未定，**不**据此改产品，也不把 61/63 冒充 63/63。归档记录中同一检查在 leader 的 diagnostic-fixed 副本为 63/63（`lead/C3-R4-latest-review/final-fix-checks/logic.stdout:1841`），故本 worker 不声明回归；差异需 DS5 在集成候选上复跑判定。

## 6. 取消与生命周期矩阵（步骤 7）

**FACT（本地已满足）**：`test/runtime/c3_abort_wiring_test.dart` 8 用例在复原 trace 上通过：取消后 A/B/C 各自保留 partial 文本与 1 图、无 FINAL 标记；超时未确认时卡不标 aborted；rejected/unwritten abort 不改卡；旧代 settle 不能改新 reducer；重复 end 不填其它卡。`settled_barrier_test.dart` 覆盖 late ack、old generation、stale revision、queued follow-up、detach 不 deadlock。`engine_lifecycle_test.dart` 覆盖停止/重启/捕获/EOF 与 writer-close 边界。
**UNKNOWN（仍需设备）**：主包真实 SIGTERM 返回与 writer close 直接归因、忽略 SIGTERM、进程组与全部后代退出、真实旧代晚帧——见 `PHONE-TABLET-CASES.json` 的 B 序列与 DS6 证据要求。

## 7. 四行证据映射（步骤 10）

**FACT**：`EVIDENCE-MAPPING.json` 按原编号给 coding-agent-002/030/039、ai-014 的“本地已满足 / 仍需最终设备”逐条判据；四行状态全部保持 FACT_PARTIAL，本 worker 不关闭任何行。

## 8. 诊断保真边界（步骤 5）

**FACT**：`DIAGNOSTIC-BOUNDARIES.json` 固定三步（先 trace-structured 基线→核对 91889caa/8fec6601 前置→apply 7c1d0e4b…→后像字节核对）、27/27 功能与 11 项旧日志/8 项边界数字、以及“新诊断包必须新绑定 APK 哈希、不得继承旧 db5ff8/81b593 设备结果”。本 worker 未构建 APK、未上机。

## 9. 交付物

`REPORT.md`、`PLAN.md`、`TIMELINE.json`、`PHONE-TABLET-CASES.json`、`FAILURE-RECORDS.json`、`EVIDENCE-MAPPING.json`、`DIAGNOSTIC-BOUNDARIES.json`、`INPUTS.json`、`CHANGED_FILES.json`、`OPEN-ITEMS.json`、`OPERATIONS.jsonl`、`checks/`（logs、correlation、fixtures、EXTRACTION、PATCH-CHECK、FRAME-LATENCY、DISPATCH-VERIFY）、`tools/`（gate + 设备脚本 + 关联/构建脚本）、`patches/tests-ds3-frame-latency.patch`、`after/` 后像、`SHA256.json`、`work-root.json`。**产品补丁：无。**

## 10. 复跑入口

1. 新临时根解包 `C3-R4/final-v2/candidate-source.zip`（sha 9cba…），`PUB_CACHE=C:\\Users\\12648\\AppData\\Local\\Pub\\Cache`，`F:/flutter-sdk/bin/flutter.bat pub get --offline --enforce-lockfile`，`dart analyze` 文本核验。
2. `python tools/run_correlation.py <work-root>` 复跑真实链路关联（会自动解包/使用 W3 pi.tgz 引擎；引擎资产 sha 65fb4a06…）。
3. `flutter test --no-pub ...` 复跑 runtime；`C3_ABORT_TRACE=checks/fixtures/trace-abort.jsonl`、`C1_R2_SUPPORT`/`C1_R2_EVIDENCE` 指向自有目录。
4. 逻辑套件：`powershell -NoProfile -File <work-root>/src/tools/run-logic-tests.ps1`。
5. 设备：DS6 按 `PHONE-TABLET-CASES.json` 复制 `device-config.sample.json` 并填 DS5 冻结候选 APK 的 sha256 后运行 A/B。

## 11. 清理与越界检查

**FACT**：共享 `pipocket/`、旧 handoff、其他 worker 副本、既有构建镜像全程只读；未改 `pi-agent-feature-book.md`、未删 `_scratch`、未改根文档十文件进度、未操作设备、未读用户凭证、未跑计费调用。根仓库 `git status` 显示 `docs/pi-1.5-handoff/` 整体未跟踪，本 worker 的全部写入都在 `deepseek-workers/DS3/` 内；根仓库与 `pipocket/` 里既有的未提交改动不是本 worker 产生（本 worker 未写这两个仓库的跟踪文件）。

**FACT（清理，含一次真实失败）**：首次删除 TEMP 根失败（`WinError 32`，`src/app` 被占用）；定位到是本 worker 长预算资产测试被终止后遗留的 dart 子进程（PID 35568，父进程 35596 已结束）仍占用工作目录。核对命令行后只结束该孤儿进程，再次删除成功并复读不存在。记录见 `CLEANUP.json`。期间观察到其他 worker（`pi-ds4-*`、`pi15-ds1-*`）也在跑同一批资产测试——这支持 §5.1 里“资产测试慢/失败更可能是机器级 IO 竞争”的判断，但本 worker 未触碰它们的进程或目录。