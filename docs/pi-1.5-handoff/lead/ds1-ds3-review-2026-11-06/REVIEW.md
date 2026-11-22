# DS1 / DS3 独立审核与后续门禁

日期：2026-11-06。仅审核 FINAL16 的两份交付；DS2 尚未交付的部分不预判。

## 决定

- **FACT**：`HANDOFF-VERIFY.json` 中 DS1 的 182 个清单成员与 DS3 的 483 个清单成员均双读无差异。DS1 目录共 184 文件，除清单自身另有 `checks/SHA256-VERIFY.json` 不在清单；其 SHA256 为 `df12d614cc032c2d4ce64f2f64c676f3e6eb16b71c7f1a79707039c4d9f770b3`。DS3 共 485 文件，清单自身及 `checks/SEAL-VERIFICATION.json` 按清单声明排除。DS3 报告 482/482 与 483 条清单不一致；以本轮逐项复算为准。原封存不改。
- **FACT**：DS1 有两处测试补丁小错误：首保存补丁缺 Dart 结束括号；另一补丁以 `kind == 'fresh'` 扩大到了非目标坏清单场景。leader 已在本目录另存修正版，原件未改；两者对固定源码所需文件各自 check/apply 与 Dart 语法检查通过，证据分别见 `DS1-PATCH-CORRECTION.json` 和 `DS1-BUDGET-SCOPE-CORRECTION.json`。
- **INFERENCE**：可将 240 秒作为最终组合宿主测试的候选等待预算，以减少耗时较长导致后续用例互相污染；前提是 DS5 用修正版对最终字节跑完整原断言并单独保留 120 秒观察。240 秒不是设备产品性能指标，也不抹去原失败。
- **INFERENCE**：DS1 的关闭 staged 文件逐项 flush 的产品 RFC 暂不采纳。现有进程中断测试未证明断电时资产文件与标记的持久顺序；缺少可验证的掉电恢复及文件完整性证据，若实际持久性证明充分可重新评估。
- **FACT**：DS1 报告第 17 条的 120,018 ms 是单项耗时，不能作为全套相对起点；需按原始事件重写相邻时间。533/90087 约 0.592%，缓存冷热标签和删除归因仍需原始证据；`checks/EXTERNAL-DELETION.json` 本身显示 `rebuildNeeded=false`，不足以单独证明外部删除和重建。
- **FACT**：DS3 的 large 原始记录 555 行、6,733,987 字节，包括 1 条 RPC 响应与 554 条事件；宿主结果只证明该被测链路，构造的 widget 组合不等于完整 App 或设备页面。手机 185.17 秒未完成原因仍需设备证据。
- **FACT**：DS3 Case C 真实 `c_accept()` 在三张运行中、无图的卡与会话绑定失败的内存反例下返回 PASS。`lifecycle_extra.py` 的超时路径还可能把最终快照当稳定终态；C 缺同会话后续成功轮；D 在 HOME 前缺即时前台核验；E 首轮结束后才重启，未证明真实旧代迟到帧。详情及位置见 DS3-R1 提示词。
- **FACT**：Case C 要求的断流标志与原始 response，与 FINAL16 `stage-tablet-fixture.py` 的脱敏日志不兼容；应补充可核验的派生元数据，不记录原始用户请求或凭据。
- **INFERENCE**：DS3 原新增 C/D/E 暂停用于设备验收；先修脚本并对真实入口执行反例，再由 leader 审核；原有设备用例也须按既有门单独审核，不能因为此处停用新用例而推断通过。
- **UNKNOWN**：最终组合的完整宿主结果、九个 schema 反例的真实消费者产品修复、DS2 Android lens 结果、平板与手机验收、正式升级和恢复均需各 owner 的最终字节证据。

## 修正件

- `tests-rfc-closeout-first-save-budget-fixed.patch` SHA256 `f131a670f9e1addbdbcb1a656b297ebc5cd65bb1ffc24f9dc3399e357cc2dbd0`。
- `tests-rfc-first-save-budget-narrow.patch` SHA256 `afbd3b29970ad3ce6ffedaf5bf1e76de5cb02bc01dfbb21999229ab3b911c314`。
- 两件仅是隔离测试补丁，尚未用于完整最终组合；不包含产品性能或持久性变更。

## 执行顺序

DS1 补证及 DS3-R1 可并行；DS2 继续其已派任务；DS5 可先审输入和准备集成，但等 DS2、schema 修复及其余必要交付经审核后才冻结最终候选；DS6 可按既有安全门准备平板和采集链，设备最终验收等待 DS5 最终冻结包及相应脚本审核。是否可用手机须当轮核实，不由平板结果推断。

## 可复用教训

补丁可应用不等于可编译；测试超时与真实安装耗时要分别报告；新设备脚本必须跑自己的正反例；终态判据须将会话绑定、卡片状态和稳定性纳入硬门；可观测元数据应与脱敏夹具契约一致。
