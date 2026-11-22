# DS6-R1 接收与本会话直接修复

**FACT 事实**：R1 的十条文档/记录修订已独立回源；62 个受清单文件 + 清单自身，共 63 个，双读匹配。R0 36 行与 DS-R-05 20 行亦双读一致。十条修订可按文档范围接收，不以该接收替代设备采集。来源：independent/INDEPENDENT-REVIEW.json。

**FACT 事实**：DS-R-05 P3-01 的“62+1”计数在本记录统一；P3-02 所说的清理数据实际已在 R1 OPERATIONS 最后一条 detail 内，精确路径/77 文件/792251 逻辑字节/absenceReread 均可查。argv 占位符仍属历史信息缺口，不能逆推完整命令，但无需再造一次清理来凑日志。

**FACT 事实**：树哈希使用 UTF-8 的 Python json.dumps 默认格式：对 `{相对路径: 完整SHA256}` 按键排序，使用默认空格分隔符，再 SHA256。已回算 51 脚本与 13 tests，分别命中 c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5 与 f1132e05cf585c854324dee2e12657e3050bbd5d365410ee2375b61715bcac04；命令与实现见 independent/review.py。不得采用紧凑 JSON、不同路径集或改动过的 overlay 树冒充原树。

**FACT 事实**：原采集模板未运行过，源码却允许混计 APPLICATION 窗口、仅采样而不约束前台，且截图失败/尺寸不符不影响成功码。这些缺陷已在 independent/collect-preflight.py 另存修复并完成离线旧红新绿、真实 main 的受控 I/O、补丁 check/apply/后像校验。它只在 XML 精确包名节点、前后前台、真实 PNG、完整采集均满足时报告 MACHINE_READY_VISUAL_PENDING；目视和 Dart 语义不自动通过。

**FACT 事实**：本轮实际只读查询已发现平板 02888C1205441540 在线，前台 com.miui.home，另有 emulator-5608。本会话不操作该模拟器，不把历史“不可见”当当前事实；原查询见 device-current-20261106T082252067887Z/RESULT.json。

**FACT 事实**：现有 com.pipocket.pipoc.debug 归属未明，正式 com.pipocket.pipoc 保持不动。本会话另建新身份 UI 探针，全部设备证据继续按实际 source/APK/nonce 分列；临时 asset17/阶段 A 不能关闭最终组合功能。

**FACT 事实**：独立离线模板检查的一个自有 D 根清理被数字签名执行策略拒绝；删除未执行、未重试或换方式绕过。精确路径与原始拒绝见 independent/CLEANUP.json。它与原 worker 的历史留存分别记录；本次不是自动审批拒绝，不能改写归因。

**UNKNOWN 未知**：真实采集、目视、同页面本地状态往返是否通过，需要本会话后续实机记录；最终同包、手机与正式覆盖恢复仍需 DS2 接收及最终冻结配对。所有后续问题由本会话处理，不再向 DS5/DS6 派返工任务。
