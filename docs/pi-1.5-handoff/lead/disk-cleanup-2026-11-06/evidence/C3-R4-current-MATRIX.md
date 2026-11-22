# C3-R4 v2 条件与结果矩阵

**FACT**：主包 SHA256 `c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`；使用 1440×3168 手机 `3B1647011PA00000`，隔离 debug 包和回环假服务。每行按证据范围标注，不将本地回放充作真机。原始截图、语义树、命令时间、服务请求及清理见列出的目录。

| 项 | 条件及结果 | 证据或缺项 |
|---|---|---|
| 历史取消反例 | **FACT**：R3 原帧修前 3→0，退出 255 | `device-replay-before.*`；原 trace 75/88/91 行 |
| 取消接线边界 | **FACT**：实际页面使用的会话入口测试 11 项通过，包含同步拒绝、RPC 未写入/拒绝/超时、确认及旧代 | `final-v2/tests.patch`、`final-v2-checks/runtime.stdout` |
| 手机取消图文 | **FACT**：A/B/C 各有对应 partial 和图像语义，卡片显示失败；每卡并非同时全屏 | `final-v2/phone-matrix/abort-review-*.xml/png` |
| 手机成功 | **FACT**：A/B/C 终稿和单图语义、各自 3.6/4.8/6.0 秒 | `final-v2/phone-matrix/success-review-*.xml/png` |
| 手机工具错误 | **FACT**：B 保留 partial/图；A/C 为成功终稿 | `final-v2/phone-recovery-and-cases/error-review-*.xml/png` |
| 同名不同 ID、倒序、重复终帧 | **FACT**：原帧和测试数据重放含 ID 和重复统计断言；**UNKNOWN**：页面语义树没有 ID，缺主包设备原帧绑定 | `duplicate-leader-probe-green.log`、`final-v2/tests.patch` |
| large | **FACT**：512000 字符参数、641425 字节响应，服务请求两次，第二次体内已有 A/B/C 的 tool result；185.17 秒未看到终稿，页面三卡运行中；**UNKNOWN**：具体卡住原因 | `final-v2/phone-recovery-and-cases/large-observation.json`、`large-result-*.xml/png`、`large-live-*`、`large-followup-tool-evidence.json` |
| interrupt | **FACT**：新装同一主包实际输入，服务 1 次请求，页面出现截断流错误 | `final-v2/phone-interrupt/` |
| 停止、重启、新请求 | **FACT**：手机停止前 pi PID 29844，停止后 UID 快照未见 pi，重启 PID 334，新请求成功终稿；日志 code 143 | `final-v2/phone-recovery-and-cases/*engine*`、`recovery-response-*.xml/png` |
| writer close、signal 和后代 | **UNKNOWN**：主包快照无 writer close、信号返回及全部后代退出的直接证据；需分开采集 | `trace-life-safe/phone-diagnostic-safe/engine-rpc-trace.jsonl`：诊断包 SIGTERM sent=true、code 143、writer close 成功；同步追踪会影响时序，非主包证明；6 条工具参数增量脱敏后格式无效，不能完整回放 |
| 旧代末帧 | **FACT**：可控入口测试覆盖旧进程代事件；**UNKNOWN**：缺主包手机真实旧代末帧观察 | `final-v2/tests.patch`；需设备帧及代际绑定 |
| 同代跨轮 ID 复用晚帧 | **FACT**：独立假设性探针可影响新轮次累计；**UNKNOWN**：真实协议是否可出现需原始帧 | `../lead/C3-R4-v2-independent-audit/edge.stdout` |
| 空回放目录 | **FACT**：无 RPC 样本时回放器按预期报错并退出 255；**UNKNOWN**：该结果不证明聊天输入框空文本拒绝 | `final-v2-checks/empty-replay.stderr`；需单独的页面或入口断言 |
| 输入区 | **FACT**：现有修复及点击测试纳入冻结组合和 runtime 70 项；**UNKNOWN**：本轮未补完整切会话交互矩阵 | `final-v2/tests.patch`、`final-v2-checks/runtime.stdout` |
| 002/039 图片像素、缓存冷/热 | **FACT**：原图/截图七点采样和颜色空间转换已记录；**UNKNOWN**：缩放、合成假设未验证，未形成像素判据或同条件冷/热工作量 | `pixel-probe.json`、`cache-source.json`；需验证实际缓存消费、像素管线和资源采样 |
| ai-014 分层流式资源 | **UNKNOWN**：有主包采样与流式页面，但未分别测增量解析、归并器和渲染工作量 | 需分层同条件设备采样；不声明提速 |
| 030 忽略 SIGTERM | **UNKNOWN**：缺受控忽略 TERM 的设备进程树和退出码 | 需隔离设备目录真实触发 |
| 前台委派 / 后台委派 | **UNKNOWN**：缺主包父请求、子任务、runner close 和后代退出的分别证据 | 需本地可控模型，记录 run ID/配置；不可伪造终态 |
| 父进程退出恢复、子进程终止 | **UNKNOWN**：缺父子进程树、信号、退出及恢复结果 | 需实际受控触发 |
| 生命周期 / 界面重建 | **UNKNOWN**：缺主包实机重建与恢复证据 | 需实际页面、状态和截图 |
| 缺 node / 不可写 / 空或损坏状态 | **UNKNOWN**：缺主包设备隔离条件和对应状态、进程、退出证据 | 只在本轮 debug 私有目录构造 |
| 六包、仅 subagents、无扩展启动与资源 | **UNKNOWN**：无同设备、固定版本的三组就绪时间、可编辑/切会话、堆和系统可用内存对照 | 需采每组时间与失败类别，不能统一调大超时/内存 |
| 平板 | **FACT**：v2 安装成功、拉回主包 hash 一致、3200×2136；**FACT**：目标无可点击语义节点，脚本停止并完成清理；**UNKNOWN**：关键用例未执行，系统提示未捕获 | `final-v2/tablet-recovery-and-cases/installed-apk.json`、`engine-initial.xml/png`、`failure.txt` |
| 真实模型 | **UNKNOWN**：本轮没有计费授权且没有发真实模型请求 | 需要用户明确计费授权与实际运行证据 |
| 交付 / 正式包 | **FACT**：本轮为隔离 debug，正式签名、覆盖升级和恢复归 W6-A | 用户授权和 `REPORT.md` |
