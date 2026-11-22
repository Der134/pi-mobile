# PLAN：DS3-after-lead16 执行计划与逐步验证（事后固化）

**说明（FACT）**：本文件在收尾时按实际执行顺序固化；开工时的假设、步骤与每步验证方式已在会话内先行确定并据此执行，OPERATIONS.jsonl 与各 evidence COMMAND/CHECKS 是原始轨迹。没有为了“看起来先有计划”而重排事实。

## 假设（ASSUMPTION，影响面已注明）

- A1 FINAL16 源码可用离线 pub 在宿主运行 runtime 测试；被证伪则宿主回放不可做，需交 leader 补构建条件。结果：成立（pub get --offline exit0）。
- A2 固定 C3-R4 faux 响应生成器与 probe 扩展可直接配 FINAL16 asset16 引擎（同 pi 1.5.0）；被证伪则改用自产夹具并记录差异。结果：成立，服务端 2 请求/3 卡通过。
- A3 宿主事件流可喂真实 ChatReducer 得到与设备同语义的三卡；被证伪则先定位层。结果：成立（A 参数 512051 等）。
- A4 页面级语义需真实 ChatPage；若无法注入 reducer，则用产品卡片组件按 ChatPage._render 组合，明确标为 widget 层。结果：按后者执行并标注边界。
- A5 设备新案卷可 add-only 叠加到 sealed direct 脚本；被证伪则不交付可执行脚本、只交缺口。结果：成立（apply-check/apply 通过，sealed negatives 仍 37/37），但设备未执行。

## 步骤、验证与结果（FACT）

| # | 步骤 | 验证方式 | 结果 |
|---|---|---|---|
| 1 | 读 AGENTS/PROJECT/TODO/MEMORY 及直接前置 FINAL16/DS3/C3-R4 证据 | 回源文件并记录哈希 | 完成；见 REPORT §1–2 与 INPUTS.json |
| 2 | 验 FINAL16 zip 全哈希/ZIP 完整性/成员安全并解至自有系统 TEMP | python zipfile + 622 文件逐哈希 | 通过：622/622 与 SOURCE-BEFORE-BUILD.json 相符（checks/source-extraction.json） |
| 3 | 验 pi.tgz/npm.tgz/engine_manifest 固定哈希 | sha256 | 全部相符；asset16/1.5.0 |
| 4 | 解 pi.tgz 并验证 CLI 可执行 | node cli.js --version | 1.5.0 exit0 |
| 5 | 验已封存 DS3 direct 脚本成员与自检 | zip 成员逐哈希 + python -m ds3r1.cli negatives | 42/42 相符；negatives 37/37 exit0（checks/sealed-direct-scripts.json） |
| 6 | 复原宿主回放：真实 Node→EngineService→SessionManager→ChatReducer，固定 HTTP/SSE 夹具，512000 参数 | PIPELINE-RESULT 断言 3 卡/各 FINAL/各图/toolCallId 绑定/无迟到/源码稳定 | 通过：settled 13.687s、555 帧、A 512051（evidence/host-large-secondrun） |
| 7 | 逐段计时：首帧/参数拼接/解析/工具开始-更新-结束/终稿归并/图片持有 | stageTimingsMs/eventCounts/reduceMicros | 见 REPORT §3；解析证据=wire 帧数经实际 EngineService 解析为事件计数 |
| 8 | 页面布局/语义 | 真实 wire 重放→产品卡片组件→800×1280/1600×1000 布局+语义 | 通过：无异常/无重叠/18 语义节点；标注 widget 层（evidence/host-layout-fourthrun） |
| 9 | 取消/断流/停止重启/后台恢复宿主场景 | 每场景终态断言 + 后续新轮不串 + 旧代 stamp 拒绝 | 4/4 通过（evidence/host-lifecycle-fifthrun） |
| 10 | 设备脚本准备：断流/后台恢复/旧代帧新案卷 | add-only patch + apply-check/apply + 后像哈希 + sealed negatives 回归 | 通过（checks/device-script-additions.json）；未上机（UNKNOWN） |
| 11 | 交 DS6 本地 faux/时限/原图要求；交 DS5 窄增量 | DS6-RUNBOOK.md、DS5-NOTE.md | 完成 |
| 12 | 交付包：报告/输入/变更/操作/检查/开放项/补丁/哈希；清理自有 TEMP | 非自包含 SHA256 双读；TEMP 原生清理尝试并记录 | 完成；见 REPORT §9 与 OPERATIONS.jsonl |

## 失败即保留（FACT）

host-large-firstrun（我的模板编译错）、host-layout-firstrun/secondrun/thirdrun（导入/回放/上下文错误）、host-lifecycle-firstrun..fourthrun（默认 30s 超时、abort 断言过严、裸 reducer 重复块、恢复后比较错）均保留原始 stdout/stderr 与结果 JSON；最终绿轮单列。没有删除失败项、放宽 expected 或改载荷。
