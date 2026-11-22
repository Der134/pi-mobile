# DS3-R2 复核、入口小修与六会话当前派发

**INFERENCE 推断｜决定**：DS3-R2 的来源/后像与已测宿主局部证据可接收；C/D/E 尚不接收为 DS6 设备验收入口。主要阻断是实际逐请求序号与验证器的合同冲突，不是缺更多相同模拟绿例。返 DS3-R3，完整提示词见 DS3.md；DS1-R4/DS2-R4继续，DS4已测范围条件接收，DS5并行准备，DS6仅阶段A先行。

## 输入与独立复核

**FACT 事实**：DS3 的397个清单成员双读匹配，实际398文件只多清单自身；清单SHA256=17b33133c4e9947e8f5d0a30a179daf21f5c38d2e1518f4e64f1dac4d4484cea。两补丁完整值见 DS3-INPUT-VERIFY.json。独立重建37ae→R2双补丁，51个后像匹配，树SHA256=778abdd674dfaa319ecac8a81c991f4bceebde19d0bff7c05466e70308f181b8。来源、命令及范围见 independent-code/。

**FACT 事实**：独立副本实际运行原 run_cli_suite_r2.py，exit0、41/41，stderr为空；全部仍是宿主文件模拟transport。正常断点恢复实际到 PAUSED_FOR_VISUAL_REVIEW/exit3、phaseIndex6，与报告已测范围一致。它不证明Android或真实人工目视。依据 independent-tests/。

## P1：真实服务与模拟模型使用不同请求序号

**FACT 事实**：实际派生faux每次HTTP请求递增serial；原归档的客户端实验中 interrupt-tools 首请求serial3、follow-up为4。源码 expectations.py 第682–689行却要求 follow-up.serial 与记录的首工具请求serial相等；FakeWorld对同一轮两行复用了同serial。原 checks/faux-metadata-check.json 的两行和固定夹具源码可直接回源，独立同门检查见 independent-code/。

**FACT 事实**：独立同门反例在其余条件相同下，serial1/1为PASS，改成实际逐请求的1/2只因followup-row-bound-to-round失败而拒绝；K3仅收到首行时立即GateBlocked。该反例是实际验证器的纯宿主受控状态调用，不是设备结果。**INFERENCE 推断**：41个模拟绿例覆盖不了实际服务合同。修复应按现有本轮真实toolCallIds关联followup.toolIds及请求次序/边界，不需把serial当轮次，不能放松为任意后行。

**FACT 事实**：CaseCTools K3在发送后立即读取并要求两行，缺少等待本轮follow-up到达的有界轮询。**INFERENCE 推断**：真实工具尚未完成时可能先因缺行失败；现有FakeWorld立即提供两行掩盖此时序。缺实到follow-up的正例、迟到旧行/错轮/缺行超时负例，由DS3-R3补，不增加无界等待。

## P2：恢复与响应检查存在假通过门

**FACT 事实**：原CLI恢复测试只断言发送数、轮ID和映射，没有断言driver及resume状态/进展。独立反例仅将真实恢复CLI的tag改成FOREIGN-RUN，使新进程在身份门BLOCKED/exit4、phaseIndex仍2、phases为空，原四项检查仍全部通过。正常对照是exit3/phase6/指定暂停。依据 independent-tests/ 的实际argv、原始输出及 audit-cli-driver-gap.json。

**FACT 事实**：repro_r2.py 的同阶段用例捕获任意 execute 异常后仍仅凭发送数判断，不能证明恢复推进；本轮目录小修不改变这一原判据，仍交DS3补具体暂停/进展门。phase_crash_driver是正常exit0构造持久化边界的测试驱动，不是实际被强杀的进程；证据应按该范围命名。

**UNKNOWN 未知**：driver在完整_send_mode返回后退出，只覆盖阶段提交前恢复；更早“sends已持久化、round未保存”的领养分支仍缺真实跨进程边界证据。DS3-R3须在该确切断点补证，不能由现有发送数替代。

**FACT 事实**：metadata检查实际五次status均200，但测试未断言status/客户端SHA/实际结束标志，主要比较服务端发送前预写flags与hash形状。等价检查仅比较两边status/text相同，两边同500也符合；耐久等价JSON只有10个布尔值，缺逐对客户端status/size/hash。没有本轮实际500的证据，不把门缺口写成已发生错误响应。夹具生成重放与交付派生源逐字节一致，可保留；独立源审范围在 METADATA-REVIEW.md。

**UNKNOWN 未知**：真实本地Node→真实验证器/CLI的两请求关联、客户端收到字节的meta一致性、500/错hash/缺DONE拒绝，以及恢复失败不能算通过尚缺最终字节证据，由DS3-R3补证。

## leader直接小修：重跑目录隔离

**FACT 事实**：原repro_r2.py硬编码已结束DS3任务根，并在存在时递归删除；不依赖--tree/--out的新任务路径。leader另存 DS3-repro-owned-directory.patch：测试函数接收显式路径，main先核输出父目录属于D专属workspace，使用原子创建的唯一TemporaryDirectory，收尾只删除该自有子目录；旧路径完全移除，原测试expected不变。补丁与完整前后像在 CORRECTION.json。

**FACT 事实**：独立副本check/apply均0、后像匹配；修后r2原16项检查全部通过，旧根路径访问审计为0，相邻哨兵哈希不变，临时子目录清空。完整原始命令/输出/文件检查在 independent-tests/。这里只修目录生命周期，不声称CLI/请求合同已修，更没有写共享App或原封存。

## 当前派发与边界

**FACT 事实**：前轮DS1/DS2/DS4审查与小修完整保留为 PREVIOUS-REVIEW.md 及相关证据。当前六份提示词均在D盘使用独立入口，DS1/DS2仍按R4、DS3转R3、DS4仅收接收通知；本次不要求已在工作的会话因换路径重做已完成实验。

**UNKNOWN 未知**：early原三项语义、工具正在运行时取消、真实设备旧代晚帧、subagent status.json、512K语义开销、平板同包/手机/正式升级恢复与外部授权仍缺对应证据。interrupt-tools当前是工具成功完成后的follow-up截断子场景，不能以新名字关闭这些原项。134行编号、owner、expected和状态不改；文档功能仍属二期。

**FACT 事实**：本轮没有设备/ADB/真实模型操作；独立审查临时树只清理各自可证所属目录，原拒删与worker目录不碰，记录见 independent-code/ 和 independent-tests/ 的清理文件。派发包、F盘副本与ZIP的最终字节核验以 DELIVERY.json 为准。

**INFERENCE 推断｜复盘**：模拟数据与真实服务必须采用同一请求身份语义；测试成功必须验证出口及推进，不仅是副作用没有增加。AGENTS现有真实路径/回源/判据/临时目录规则已覆盖，无需再增重复永久规则。
