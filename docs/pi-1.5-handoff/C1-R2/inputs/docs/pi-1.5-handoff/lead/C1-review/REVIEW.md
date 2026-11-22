# C1-v1 leader 复核（2026-11-05）

**INFERENCE｜接收补丁为局部集成候选，C1 不关闭。** 原始帧、补丁与重放证据支持已测的中止内容保留逻辑；最终 Android 渲染、配置写回及其他逐行要求仍有缺口，足以推翻“全面兼容”的判断。

## 独立核对与重跑

- **FACT**：修订前 SHA256.json 的 1,894 项长度与哈希全部匹配，见 input-check.json。没有据此声称所有脚本和所有行结论均已独立执行。
- **FACT**：解压 a、a-v2、a-image、a-fresh 的全部 RPC 原始文件得到 162 条实验轨迹，每条 agent_end/agent_settled 均各一次；具备两种末帧顺序重放条件的轨迹合计可形成 304 次重放，见 raw-stream-check.json。交换顺序仍是兼容性测试，不是新增真实上游实验。
- **FACT**：本轮从共享 chat_reducer.dart 建立最小隔离副本，其字节与 C1/chat_reducer.before.dart 一致。C1 原补丁 check/apply 均退出 0，两结果文件与交付 files/ 逐字节相同。未重新执行完整 W3/W4 资产重建，见 patch-and-test-check.json。
- **FACT**：独立重跑四组原始帧，合计 304 次，均退出 0；本轮新增空输入保护后仍全部通过。只对所用归并器/依赖文件/重放脚本执行定向 analyze，退出 0。日志见 replay-*.stdout、targeted-analyze.stdout；这不是新一轮完整 App analyze/62 项套件。
- **FACT**：C1/logs/analyze-final.stdout 与 command.json 对应零问题/退出0；logic-final.stdout 与 command.json 对应62/62、退出0、357.769秒。该完整检查是 C1 的保存记录，本轮只回源核对，没有借用为本轮完整重跑。
- **FACT**：四个压缩案例的原始 transport 与 stream-entries 再计数一致：两种单摘要各2/1/0，两种分裂各2/1/1，合计14次主实验发送；栈分别命中 streamAssistantResponse、generateSummaryWithUsage、generateTurnPrefixSummary。见 compaction-check.json。预探针和种子发送不混算；本轮未重发这些协议请求。
- **FACT**：COVERAGE-ROWS.json 共134行，25行为FACT_PARTIAL，109行为UNKNOWN。这是C1提取的追踪子集，不是整个377条上游变更已通过的比例，也不能把25行部分覆盖称为25行全部关闭。

## 已修的轻度问题

**FACT**：原 c1_stream_replay.dart 对不存在匹配帧的空目录输出 replay cases=0 并退出0，见 empty-before.*。新增 replay-input-guard.patch 只加一条断言，空目录现退出255并说明无重放用例，见 empty-after.*；补丁 check/apply 均0，304次真实帧重放仍通过。该补丁必须叠在 C1-v1 原补丁之后，不改变 chat_reducer.dart 产品逻辑，不替换原补丁，不重复应用。

**FACT**：OPEN-ITEMS.md 漏列了覆盖表明确尚未关闭的真实 MCP OAuth 和真实照片/透明度范围。已补入 P-C.4、P-I.1，保留原覆盖表与原始记录；REPRO.md 已补重放保护应用步骤。改前文档/清单保存在 before/，修订后刷新 C1/SHA256.json。

## 剩余验收与职责

| 范围 | 状态与下一步 |
|---|---|
| 归并器 | **UNKNOWN**：现有304次重放主要覆盖单工具轨迹；多个工具同时更新/完成、成功终稿替换部分结果等还须以真实引擎捕获补证。没有发现即不预先重写，失败后最小修复。 |
| SettingsManager | **UNKNOWN**：须实际调用读改写入口验证普通/BOM、url/env/headers/未知字段保留及项目只读；引擎启动前后哈希不变不替代写回。C1提供专项，若涉及C4配置代码先协调文件范围。 |
| Android | **UNKNOWN**：C3集成最终候选后提供App EngineService真实pending/旧代清理及部分文字/图片像素可见性；C1协议客户端pending0不能替代。最终正式包验收仍归W6-A。 |
| 134行追踪 | **UNKNOWN**：109行未验证及25行部分覆盖须逐条列剩余断言、优先级、负责人和关闭材料，能本地受控执行的继续做；不以扩充UNKNOWN标签代替工作。 |
| 外部授权 | **UNKNOWN**：真实OAuth缺已授权服务/账户/回调及受保护工具访问；受控假token不代表真实登录。无授权先完成本地可执行项，不发未经授权的请求。 |
| 清理 | **FACT**：C1/CLEANUP.json记录旧临时目录删除被自动审批拒绝，原因仅blocked by policy；本轮未操作该目录。leader自建最小副本已清理，见cleanup.json。 |

**INFERENCE（分工建议）**：C1-R2继续用ChatGPT gpt-6-astra、xhigh，适合逐条协议语义和证据审查任务；DeepSeek v4.1 flash 1017可承担只读行号/计数/哈希对账，深度思考开启（若提供）。这是任务分配建议，无模型基准实测。

**FACT（复盘）**：本轮暴露的轻度问题是重放空输入也退出0；已按“没有证据不得PASS”直接修复。开放项清单应保留已知缺口，现有证据纪律足够覆盖，不新增永久规则。没有改共享App跟踪代码或原C1产品补丁。
