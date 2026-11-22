# C1-R3 leader复核

**FACT（2026-11-05）**：本轮核对收到的736项文件全部匹配；134个编号唯一，R2→R3新增52个FACT_LOCAL，汇总为82本地满足、23部分、29未知。七个交付文件与R2逐字节相同。依据：input-verification.json、coverage.json、seven-files.json。

**INFERENCE（接收范围）**：可接收新增本地证据及沿用的产品候选，C1继续开放。依据是输入核对、下述独立复跑与报告保留的边界；本次没有独立重做全部82行的每个断言，后续反例可推翻对应行的接收结论。FACT_LOCAL只表示该行声明的本地范围，不能换算成移动端验收率。

## 独立复跑与回源

**FACT**：直接解包SHA256为65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c的W3资产，在全新系统临时目录复跑以下三组真实实现，退出均为0；记录于commands.json、summary.json和replay/。重跑入口为python -X utf8 verify.py <全新输出目录>，已有replay目录会拒绝覆盖；重跑产生的临时根记录于temporary-root.json，归档后按项目规则清理。使用隔离目录、假凭证及受控响应，没有真实模型计费请求。

| 探针 | 本轮独立取得的证据 |
|---|---|
| local-r3 | 8个增量解析输入组合；faux产生10个参数delta；真实SessionManager写失败后内存/磁盘回退，恢复写入与重新打开父链一致；2002项分支只开关一次文件句柄 |
| mcp-cli-r3 | 8条真实命令入口；项目限定、拼错参数、服务器建议、BOM读写；外部授权打开次数0，项目配置哈希保持 |
| sessions-r3-v2 | 28次受控模型请求；普通与MCP参数转换、非法参数不执行；工具顺序及系统更新；中日泰文与组合字符搜索两入口 |

**FACT**：覆盖表所有证据路径或通配表达式均能找到目标（evidence-paths.json）。这一检查证明路径可解析，不证明内容逐项充分。另回源抽查stream-state-r3、SDK类型红绿、重试及最终检查材料；C1日志中的analyze零问题与63/63可对上FINAL-CHECKS-r3.json。此次未重新运行完整App套件，也未构建APK；七文件没有变化，不把重复旧304次重放当新增覆盖。

## 已直接修正的轻度问题

**FACT**：17个已提升为本地满足的行仍以“本轮未取得足以关闭本行”开头，实际是沿用R2历史说明。已在C1-R3/COVERAGE-ROWS.json明确标为“历史R2”，并修正生成脚本，状态与断言范围不变。另4行所写非法输入tags为字符串one，真实冻结脚本及独立复跑均为数组[]，已校正描述及生成脚本。原件保存在before/，逐项记录见wording-fixes.json。交付清单仍736项，已重新计算受影响哈希；先前收尾检查材料作为原交付历史保留。

**FACT**：codemode README原补丁为48,462字节的整文件替换，语义修改只有参数schema提取及AgentTool泛型。已提供codemode-readme-minimal.patch（652字节），在固定官方归档上分别check/apply原补丁和最小补丁，结果逐行一致；最小补丁保留原LF行尾。SHA256为444b1c0b67c17614699e0582396c976a3fe0da058c12fc2d02df68093be82aca。依据：patch-equivalence.json、对应命令日志。应用时二选一，不叠加；它是SDK文档补丁，不是App或引擎产品修复。原C1归档补丁保留。

## C3组合必须补齐

**FACT**：本轮直接读取C3-R2/local-continuation/candidate-source.zip，归档SHA256为adc72efe5a7a885381da5a4fdcfd11fae3263da01d362ed4d5e3686c31f25c1a。其中chat_reducer.dart为426bf156e8ccffff887f5683caa9752fdf7148a6bc3a28bb09d184de3183d1c9；C1-R2/R3交付为24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391。该指定归档仍缺R2归并修复，见c3-candidate.json。

**INFERENCE**：绑定这份旧源码的设备证据不能证明R2/R3最终归并行为。此结论限定于上述归档；若C3随后已有新候选，先验新清单，不重复应用补丁或把较新工作回退。完整交接见C3-CONTINUE.md。

**UNKNOWN**：最终C1+C3/startup+C2组合、手机和平板运行、外部OAuth以及52行剩余断言尚未关闭。分别需要冻结组合后的实际检查/设备证据、授权服务完整链路及OPEN-ITEMS逐项所列输入和结果；C1-CONTINUE.md给出下一轮顺序。

## 收尾与复盘

**FACT**：原worker本轮临时目录复读不存在（worker-cleanup-check.json）；本leader自建目录按范围验证后清理情况见cleanup.json。没有操作旧审批拒绝目录、正式设备、桌面.pi或共享App；未提交git。最终交付复核见FINAL-CHECKS.json。

**FACT**：leader初次核对误用R2的final-files路径，实际为files；说明修正脚本初版遇到重复文本替换断言而停止，均在写交付结果前失败。修正路径及去重后完成，没有将这些检查脚本错误归为产品缺陷。

**INFERENCE（可复用教训）**：沿用旧证据时明确标记历史阶段，升级状态时核对输入描述；组合测试必须绑定实际源码。现有AGENTS §5.3、§5.5、§5.7已覆盖这些要求，本轮不新增永久规则。
