# C3-R2 leader 复核（2026-11-05）

**INFERENCE｜接收阶段性交付，C3仍未关闭。** 原交付没有新APK、Android生命周期与慢启动证据；宿主环境的复测结果不能替代这些验收。

## 原始材料与本轮独立核对

**FACT**：开工核对C3-R2清单的140项输出哈希全部匹配；22项冻结输入中仅当时TODO.md不同，见input-check.json。任务清单在leader连续复核中有更新，输入漂移不能算输出损坏，也不据此推定所有历史写入者。

**FACT**：C3-R2/logic-final.log记录61/62与退出1；runtime-final.log记录测试在加载阶段无法连接127.0.0.1监听器；build-debug.log记录services.gradle.org解析失败。原始错误保留，不能改为历史通过。

**FACT**：本轮对同一路径的Dart可执行文件运行C3-R2原exit17.dart，退出17；原exit17-parent.dart也打印childExit=17。另以environment_probe.dart实际断言子进程退出码并完成本机WebSocket握手、载荷收发，退出0。见exit-check.json、environment-probe.json及对应输出。

**FACT**：本轮ADB devices退出0，手机和平板均为device；Gradle9.3.1官方分发入口响应成功，见endpoint-check.json与原始输出。只查询连接及下载入口，没有下载完整Gradle分发、构建APK或操作设备。

**INFERENCE**：原worker环境的退出/回环异常值得优先排查；本轮成功说明这些失败不是在所有执行环境都必现。原环境根因仍UNKNOWN，缺同时间执行配置/进程行为对照；不将其直接定性为产品缺陷或某个确定的权限机制。

## 补丁组合与测试范围

**FACT**：本轮在自己新建的系统临时目录重建App跟踪基线→W3文本及资产→W4 v2→lead stable→C3 status-tests，每步check/apply退出0；资产13/1.5.0。没有纳入startup候选、C1产品补丁或C2后续资产。见baseline-check.json、test-baseline.json。

**FACT**：测试使用现有共享package_config的副本，未重新解析依赖；配置来源/哈希已记录。不得称“在新机器验证完整依赖安装”。本轮完整检查的实际退出码和耗时以full-checks.json为准；运行中不能引用历史62/62提前宣称成功。

**FACT**：两份锁文件字节数分别14783和15289，CRLF转LF后完全一致，见lock-check.json。原C3的锁哈希不同不代表依赖版本发生变化；C3-R2/DEPENDENCIES.md的更正成立。新测试仍须固定实际源码与依赖，不能拿这项结论免除环境准备。

## faux、终态与待办

**FACT**：回源C3-R2的三个faux摘要，前台、完成、停止各记录一次subagent start/end；后台完成的terminal为observed、runner exit0。停止用例terminal仍为unknown/writer-close-unverified，不能从status=stopped或runner exit0推导所有写入进程/子进程均已终止。新夹具不再before_agent_start重复重置队列，但这些仍是Windows证据。

- **UNKNOWN**：固定最终候选的Android完成、取消、正常/异常父进程退出、恢复、缺node/不可写目录及无残留，需要APK与逐run设备证据。
- **UNKNOWN**：startup候选的六包冷加载、迟到/超时/重试、旧代帧隔离及用户编辑/切会话，需要实际行为测试；仅静态通过不能关闭。
- **UNKNOWN**：同设备无包/单包/六包的内存、堆限制和退出归因，需要测量，不能直接设置统一1400MiB。
- **UNKNOWN**：正式App中的历史测试记录，需要按精确ID和内容识别、只清理纯测试记录并复读，不清空混合会话。
- **UNKNOWN**：C1归并补丁的最终画面和EngineService请求关联、C2未来Android资产接口仍需集成验证。C2已有真实宿主LSP及离线材料，不等于Android路径已经固定。

## 已处理与派发

**FACT**：增加了可执行environment_probe.dart，直接检验本轮最小退出/回环条件；已真实运行。已修正C3-R2复跑说明：历史报告与本轮复测分开、先检查执行环境、锁文件仅行尾变化，原始日志未改。

**INFERENCE（模型建议）**：C3-R3继续ChatGPT gpt-6.1-terra、xhigh。当前关键是可用执行环境、最终APK和生命周期实测，而非继续提高模型档位；DeepSeek v4.1 flash 1017可辅助只读证据对账，深度思考开启（若提供）。没有模型能力基准实测。

**FACT（清理边界）**：C3-R2/cleanup-r2.log记录递归删除在进程创建前被自动审批拒绝：需要审批，但sandbox approval已禁用。本轮没有触碰该目录，也没有换方法绕过；原C3被拒绝的目录同样不动。leader自己的新目录按本轮cleanup.json记录单独收尾。

**FACT（复盘）**：正常测试环境是解释测试失败的必要输入；先运行短的退出/回环探针可减少整轮准备后再次受阻。现有回源与证据分类规则已覆盖，未添加永久规则，也未通过弱化资产断言“修复”失败。

**FACT（本轮runtime补证）**：首次运行因leader仅复制package_config而缺少package_graph未进入测试，失败保留在runtime.log。随后独立副本执行离线pub get --enforce-lockfile退出0，锁文件归一化内容不变；重跑两份Flutter测试33项全部通过、退出0，见runtime-dependencies.json、runtime-retry-check.json、runtime-retry.log。这是宿主测试，不是Android验收。

**FACT（最终完整逻辑补证）**：本轮同补丁组合的analyze退出0，完整logic62/62、退出0、耗时439.727秒；原失败的kill-between-swaps和canary断言未改且通过，见full-checks.json及logic.log。本轮未构建APK；startup/C1/C2最终组合仍需重验。锁文件采用Git导出字节（CRLF），其版本语义与共享LF锁一致，具体哈希见test-baseline.json。
