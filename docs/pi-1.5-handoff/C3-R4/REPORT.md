# C3-R4 交接报告（未完成）

**FACT**：本报告指向最新 v2 冻结组合；先前报告保留在 `REPORT-interim-before-v2.md`，其中使用的 `final/` 主包是上一候选，不作为 v2 设备结论。输入 C3-R3 final-ui 已含 C1-R2；C1-R5 没有要求叠加 App/引擎增量。收到的 2,159 项清单、599 项原源及七个 C1 文件核对记录在 `input-check/`；双仓 HEAD/status 在 `*-head-start.txt`、`*-status-start.txt`。

**FACT**：原始 abort 帧在修前实际入口回放退出 255，最后 assistant 失败终稿把三卡清空，之后才收到 `agent_settled.aborted=true`；具体行、工具 ID 和原结果见 `device-replay-before.*`、`initial-commands.json`。修后通过页面使用的实际会话入口记录取消意图并保留三卡；同步拒绝、未写入、明确拒绝、未知超时、正常确认和旧代帧由 `final-v2/tests.patch` 和 `final-v2-checks/runtime.stdout` 覆盖。已失败工具不被强行标成取消。修前入口红例 `wiring-red.log`；补丁独立应用核验 `final-v2/patch-verification.json`。

**FACT**：首轮独立审核在 `../lead/C3-R4-independent-audit/REVIEW.md` 接受限定的取消接线，同时指出旧有重复终帧会把总耗时翻倍。v2 针对每轮同 ID 的重复终帧防止重复累计；`duplicate-duration-red.log`、`duplicate-next-run-green.log` 和 `duplicate-leader-probe-green.log` 分别保留红例、回归、新轮次与倒序结果。独立方已对 v2 运行接线和终态探针并出具限定审核（`../lead/C3-R4-v2-independent-audit/REVIEW.md`）；该审核未把人工跨轮晚帧当作已发生的设备缺陷，也未关闭 C3。

**UNKNOWN**：独立方的 `edge.stdout` 构造同进程下跨轮重用相同工具 ID 的迟到旧帧可影响新轮次统计；尚无协议或设备证据证明该帧在真实运行中可达。要判定需捕获同一代引擎跨轮复用同 ID 的原始帧序列；不能把旧代进程隔离测试当成该情形的证明。

