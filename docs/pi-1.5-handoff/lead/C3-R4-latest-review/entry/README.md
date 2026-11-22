# 实际 EngineService 诊断入口红绿验证

**FACT**：单个新增 Flutter 测试实际启动现有 Fixture，通过 LocalProcess.emit 发合法 JSON 帧，进入真实 EngineService._onLine／_c3Trace，再读取实际 `probe-c3-r3-rpc.jsonl`；使用 `--dart-define=C3_R3_TRACE=true`。测试未复制私有脱敏 helper，没有新增或修改产品 API。来源：trace_entry_test.dart、COMMANDS.json。

| FACT：组合 | 源文件身份 | 实际结果 |
|---|---|---|
| 已发布 trace-structured 基线 | EngineService `8fec6601…11b1e`；EngineLog `91889caa…bf80d` | 退出1：诊断 delta/path 与输入不等；实际发布事件仍与输入相等 |
| 最终 canonical 两文件 | EngineService `d6259617…37d61`；EngineLog `7d3dc6b2…abf62` | 退出0：诊断 delta/path、引号转义、反斜杠路径和前后空白逐字保持，发布事件也保持 |

**FACT**：两轮都生成11条真实诊断行，其中8个 raw 字段全部可解析为 JSON；三类固定 fake（sk 家族、Bearer、JSON api_key）均遮盖，结构化 api_key 变为 `***`；模型命令数均为0。实际输入和落盘副本仅含本测试的合成数据，没有用户数据或实际凭证。来源：baseline-result.json、final-result.json、两份 synthetic-trace.jsonl。

**FACT**：基线 red 来自诊断叶子改变，非 App 输入解析失败：基线和最终的 EngineService 发布事件都逐字保留原 delta/path。baseline.stdout 的失败断言为诊断 delta 相等判断，不以此定性产品故障。来源：baseline-result.json、baseline.stdout、trace_entry_test.dart。

**FACT**：测试使用单独 `entry-app/app` 副本及其 build cache；原冻结 App、root 的 diagnostic-fixed 和 canonical variant-files 未写入。基线由原 v2 两文件和已发布 trace-structured.patch 重建后核对完整 SHA；最终只叠两份 canonical 文件。两轮文件哈希前后稳定，canonical 完整哈希匹配。来源：run_entry.py、RESULTS.json、FINAL-VERIFY.json。

**FACT**：首次准备时 CRLF 源与 LF 补丁 check 不匹配，未运行测试；已保留 preparation-crlf 原日志。随后仅在新的独立副本将基线 EngineService 规范为 LF，check/apply退出0，并验证输出严格为已发布的 `8fec6601…`。这属于实验准备，不是产品红例。

**UNKNOWN**：本轮为诊断源码测试，未构建 APK、未操作设备，不能把最终源测试结果归给既有诊断 APK 或关闭手机 large、进程树和完整设备矩阵。

**FACT**：两个本轮审查根列于 ROOTS.json，未尝试删除，交 leader 收尾；Fixture 自建的两个 support 根已按原 teardown 删除并复读不存在。未对旧12个拒绝根执行写入或清理；对原证据的早先精确文件哈希回源为只读，没有用“未触碰”掩盖该读取。

复跑：准备冻结 C3 v2 App 与固定离线缓存，设置 run_entry.py 的 SOURCE 到该只读 App；脚本自动建独立副本、应用已发布诊断基线、跑同一真实入口红绿测试并校验最终 canonical。不要把这份测试加入正常发布包。
