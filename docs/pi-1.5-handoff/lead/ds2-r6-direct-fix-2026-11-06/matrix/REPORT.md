# DS2-R6 矩阵证据复核与采集辅助

**FACT 事实**：只读复核了 R6 与其父交付 DS2-after-lead16-R4 的 `raw/device`，共 313 + 306 个文件；按目标长度查找未发现 47,965 字节的旧事件。逐个事件流、会话文件哈希与文字标记计数见 `checks/RAW-EVIDENCE-v3.json`。这个搜索范围不包括其他 worker 临时根、用户数据或整机，因此不能证明整机不存在该文件。

**FACT 事实**：R6 `checks/P10-mark-late.json` 记录遗失流的旧哈希为 `ae2f21252ce3788ba5a476c4546e1566061082668bc52f64b6ce2c0f5541ae9f`；同一摘要明确记载 `blocked=no-identity`。旧摘要不是原始事件，也未证明 mark 成功。R6 的 `events-20261106T184742.jsonl` 只有 fixture_start 和 session_start 两条，文件 sha256 为 `52740baf75dca12dfca8862a6a23519832256418907bf6f8b034b11eceed7d37`。

**FACT 事实**：多个不同事件文件复用 `run_id=ds2r4-proj-42072ce651`、相同 nonce 和 series_id；同样的 ID 不能独立区分运行。会话 JSONL 中可能出现工具名，但这些字符串不能替代同次未丢失的事件流及恢复证据。报告未将任何覆盖项提升为通过。

**FACT 事实**：原 `raw/tooling-r6/d12-send.py`、`d12-run.py` 存在可复现的设计缺口：复用秒级名称、向已封存的 R6 写文件、忽略设备命令退出状态、使用固定坐标或旧节点，以及只要存在一个无错误 mark 就设置 markGreen。不得将它们作为无人监控的设备执行入口。该结论基于对原始脚本的只读检查。

**FACT 事实**：新增 `tools/evidence_gate.py` 是不含设备命令的采集辅助库：每次建立独立随机目录、绑定调用者提供的设备和文件身份、以独占方式保存原始字节并回读；提供保守事件检查和输入框回读检查。其 `complete` 固定为 false，不能单凭该工具宣称设备测试通过。

**FACT 事实**：`checks/RAW-EVIDENCE-v3.json` 记录 12/12 宿主检查成功，包含对 R6 实际未完成事件文件的检查、对两次采集不覆盖的检查、以及基于 R6 实际界面树改造的受控负例；其中修改后的输入框数据仅为宿主测试，不是设备证据。任务自有 D 目录清理复读记录为 `checks/CLEANUP-RAW-EVIDENCE-v3.json`。

**UNKNOWN 未知**：D1 遗失事件是否存在于本次范围外，需要定位到同字节原件或用同一固定产品与夹具重新执行并立即归档。D2 需要实际 identity、与原 expected 对应的每一次 mark 结果、最终恢复以及同次运行的完整原始证据；D3 需要原始未预激活夹具的真实执行结果。本轮未操作设备，不能证明这些条件。

## 给设备执行方的接口边界

1. 在新的自有目录中调用 `create_attempt` 并绑定实际设备、包、APK 和夹具 SHA256；调用者另行记录进程 PID 与 starttime、会话和动作时刻。run_id/nonce 相同不能当作同轮证明。
2. 每次设备采集必须检查执行退出码，把字节以 `capture()` 立即保存；采集多次用多份文件，不能等长轮次结束后覆盖原文件。捕获异常时仍保存已有快照及失败记录。该库不调用设备，也不自动执行采集。
3. 使用最近一次成功取得且刚核实前台的 UI 树调用 `composer_readback()`；它只验证传入数据，不验证调用者提供的前台包及快照是否真实、新鲜。输入框为唯一、聚焦、目标包且文本逐字相等时才可继续；发送前重新核实前台与界面，不匹配即停止，不盲按坐标或用固定次数删除用户文本。
4. 拿到原始事件后 `inspect_events()` 只检查格式、连续序号并汇报工具条目。按原 13 行及原夹具逐项验证，不以 `isError=false`、单一工具记录或重复身份凑通过；同次绑定原始输入、事件、会话、APK、进程代及复原字节。

## 宿主重跑入口

通过项目 D 盘环境入口执行以下命令；输出路径必须是不存在的新文件：

```powershell
& 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd' python 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-r6-direct-fix-2026-11-06\matrix\tools\audit_and_test.py' 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-r6-direct-fix-2026-11-06\matrix\checks\RAW-EVIDENCE-new.json'
```