**FACT**：v2 源码归档 `final-v2/candidate-source.zip` 包含 600 项，SHA256 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`；补丁 `final-v2/product.patch`、`tests.patch` 基于原 final-ui 独立应用并核对五文件。锁 SHA256 `fb0a8de86872842e480f04e45b98e69b4a5a3e2b7fa94c49fbf89434bcf59a54`；pi.tgz SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，版本 13/1.5.0。资产对账见 `final/asset-prior-comparison.json`。依赖为固定锁和现有离线缓存，初始环境构建失败及隔离环境成功均保留。

**FACT**：冻结后 `final-v2-checks/final-result.json` 记录六案、旧回放 150+30+120+4、空回放目录因无 RPC 样本预期退出 255（`empty-replay.stderr`）、analyze、logic 63/63、runtime 70 通过，测试前后源码无漂移。复跑入口为 `rerun_final_v2.py`，检查冻结归档哈希后在新系统临时目录解包，生成独立新结果目录并使用固定离线缓存；本轮实际入口 `final-v2-checks/run_checks.py` 保留作原始记录，不直接重跑以免覆盖。

**FACT**：主包 `final-v2/pipocket-C3-R4-v2-debug.apk` SHA256 `c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`；构建成功标志、283 项镜像源对账、锁/资产与 ZIP 检查见 `final-v2/apk-binding.json`、`final-v2/flutter-build.stdout`。手机拉回 base.apk 同哈希见 `final-v2/phone-matrix/installed-apk.json` 和 `final-v2/phone-recovery-and-cases/installed-apk.json`。未纳入独立 startup 实验；已有输入区修复和测试仍在组合内。

**FACT**：手机为 `3B1647011PA00000`、1440×3168，使用本机回环假服务和 `C1R2` 触发词；无真实模型计费请求。`final/device-fixture/binding.json` 记录触发词变更与夹具来源。成功 A/B/C 卡分别为 FINAL-A/B/C 和单图，耗时 3.6/4.8/6.0 秒；失败 B 保留 partial-B-3 和图，A/C 显示终稿；取消 A/B/C 保留各自 partial 和单图但显示失败。依据 `final-v2/phone-matrix/*-review-*.xml/png`、`final-v2/phone-recovery-and-cases/error-review-*.xml/png`；这些语义树没有协议工具 ID，因此 ID 关联仍要结合独立帧证据。

**FACT**：修订版手机取消后正常停止前 pi PID 29844，停止后该 UID 的进程快照只见 App，重启后 pi PID 334，随后实际新请求出现成功终稿；时间与截图见 `final-v2/phone-recovery-and-cases/*engine*`、`recovery-response-*.xml/png`。停止日志显示 code 143。仅凭两个快照不能断言 writer close、信号返回或所有后代退出。 各轮输入对应服务端请求数、响应字节、diagnostic 逐帧工具 ID/代际及终态索引见 `device-request-summary.json`；其中诊断轮取消 generation 1 为 `c1-r2-1-A/B/C`，重启后成功 generation 2 为 `c1-r2-2-A/B/C`，不能用它代替主包协议帧。

**FACT**：相同主包在 success/error 后实际输入 large，服务收到 2 次请求，但 `large-observation.json` 在 185.17 秒时仍未找到终稿；页面多次采样显示三卡运行中，进程和内存采样见 `large-live-*`，脚本按断言退出并清理，interrupt 未在该轮执行。原因未定位，不能套用前一主包 `final/phone-matrix/large-observation.json` 的通过结果。 服务端第二次请求体已包含 `c1-r2-6-A/B/C` 三个 tool result，内容哈希及请求文件哈希见 `large-followup-tool-evidence.json`；该证据不证明最终响应已被 App 接收。 独立新一轮主包 `C1R2 interrupt` 记录服务 1 次请求及页面截断流错误，见 `final-v2/phone-interrupt/interrupt-observation.json`；该轮包、probe、reverse 清理与输入法复读见同目录。

**FACT**：`trace-life/` 首个生命周期诊断包 SHA256 `b0dbbbdfe61bde9ca18153b53e37e8f717a8284687a5f3f4a6509f6a884b6090` 记录原始帧时未按项目要求先脱敏，发现后中止，不作为可交付诊断包或设备结论。仅使用隔离假夹具；未导出原始追踪，包及其专用 probe、reverse 已核对清理，见 `trace-life/phone-diagnostic-stop/manual-cleanup.json`。同步追踪写入还可能改变时序。`trace-v2/` 亦含原始帧追踪，仅保留历史对账，不作可交付诊断包。后续脱敏组合另列。 修订诊断 `trace-life-safe/trace-safe.patch` 使用现有 `EngineLog.redactLine` 先处理帧再编码；三类假凭证自检 `redaction-corrected.log` 通过，初版错误自检保留 `redaction.log`。主包基础未变，修订诊断 APK SHA256 `db5ff80aa0ca9181f7efd54bfdd85d661b21f887815583bc94ce55075777d36d`，绑定见 `trace-life-safe/apk-binding.json`；同步记录对时序影响仍需注明。 该诊断包手机安装拉回同哈希；实际正常停止的 generation 1 / PID 23441 收到 SIGTERM（sent=true）、退出码 143，writer close 开始及完成均有时间戳；重启后假服务新请求页面完成，见 `trace-life-safe/phone-diagnostic-safe/engine-rpc-trace.jsonl`、`abort-recovery.json`。这些是诊断包证据，不推断主包的 writer close 或全部后代。 诊断文件 181 条外层记录均为 JSON，六条工具参数增量的 raw 内容经脱敏后失去 JSON 格式；四条生命周期记录 raw 均可解析。诊断文件不能作为完整原始帧回放输入，见 `trace-life-safe/phone-diagnostic-safe/trace-json-validation.json`。 新的 `trace-structured/` 使用真实捕获的非空 toolcall_delta 重现格式错误（`red.log`），修改诊断侧先解析帧并递归脱敏后，专项绿例同时核对原参数和三类假凭证（`green.log`）；分析通过，补丁及测试从 v2 源独立应用后逐字节匹配。新的诊断 APK SHA256 `81b593417399b233c5cc253fa5bbffcdf1eb66c8d59d42ef5408dd51212f9bb5`，镜像和两次交付哈希一致、ZIP 完整；见 `trace-structured/artifact-audit.json`。**UNKNOWN**：结构化诊断包尚未上机，不能替代先前诊断包实测或主包设备证据；同步记录会影响时序。

## C1-R5 四项与剩余矩阵

**FACT**：`coding-agent-002/039` 有主包三卡页面、图片语义、partial 和 512000 字符参数的实际 large 页面与采样；本地大响应为 641425 字节，主包该轮未完成。依据 `final-v2/phone-recovery-and-cases/server/requests.jsonl`、`large-result-*.xml/png` 和 `large-observation.json`。

**FACT**：冻结资产中的 pi-tui Markdown 源包含按文本/宽度复用渲染行和弱引用 token 的缓存；同一冻结 App 的 `MarkdownView.build` 调用 `parseMarkdown(source)`、代码行调用 `highlightLine`，聊天项目列表另有脏标记缓存，引擎以 `--mode rpc` 启动。逐文件哈希和精确摘录见 `cache-source.json`。**UNKNOWN**：这些静态入口不能证明手机页面实际消费 pi-tui 缓存或形成冷热工作量对照；需通过对应实际调用和设备采样判定。

**FACT**：`pixel-probe.json` 对主包截图及 4096×2048 原图记录七个像素、原图 alpha、截图 P3→sRGB 转换和源/截图哈希；参考缩放、图像边界和 alpha 合成方式均列为假设。**UNKNOWN**：`coding-agent-002/039` 尚缺经过验证的渲染缩放/合成管线、完整像素判据、同条件冷/热缓存工作量及完整大输入终态；样本不能据此判相等或断定缺陷。需补采并确定实际合成管线，先定位 large 未终结原因。

**UNKNOWN**：`ai-014` 有主包流式三卡页面与大输入内存采样，但没有完成增量解析、归并器与可见渲染分层的同条件测量；需各层记录实际时间/工作量，不能声称全局复杂度或提速比例。

**UNKNOWN**：`coding-agent-030` 仅有主包正常停止、退出码与重启进程快照；缺可归因的 writer close、signal 返回、忽略 SIGTERM、进程组及后代退出，以及真实旧代晚帧设备证据。诊断组合单独采集后按其自身结果更新。

**UNKNOWN**：前后台委派、父/子任务与 runner close、真实子进程终止、界面重建、缺 node、不可写、空/损坏状态、六包/仅 subagents/无扩展启动资源对比尚无该主包完整证据；需在隔离 debug 数据中逐项执行并记录父子模型/思考设置、状态及进程退出。没有明确计费授权，不额外发真实模型请求。

**FACT**：平板 `02888C1205441540` 本轮安装 v2 主包返回 Success，拉回 base.apk 哈希与主包相同，前台 debug 页面截图尺寸 3200×2136；见 `final-v2/tablet-recovery-and-cases/install.txt`、`installed-apk.json`、`launched-screen.json`。**FACT**：`engine-initial.png` 可见引擎导航，但 `engine-initial.xml` 只有外层容器，没有语义可点击节点；脚本拒绝盲点并停止，未进入引擎。debug 包、reverse 清理，输入法从 `com.iflytek.inputmethod/.FlyIME` 临时切换后已恢复，见 `failure.txt`、`package-after.txt`、`reverse-after.txt` 和 ime 前后文件。**UNKNOWN**：系统安装提示转瞬结束，未采到提示文本；平板关键用例未完成，手机和宿主不能替代。

**FACT**：测试新增配置、包和 reverse 的清理逐轮复读见对应 `probe-cleanup.json`、`package-after.txt`、`reverse-after.txt`、`ime-before.txt`/`ime-after.txt`。旧审批拒绝临时目录不触碰。正式签名、覆盖升级和恢复仍由 W6-A 负责。

**INFERENCE**：本轮发现的重复终态统计与大输入未完成说明，卡片可见、累计耗时和长输入完成应分别验证；现有项目规则足以覆盖，无需新增长期规则。该判断可由进一步设备与协议证据修正。

**FACT**：收尾再次核对源码归档、主包与脱敏诊断包的两次 SHA256 和 ZIP 完整性，并对照各自构建镜像及手机/平板拉回的 base.apk；见 `final-artifact-audit.json`。可复现脱敏诊断补丁需要 `trace-life-safe/apply_trace_safe.py` 处理原文件 CRLF→目标 LF，再核对完整字节；普通 `git apply` 不逐字节匹配，见 `trace-life-safe/patch-line-ending-observation.json` 和 `patch-verification.json`。

**FACT**：手机各轮 debug 清理时输入法均前后相同；交接复查时前台已为 Instagram，ADB 曾连接失败，手机 debug 包复读此次不可判定，随后 IME 读到讯飞而前一诊断清理读到 Gboard；平板正式包哈希与 C4 基线一致、debug 不存在及输入法为讯飞。见 `device-closeout.json`。**UNKNOWN**：手机 IME 变化来源及交接后状态需设备使用者确认，已停止操作并告知 C2，不擅自改回。

**FACT**：对 `cleanup-plan.json` 中 12 个本轮已核验系统临时根执行清理时，自动审批审查在进程创建前以 `blocked by policy` 拒绝；12 个根复读仍存在，未改名、未换工具重试，也未触碰此前被拒绝的目录。见 `cleanup-result.json`。如需释放空间，须在政策允许的方式下单独处理列明的本轮路径。
