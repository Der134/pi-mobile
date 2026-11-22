# DS1–DS4 新交付接收审查（2026-11-06）

## 接收决定

| 交付 | 接收范围 | 仍开放的门 |
|---|---|---|
| DS1-after-lead16-R1 | **FACT**：原始事件重算、跨探针比例、冷热缓存与删除归因降级、真实超时Future污染实验可作为局部证据；123个清单成员双读一致。 | **FACT**：隔离入口无失败退出、允许空/多用例，未证明真实硬超时及自己后代收尾；入口不能交DS5作通过门。 |
| DS2-after-lead16-R1 | **FACT**：82个清单成员双读一致；真实会话的13个工具名共20个结果，8个工具至少成功一次、5个只有错误；真实诊断及defer/suppress字节变化按原样接收。 | **FACT**：AST CLI发现失败、workspace/索引/review graph、动态激活及最终restore/settled缺口未关闭；1536MB堆+4GB模拟器不证明手机默认稳定；最终夹具缺耐久后像。 |
| DS3-after-lead16-R1b | **FACT**：468列明成员+清单=469文件，双读一致；双补丁重建51文件后像匹配。部分旧漏检已修，宿主CLI是SIMULATED证据。 | **FACT**：断流未知转PASS、同阶段恢复新轮、超时后接受、旧PID仍活、截图后换卡等仍有漏洞，暂不将新C/D/E交DS6作验收。 |
| DS4 run2-20261106-0525 | **FACT**：210列明成员双读一致，3个元文件按scope排除；实际运行模块/源码传递链及82成员bundle、43 schema+4本地模块范围可作DS5条件接入输入。 | **UNKNOWN**：真实SDK调用与类型消费、原1/2注册表机制和具区分力的registry更新测试仍需补证；条件接入不等于全接口/设备或发布通过。 |

**FACT**：完整清单哈希、成员数与排除文件见INPUT-VERIFY.json；原封存均未改。DS4原Strict六文件在前序DS4-after-lead16-R1/tests/typecheck可回源匹配，不是丢失。资产16本来不含d.ts，因此不能把未新增d.ts称为本轮旧声明残留回归。

## 已直接处理的小问题

**FACT**：DS1另存退出/筛选小修候选Run-IsolatedHostCase-exit-fix.ps1和DS1-exit-gate.patch：拒绝空筛选、完整名称锚定、断言实际一个业务用例、按失败/超时返回非零。Parser零错误，空筛选实际exit1且在启动Flutter前拒绝，见DS1-EXIT-FIX-CHECK.json。其全局Dart PID差集、taskkill结果和真实后代终止仍需DS1-R2补齐；本候选不作为隔离完成证明。

**FACT**：DS2将callId6/16/18汇总中TS6133从advisory纠正为该原始响应中的blocking，两规则均属blocking（details为totalBlocking2/totalErrors2/totalWarnings0/totalAdvisories0）；另存MATRIX-SUMMARY-corrected.json与DS2-SUMMARY-CORRECTION.json。原raw未改。lsp_navigation结果实际为documentSymbol fallback，不能称原definition请求成功。

**FACT**：DS1 checks/SEAL-FINAL.json绑定旧aggregate/字节总量，不能作当前清单的最终核验凭证；当前本轮逐项复算通过。DS2 CHANGED_FILES写只排除清单自身，但实际还排除POST-SEAL-VERIFY；此处按实际scope更正。DS1首次删除失败仅留重建自述，无原始stderr/审批回执，不归因为占用或审批绕过；当前不存在与当时失败原因分别记录。

## DS3 必须返工的实际判据

**FACT**：本轮repro-ds3-r1b.py从37ae基线及双补丁内存重建并逐项核51个后像，真实方法调用复现：无标签/图片且错误arguments的断流轮仍PASS；旧PID200仍在ps表但已非App子进程，e_cycle仍返回stopped/started。见REPRO-DS3.log。这是受控脚本漏检证据，不是Android App实测。

**FACT**：其余回源漏洞：cases.py:223–235在同发送阶段已有sent记录后分配新轮；_terminal:471–478超时仍返末快照，_accept可接收；C4存stable.cardHashes而_reobserve读外层cardHashes，跳过换卡比较；E7只核PID未核启动身份；reds-after原R1因缺记录、R6因AttributeError提前失败，不能把任意异常当原判据绿。原running/binding及重复卡的后像实际已拒绝，不误报这些原例仍然通过。

**INFERENCE｜leader裁定**：历史早截断会话的空arguments/no toolResult只能支持狭窄传输截断观察。原“工具已启动/图片保留/取消后恢复”的门保持OPEN，不能由新契约自设UNKNOWN再整体PASS关闭。DS3-R2要分清场景并保留原expected；缺必要字段应输出OPEN/BLOCKED等非通过结果。

## DS4 条件接入边界

**FACT**：新bundle真实绿例12工具/13本地faux调用和旧11回归帧数量与日志一致；共享参数对象+registry更新的实证仅来自direct模块，真实bundle四工具parameters由JSON展开为不同对象，报告不能称其证明共享对象交错/更新。

**FACT**：probe_modules.mjs:48–54的更新测试存在碰撞：旧string validator在coerce:true时也能接受7并拒对象，所以现有pass不证明用了新number registry。须补更新后text拒绝及7输出类型为number等能区分新旧的原断言。显式registry分支源码确绕过缓存，当前是补证缺口，未据此断定产品runtime坏。

**FACT**：coding-agent 96→91为相同离线环境的差异，91中87为TS2307，其余有auth-storage TS2722/TS2322、PlatformPath TS2694、cross-spawn TS7016，不能概称全是生成JSON缺失。完整SDK实际createAgentSession/工具override运行未覆盖；DS4-R2补实际消费、类型及准确基线说明，不用声明“整体tsc通过”。

## 执行顺序与边界

**FACT**：本目录DS1–DS6.md是本轮完整续做提示词，分别保留前次完整任务并在首部覆盖已接收/返工范围。DS1/2/3/4可独立推进，DS5可条件接入DS4运行字节做隔离集成；正式冻结须列清未闭项，DS6阶段B等待最终包与合格脚本，不能形成设备先关闭才冻结的循环。

**UNKNOWN**：同包Android/平板/手机、默认内存稳定、完整13工具/恢复、schema实际SDK范围、正式签名覆盖与恢复仍缺对应证据。只用平板条件；无真实付费/授权证据不提升。134行编号/owner/status保持原表，接收只新增证据。

**FACT**：审核命令均经AGENTS §5.8 D盘环境入口；本轮无设备/网络/真实模型调用、无共享产品改动，没有新建需递归清理的工作树。制作验证器首次不识别DS3直接映射清单，修正格式后全量复核；反例首次严格上下文比较遇原CRLF，改为逐行内容核并保留最终逐字节后像校验后复现成功；不隐藏这些审核工具失败。

**INFERENCE｜复盘**：清单匹配不等于判据有效；任意异常不等于原红例已修；coercion会让不具区分力的测试假绿；局部UNKNOWN不能被总PASS吞掉。现有AGENTS已覆盖这些证据纪律，本轮不改永久规则或长期记忆。
