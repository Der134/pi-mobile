# C3-R4取消接线独立只读审核

**INFERENCE（结论）**：本次未发现阻止“取消后三卡保留修复”作为集成输入的新增BLOCKER。实际入口的11项专项独立通过，补丁及主包手机记录支持该限定修复；C3整体不关闭。另有1项P2遗留缺陷：重复终态会重复累加工具耗时，尚未实现统计幂等。此结论可由新页面、代际或请求失败反例推翻。

## P2：重复tool_execution_end导致累计耗时翻倍

**FACT**：对C3-R3设备success真实帧，用C3-R4最终reducer重放，正常toolSeconds=14.417，重复每个tool_execution_end后为28.834；三张卡的终稿、图像数量及各自耗时保持正确。启用累计幂等断言退出255，见terminal.stdout、duplicate-assert.stdout/stderr及duplicate-assert-command.json。复跑入口terminal_probe.dart，放到独立候选app根运行，参数为原success trace路径，可加--assert-idempotent。

**FACT**：同一探针以旧C3-R3 reducer对照，也得到14.417→28.834，且旧版还会把C卡耗时误填成B卡值；新版已消除串卡，但未消除累计统计重复。证据：terminal-prior.stdout。没有把这个遗留问题归因为本轮新增。

**FACT**：源码chat_reducer.dart:724–744在每个末帧有durationMs时调用usage.addToolDuration，随后_fillToolResult按ID忽略重复内容。后者去重未覆盖前者。现有duplicate end专项检查卡片内容和图像，没有断言usage累计值。

**INFERENCE（建议）**：后续按当前轮次/工具ID的首次终态决定是否累加，保持先message_end再tool_execution_end仍可补实测耗时；新轮次复用ID必须重新计时。增加正常、重复、倒序、新轮次用例，不能只把durationMs移除来掩盖重复。本次只读审核没有修改产品。

## 独立复跑和边界

**FACT**：收到的最终源码ZIP SHA256=d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e、主APK=eec9bcfbe5175984016d3f56e28306b2e2fac609e6a1ca25d0bfcd00fdd0a771、诊断APK=b2c324a39e1f594679ae9a1e8dc02db99468291507a46a33750c2cef45619ce6；三者SHA和ZIP CRC独立核对通过。源码600项。依据：inputs.json。

**FACT**：在全新系统临时副本，以固定锁offline/enforce恢复，锁字节恢复为原值；独立运行test/runtime/c3_abort_wiring_test.dart，11项通过退出0。该测试调用页面_stop所用同一个abortChatRun入口，经真实SessionManager/EngineService测试边界消费事件，没有在reducer测试前手动补mark。依据：commands.json、wiring.stdout及wiring.stderr。没有构建APK，也没有操作任何设备。

**FACT**：产品/测试两补丁在旧R3源副本分别check/apply成功，5个结果文件与最终R4归档逐字节匹配，见patch-check.json。semantic-diff.txt为源码语义阅读辅助；原补丁包含大量行尾造成的整文件上下文，未修改原产物。

**FACT**：同步无任务/切换拒绝发生在beginAbortIntent之前；未写入或明确拒绝撤销本次意图；超时保留未知意图而不强制标所有卡中止；重试拒绝能恢复前次未确认意图。settled仅对仍运行的选中卡应用中止，不将此前已失败或完成卡误标。11项专项覆盖这些分支、旧generation、ID重复终态及下一次运行，原逻辑六案/304次、analyze/63和runtime70的归档结果已回读，本次没有再次批跑完整套件。

**INFERENCE（语义边界）**：取消后原帧以isError结束的卡保留“执行失败”，因为没有逐工具取消归因字段；这避免误标，但不是“所有用户取消工具均灰色已中止”的证明。若产品要求逐工具准确标中止，需单独确定依据和字段，不能仅凭整个run aborted覆盖已完成/已失败卡。

## 手机证据及未关闭项

**FACT**：phone-abort-recovery-simple与phone-matrix的installed-apk.json均记录拉回包与主APK同SHA。四份abort-review XML合计能定位A/B/C参数标签及各自partial、图像语义和15.5s；XML本身没有工具ID，不能单凭它证明协议ID关联。本轮目视abort-review-0.png可见图像及工具卡区域，截图与XML顺序采集，不声称同一时刻全三卡同屏。索引见phone-ui-evidence.json。

**FACT**：phone-matrix有success/error/large/interrupt各自观察、原始UI及服务端目录；服务端新增请求分别2/2/2/1，seenRunning除error外为false，不能据这些标记证明全部流式中间态。failure.txt在navigate_engine寻找“重命名会话”失败处退出，尚未到实际停止引擎调用。这是导航采集失败，不能写成引擎停止失败或停止恢复通过。

**UNKNOWN**：主包正常停止/重启恢复、writer close、全部后代、生命周期、subagents、慢启动/内存、平板和最终正式恢复仍需逐项运行材料；本次没有争用C3手机或C4平板。诊断包尚未上机，不能当主包已有诊断帧。

## 收尾

**FACT**：本次只在此独立审核目录输出文件及新临时副本执行；C3产物未写入，审查前后冻结文件哈希见FINAL-CHECKS.json。临时根清理状态见cleanup.json，旧审批拒绝目录未触碰。未提交git，也未修改共享App。

**INFERENCE（复盘）**：终态幂等应分别核对卡片数据和累计统计；实测证据和采集失败分开解释。既有规则已足够，无新增永久规则。
