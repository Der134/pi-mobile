# DS2-R7 独立复审（2026-11-07）

**FACT 事实｜结论**：接收 R7 作为部分证据和修订输入，暂不接收为最终产品或设备验收通过。新增孤儿清理有下列独立红例；原间歇停滞、平板功能与资源条件仍开放。未改 R7 封存或共享 App，未操作设备。

## 已回源核对

**FACT 事实**：`INPUT-VERIFY.json` 记录 56 项清单全部匹配，含清单本身实际为 57 个文件；combined SHA256 为 `0a4e40d1b3874ba30c129f403914c123b6c0a7579b387edd46d21270f3dfbc96`，清单自身 SHA256 为 `2fb50199c1f6aea87fafa1f7eef6ebe04555d04f5fb7c0c770922749462e3fbf`。会话文档 SHA256 与用户提供值一致。APK SHA256 为 `ad38770be2b8e822cf0df3dd1a1a1391caff1b7101b99023c167ee6fa99dbea7`，ZIP 完好，五份资产与输入清单一致。

**FACT 事实**：从已绑定 lifecycle 三文件前像重放 readiness v6、writefix CRLF、orphan 三补丁，逐步 check/apply 成功，四个产品文件后像与 R7 一致。原补丁链未包含新增两份测试和 readiness 测试新增部分；本审查补交 `test-afterimage-completion.patch`（仅还原 R7 既有测试字节），check/apply 后八份后像全部一致，见 `PATCH-REPLAY.json`。这不是产品修复。

**FACT 事实**：独立副本运行 `dart analyze lib` 为 No issues found。R7 既有四文件测试首次为 58 通过、2 失败（共 60），失败均在 readiness 的时序断言；readiness 单独原样复跑 22/22，通过原写失败反例。生命周期 33 项、既有 orphan 4 项及独立写失败 1 项在首次运行均通过。见 `existing-tests.log`、`readiness-rerun.log`、`analyze.log`。不能删掉首次失败，现有证据不能确定其原因。

## 必须修正

### R7-01：停止清理失败仍返回成功（P1）

**FACT 事实**：`after-images/lib/engine_service.dart:1608` 将前置进程观察失败改成空证明；`:1656` 忽略 kill 返回值，`:1658` 吞掉清理异常，也没有复读确认存活状态。新增受控测试经真实 `EngineService.start/stop` 入口验证：进程树观察抛错、以及已选后代的 kill 明确返回 false，两种情况 stop 都成功返回 null，而预期应让辅助清理未确认可见。见 `orphan_review_test.dart` 前两项及 `orphan-review-red.log`。

**INFERENCE 推断**：相同错误出现在设备时，用户可能仍看到停止成功而辅助进程没有被确认清理。红例没有真的向系统进程发信号，不证明设备已出现该失败。

修正要求：保留主引擎终态与辅助进程清理结果的区别；观察不可得、kill 拒绝/异常、终止后仍存活必须可见，不能用成功路径吞掉。只在有归属证据时处理；自然已退出与权限失败要区分，不能因此杀未知 PID。给现有原红例同判据绿例，并补真实入口清理失败后的可恢复性验证。

### R7-02：父子归属未检查父代时序（P1）

**FACT 事实**：`engine_orphan_cleanup.dart:154` 只按 PPID 数字遍历，未验证孩子创建时间不早于本次观察的父代。直接调用产品函数的第三项红例：父 startTime=40、子 startTime=30、PPID 指向同 PID 时仍选出子 PID 201。子进程与前后自身 startTime 相同并不能证明其属于这个父代，见 `orphan-review-red.log`。

**INFERENCE 推断**：`/proc` 逐项扫描不构成原子快照，进程退出与 PID 重用可能使这类混代关系进入输入；该情形存在误归属风险，但本审查未复现真实系统 PID 重用或实际误杀。

修正要求：对整条父子链校验代际关系，根也要与该引擎启动时的身份绑定；身份缺失不纳入候选。终止前尽量缩短并再次核验身份窗口；如果无法提供所声称的保证，明确限制而不是写成绝对安全。保留 detached 后台任务语义，并取得实际后台任务存活与普通辅助进程终止的区分性证据。

## 证据范围与小问题

**FACT 事实**：两个完成的矩阵导出各有 21 次工具结果、13 个唯一工具名、fixture_final 与样本恢复记录；另一轮为 0 工具，仍不能关闭间歇性问题。两轮完成流的 `lsp_navigation.details.failureKind` 均为 `fallback_success`，文本说明 definition 主结果为空、使用 documentSymbol 回退；可接收回退结果，不计原 definition 原生成功。

**FACT 事实**：三个矩阵导出重复使用同一 run_id、nonce 和 series_id，靠文件与时间/PID分辨。下一轮须为每次尝试生成独立身份，并以二进制方式持久化原始事件；当前导出含 CRCRLF，文件哈希可验证导出文件完整性，但不自动等于设备原文件哈希。

**FACT 事实**：R7 `REPORT.md`、`INPUTS.json.device.tablet`、`OPERATIONS.jsonl` 仍停留在安装被阻止；后续 `TABLET-STEP6/7`、`TABLET-VERIFY` 和 DELIVERY 记录安装及启停。SESSION 的 55 文件/旧 combined 未同步。纠正口径见 `CORRECTIONS.md`；原封存未修改。

**FACT 事实**：R7 声称 logic 64/64，但未将对应原始成功输出纳入清单。COMPOSITION 所指 `evidence-composition/logic-suite.log` 不存在；工作区另一个 `evidence-integration-r6/logic-suite.log` 是已披露的错误 flutter-test 尝试，不能当作 64/64 成功。run_recovery 的原始 15/15 输出仍可在工作区找到。此项应补归档正确命令、输出、退出码和源码哈希，不据此断言官方 runner 实际失败。

**UNKNOWN 未知**：spawn 停滞根因、原夹具同字节连续三轮、平板 13 工具/六包主要功能/停止与后台任务、同轮资源时间序列、正式同签名升级与恢复尚需证据。六包文件存在/版本正确不等于六包功能通过。旧资产冻结限制不得解释为禁止制作新的修复派生资产：旧件保持只读，必要修改作为新资产、新哈希及受控版本交接。

## 接续

按 `DS2-R8.md` 执行。不要删除旧失败日志、放松原判据或以单次完成覆盖间歇失败。审查使用的受控进程边界只证明对应控制逻辑，设备验收仍须实测。

复跑本次红例：在已核对的隔离候选中，把 `orphan_review_test.dart` 放到 `test/runtime/`，需要的既有 `engine_lifecycle_test.dart` 和 `settings_override.dart` 原字节副本在 `repro-inputs/`，先核 SOURCES.json；运行 `flutter test --no-pub test/runtime/orphan_review_test.dart`。本次测试未向真实系统后代进程发终止信号。

**FACT 事实｜复盘**：本轮初次解析未适配导出文件 CRCRLF 空行，初次补丁复现误以为测试均已入补丁；两项均已修正并记录 RESULTS.json。项目已有“失败不能吞掉、归属需证据、失败记录保留”规则足以覆盖本次问题，本轮不新增 AGENTS 规则。
