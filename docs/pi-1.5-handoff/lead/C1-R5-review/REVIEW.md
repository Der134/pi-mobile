# C1-R5 leader复核（2026-11-05）

**INFERENCE（结论）**：接收ai-016、schema-007两行按限定范围修订为本地满足，C1继续开放。依据是原文契约、固定实现、既有真实路径证据及本轮完整基准记录；新反例、来源不匹配或阶段缺失可推翻对应判断。没有将此结论写成设备通过、全诊断预算通过或规范零差异。

**FACT**：独立逐项核对333项大小/SHA、ZIP CRC和331个归档成员，通过。134编号唯一，原编号、owner、original和requiredAssertionsVerbatim均保留；只变更ai-016部分→本地、schema-007未知→本地，统计121本地/11部分/2未知。依据：verify.py、manifest-checks.json、coverage-check.json、FINAL-CHECKS.json。

**FACT**：ai-016的17份源码成员回固定官方和W3归档逐字节匹配。四种有界片段分别有telemetry、Mistral、pi-messages、Radius实际入口证据；pi-messages的真实HTTP/GC已在上轮leader独立复跑。本轮没有再发HTTP或运行GC。原诊断实现保存完整message/stack，并不否定仅保留有界details时大原文可释放。整个诊断总预算另列UNKNOWN契约，未截断堆栈或改产品。

**FACT**：Linux结果含conformance、speed、speedNoEval、setup、memory、size六段，均有非空结果，退出记录0；2949个原源码文件的expected/actual记录一致，依赖锁和机器信息已归档。规范部分重新汇总为4204/4213，9差异保留。Windows失败和Linux成功分列，未以Windows前五段当完整成功。依据：benchmark-check.json及R5/benchmark-platform原始日志。

**INFERENCE**：上述材料支持“固定官方比较入口在记录环境完成”的本地结论。它不支持移动端提速、稳定排名或跨平台性能结论；共享机器和重叠运行的限制已披露。没有再耗时重跑完整benchmark，也未新增App检查或构建。

**FACT**：剩余13行分别是C3设备/渲染/进程4行、C4实际配置消费2行、外部授权4行、ARM32/macOS2行、schema支持范围1行。schema支持范围属于需明确的验收条件，不应统称为等待外部设备。原编号和完整条件仍在R5/OPEN-ITEMS.json、INCREMENT-15.md。

**UNKNOWN**：schema-001的固定9项支持限制是否被本次迁移接受，仍缺明确范围接受或相应上游修复验收。固定上游有限支持、实际消费者可传任意schema及可能的误拒/漏拒已记录于R5/schema001/SCHEMA001-SCOPE.md。本轮没有代用户接受，也不为清空计数扩写验证器或内容解析器。

**FACT**：R5已有完整平台任务包、OAuth用例与C3/C4交接，见benchmark-platform/PLATFORM-TASKS.md、oauth/OAUTH-CASES.md和CONSUMER-HANDOFF.md。没有发现需要改写这些交付的已证实错误，本轮不制造额外改动。NEXT.md提供接续步骤，复用原包而不重新派一轮纯本地补证。

**FACT**：R5还引用了较新的C3-R4候选及其检查；这是C1回读，不能当成本leader已验收C3。旧C3-R3取消反例仍是历史事实，后续应先独立核对C3-R4修复及设备结果，不能重复向较新候选叠旧补丁。

**FACT**：本leader未修改共享App、产品或R5交付，没有建新临时根、操作设备或提交git。旧Windows清理审批拒绝目录未读取或重试，Linux删除归因仍按worker记录为UNKNOWN。本轮不声称清理完成；最终文件复核见FINAL-CHECKS.json。

**INFERENCE（复盘）**：范围明确后收尾已有本地验证，避免循环增加相同实验；执行成功与性能/规范/设备接受分开。现有AGENTS已覆盖这些要求，不新增永久规则。
