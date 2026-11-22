C3-R4 v2 独立审核：既有证据收口（2026-11-05）

**FACT 事实**：本次补齐报告只读取既有输出；未重新运行实验、操作设备、修改 C3 产品或原始证据，也未删除任何临时根。本报告引用的运行结果来自本目录原有 `commands.json`、`wiring.stdout`、`terminal.stdout`、`edge.stdout`；C3 自测摘要在下文单列。

**INFERENCE 推断**：v2 在本次固定输入的重复终态重放中解决了耗时重复累计，足以作为该本地问题的修复证据。依据是 normal、duplicate、reversed 三组均为 14.417 秒，以及带 `--assert-idempotent` 的命令退出 0；该结论的边界是固定源码与固定重放输入，不推及尚缺证据的 C3 整体验收。（来源：`terminal.stdout:1`、`commands.json:27-37`。）

**FACT 事实**：既有独立审核把候选源码归档绑定到 SHA256 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`，记录 600 个成员；相对此前候选，变化记录仅为 `app/lib/chat_reducer.dart` 和 `app/test/runtime/c3_abort_wiring_test.dart`。原审核脚本包含 ZIP 完整性、成员集合及这两项差异的断言；本次未重新校验归档。（来源：`source-check.json:2-6`、`check.py:8-16`。）

| 分类 | 既有独立验证结果 | 来源 |
|---|---|---|
| **FACT 事实** | 离线 `pub get --enforce-lockfile` 退出 0。 | `commands.json:2-12` |
| **FACT 事实** | `c3_abort_wiring_test.dart` 退出 0，输出 11 项测试通过。 | `commands.json:14-25`、`wiring.stdout:2-13` |
| **FACT 事实** | 终态探针使用 C3-R3 手机成功轨迹与 `--assert-idempotent`，退出 0。 | `commands.json:27-37` |

**FACT 事实**：11 项 runtime 输出覆盖实际 abort 入口保卡、无任务拒绝、未写入及被拒绝 abort 不标卡、timeout 待确认、切换时拒绝、重复 ID 不填入另一张同名卡、已完成卡不标 aborted、旧 generation 终态不改当前 reducer、agent start 前请求 abort，以及重试拒绝不抹掉此前未确认请求。这是该单个测试文件的结果。（来源：`wiring.stdout:2-13`、`commands.json:20`。）

**FACT 事实**：终态重放中 normal、duplicate、reversed 的 `toolSeconds` 均为 14.417，没有翻倍；每组均保留 A/B/C 三卡，每卡图片计数为 1，显示耗时分别为 3.6s、4.8s、6.0s。（来源：`terminal.stdout:1`。）

**FACT 事实**：edge 输出中，新 round 重用相同 IDs 的第一轮累计为 14.417，第二轮后总计 28.834；无 start 的同一终态重复输入保持 3.608、卡数为 0；reset 后再输入终态记录为 3.608。新 round 用例是将同一份 `frames` 完整输入两次。（来源：`edge.stdout:1`、`edge_probe.dart:12-26`。）

**INFERENCE 推断**：相同 IDs 在新 round 中可以重新计入累计，而本次重复终态不会再次增加同轮耗时；这是上述重放顺序下的本地结论。若最终设备收到不同顺序、不同 generation 的真实流，仍需对应帧与页面证据确认。（来源：`terminal.stdout:1`、`edge.stdout:1`、`edge_probe.dart:17-21`。）

**FACT 事实**：`late-prior-id-reuse` 的观察值为 before=14.417、afterOldFrame=18.025、final=28.834。脚本先重放上一轮，再输入下一轮首个终态之前的帧，随后人为插入一条逐字节相同的此前终态，最后输入剩余帧。（来源：`edge.stdout:1`、`edge_probe.dart:27-35`。）

**UNKNOWN 未知**：现有材料没有证明该“跨轮相同 ID、此前终态迟到并进入当前处理器”的顺序实际出现在协议或设备上。要判定实际发生，需要同一真实引擎运行中的两轮 ID、帧到达顺序、generation/接收边界和对应源码绑定证据；人工插入代码本身不提供这类发生证据。（来源：`edge_probe.dart:27-35`；本目录既有命令范围见 `commands.json:1-39`。）

**INFERENCE 推断**：`late-prior-id-reuse` 目前应登记为人工边界观察，不新增为发布阻断。依据是它来自人为排序，尚缺上述真实发生证据；若后续真实轨迹满足该条件，应按轨迹重新判断影响和处置。（来源：`edge_probe.dart:27-35`、`edge.stdout:1`。）

**FACT 事实**：现有 `commands.json` 只记录 pub、wiring、terminal 三条命令，没有 edge 命令退出码；`edge_probe.dart` 以输出观察值结束，没有通过断言。本报告因此保留 edge 原值，不补写“全部边界测试通过”。（来源：`commands.json:1-39`、`edge_probe.dart:12-37`。）

C3 自测摘要（与上述独立验证分列）

**FACT 事实**：`C3-R4/final-v2-checks/final-result.json` 记录 multi-six、replay-a、replay-a-v2、replay-a-fresh、replay-a-image、analyze、logic、runtime 的退出码为 0；同时保留 `empty-replay=255`，并记录 `source_stable=true`、`success=true`、旧重放输入文件数 162。这些是 C3 自测摘要字段，本次没有复跑或独立重建这些结果。（来源：`../../C3-R4/final-v2-checks/final-result.json:2-15`。）

**UNKNOWN 未知**：仅凭该摘要不能判断 `empty-replay=255` 是否满足其预期；需要对应输入、判据和原始错误输出。本报告不将该值改写为 0，也不据其自行判定 C3 通过或新增缺陷。（来源：`../../C3-R4/final-v2-checks/final-result.json:8,14`。）

**UNKNOWN 未知**：新收到的 C3 转述涉及 large 185.17sec 尚未完成、interrupt 未执行；本次尚未回源到对应日志，只列待交接。需要 C3 提供绑定最终包/源码的命令、完成状态、原始输出及所要求的设备证据后才能判断，不将消息中的时长写成完成或通过。（来源：本次 leader 转交的 C3 新消息；本目录 `commands.json:1-39` 未包含这两项运行。）

**UNKNOWN 未知**：C3 整体仍开放；本次可确认的是既有宿主 runtime 和固定输入重放，尚缺最终设备组合及上述未完成/未执行项目的完整关闭证据。本报告不代替其他 worker 的验收，也不宣布 C3 关闭。（来源：`commands.json:14-37`、`edge_probe.dart:5-8`；large/interrupt 的证据缺口见上一条。）

**FACT 事实**：本目录另有历史 C1 接续检查，记录 14 文件、`bad=[]`、覆盖 121/11/2、`scopeAccepted=false`；本报告只保留该检查当时的口径，不更新 C1 状态或代替 schema 后续交付。（来源：`C1-continuation-check.json:2-9`。）

**UNKNOWN 未知**：`temporary-root.json` 仅记录原独立实验临时根；本次没有检查其当前清理状态，也未执行删除，不能据此写“已清理”。（来源：`temporary-root.json:2`；本次文档收口范围见首段。）

**INFERENCE 推断**：本次可复用的审核原则是将真实轨迹重放、人工边界注入、worker 自测及待回源消息分列；目前没有新增足以提升为产品缺陷或永久规则的实际发生证据。（来源：`commands.json:27-37`、`edge_probe.dart:27-35`、`../../C3-R4/final-v2-checks/final-result.json:2-15`。）
