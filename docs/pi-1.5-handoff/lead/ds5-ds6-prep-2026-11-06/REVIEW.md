# DS3-R3b leader接收记录

**INFERENCE 推断｜裁决**：接收R3b的宿主测试工具、受控两请求合同和证据门；DS5不再等待DS3该轮返工，DS6可将本包精确脚本作为最终包验收输入。DS6阶段B仍必须等待DS5新冻结包经leader接收；本轮没有设备通过，也不解除DS2/恢复/正式发布门。DS3无需为本轮小错再交R3c。

## 来源、封存与接收范围

**FACT 事实**：R3b清单128/实际130双读匹配，manifest完整SHA256=b2c002d111ce292a0e051eebdceeedaeef2216dcc800e00298a959418776cbe9；前身R3清单118/实际120同样匹配，manifest仍为0d266b63f08dbe06346693c8666efb27d9ed5b4804d9db7b24f5d6c1a3a5398c。排除项仅manifest自身与封存后记录。依据INPUT-VERIFY.json，原封存未改。

**FACT 事实**：DS-R-01是原R3审核，已记录独立重放与六项P3；它不是本轮R3b的自动批准。leader两项只读独立代码/封存审查未发现新增确定P1/P2，并在自己唯一D根实际执行原R3b封存入口。130.770秒、进程exit0，8/8入口与九语义门均真：R1b14/14(6 defect)、R3目标20/20、原负例37/37、CLI78/78、元数据46/46、等价17/17(10对)、真实两请求10组18断言。完整argv/cwd/输出在REPLAY-RUN.json、REPLAY.stdout.txt及independent-replay/。

**FACT 事实**：运行入口核的是最终R3b manifest，不是runA staging；其tests树=f1132e05cf585c854324dee2e12657e3050bbd5d365410ee2375b61715bcac04。最终三补丁树=68f03d58ae7d739d7a4b37fc87864961f6bf5afbd8ab42d8164360ddd88d7a12；加入两R2及两R1b补丁的七项集合=11048491828c6bbb7d9396f5a1b1a9a03cdb4c3c98e3d24454186929f0b4e972，精确对应runB及本次重放。集合差异不是字节漂移，不能直接比较不同集合凑相同摘要。记录见SCRIPT-IDENTITIES.json。

**FACT 事实**：缺manifest默认pass=false并非零退出；仅明确allow-unsealed可继续staging，已有但损坏的manifest不会因此放行。runA是历史快照，不作为最终封存证明；本次实际sealed重放关闭了最终测试字节绑定缺口。P3-01/02/03/04/05/06按R3b对应证据接收，不重复要求整轮返工。

## 实际控制链

**FACT 事实**：首请求与记录一致，follow-up必须下一serial/index，mode/followup/时间顺序正确，follow-up三toolIds精确等于本轮真实会话toolCallIds；K3有界等行，K6再真实会话复验。早期persisted send恢复仍保留run identity、当前APK/会话前缀/实时probe门，随后仅领养当前phase的精确caseId。工具补丁与原R3逐字节一致，SHA256=198e4a0059dacc53ff79ab1672a6e44fae04d9ec6671bfac2cce590147a613da；51后像树=c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5，已从本次重建树逐文件核验并另存accepted-scripts/。

**FACT 事实**：driver wrong_marker/early_exit、FOREIGN-RUN、两种持久化边界和指定PAUSED推进都有实际跨进程记录；旧四项全真而新门拒绝的FOREIGN-RUN仍可复现。metadata五次实际客户端200/bytes/SHA/DONE与行相符，旧弱门同样本通过而新字节门拒绝；等价十对双侧200/bytes/SHA/结束标志与两轮摘要齐，旧双500可过、新门拒绝。这些是宿主模拟CLI与真实本地HTTP的各自证据，不是实际pi模型或App设备调用。

## leader直接小修

**FACT 事实**：tests/faux-metadata-check.mjs原negative()将任意verifier异常转成rejected=true；当前六个负例实际上都由具体目标门拒绝，没有verifier-exception，不推翻原R3b结果。leader仅删除该catch-all，让意外异常直接非零退出；不改expected、控制脚本树或产品。窄补丁leader-tests-exception.patch与后像完整hash在CORRECTION.json。

**FACT 事实**：小修check/apply、后像匹配、Node语法检查通过。精确旧/新helper对照：正常失败仍拒绝、正常无失败仍不冒称拒绝；注入验证器异常时旧错误计为通过，新无负例成功记录并实际进程exit1，stderr含确切注入标记。新完整metadata脚本另起真实本地HTTP，仍46/46通过。范围见FIX-CHECKS.json、FIX-HTTP-RESULT.json、fix-logs/；不是“全部八门在leader修改后再次跑过”。原八门用作者原封存字节；小修测试树另列overlay摘要，不混同f1132e05。

**FACT 事实｜计量勘误**：作者原SEAL记录七根逻辑文件量34,764,175字节，卷空闲差额51,138,560字节；后者有并发，不能称本任务回收51.1MB。原记录不改，只在本接收说明区分口径。本轮自己的清理数据单列CLEANUP.json，同样不把卷差额归因。

## 仍开放与交接

**UNKNOWN 未知**：实体C/D/E、真实目视、运行中工具取消、实际旧代晚帧、512K语义开销、subagent status.json、手机与正式升级恢复仍缺对应证据。interrupt-tools仅是工具已完成后follow-up截断子场景；early仍非通过OPEN，原三项语义不关闭。原134行ID/owner/expected/status未修改。

**FACT 事实**：本轮无共享App/产品/原封存修改，无ADB/设备/真实模型操作；唯一D根归档逐文件核验后原生清理并复读不存在。完整原始重放证据位于F盘本审查目录independent-replay/，D包提供关键汇总和脚本，非离线源码/全部原始证据镜像。

**INFERENCE 推断｜复盘**：模拟服务与验证器应共享请求身份语义；负例只应因指定业务检查失败而通过，意外异常应失败退出。现有AGENTS已覆盖，无需新增永久规则或修改长期记忆。
