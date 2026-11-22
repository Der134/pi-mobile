# DS1 / DS3 及派发提示词第二轮审核

日期：2026-11-06。本轮针对上一轮交付与提示词补查；不声称全项目无缺陷。原封存文件不改，本目录提供新版派发文件。

## 新发现与处理

| 项目 | 事实与原始位置 | 处理 |
|---|---|---|
| 两轮success编号重复 | **FACT**：基线 `DS3/candidate/tools/ds3r1/cases.py:378` 以tag+mode生成case_id；新 `lifecycle_extra.py:237,303,367,410` 在D/E两轮均用success；基线 `device.py:615` 与 `state.py:75` 拒绝重复。真实第二轮入口的内存反例返回GateBlocked。 | **FACT**：已补入新版DS3任务。独立轮身份与同轮防重放必须同时成立，不能删除原门。未修脚本继续禁止用于设备验收。 |
| 工具身份及卡片内容漏检 | **FACT**：基线 `expectations.py:133–140,164–177` 只检查自身FINAL存在和工具ID后缀，未完整核工具名/参数/外来FINAL；真实verify_round内存反例可对错误工具名/参数及每卡混入其他FINAL返回PASS。E第二轮旧3+新3+重复旧A的7卡反例也能返回PASS；新 `lifecycle_extra.py:410–437` 使用集合比较，基线 `layout.py:248–249` 丢失重复数量。 | **FACT**：新版任务要求真实轮次/工具/参数/终态绑定、终稿互不串、卡片唯一性及数量硬门；允许对隔离基线工具做必要窄补丁，不以add-only限制保留旧缺陷。 |
| 进程与页面证据不足 | **FACT**：新 `lifecycle_extra.py:43–53` 对allow_fail的ps结果不核退出码，且以任意node/libnode子串匹配；`:381–408` 在进程身份未知时仍可仅凭页面文字返回stopped/started。E phases没有截图；D恢复后新一轮也无最终截图。 | **FACT**：新版任务要求真实所属引擎进程身份/退出/新代硬门，失败或未知不得通过；补D新轮及E终态截图暂停确认。仍不以这些证据自动证明真实旧代迟到帧拒绝。 |
| 240秒未隔离超时Future | **FACT**：两候选补丁只改test timeout，没有新增取消或收尾。`FINAL16/host.stdout.jsonl:106–111` 显示46超时后47立即在同进程开始并得到安装进行中；`DS1-after-lead16/checks/raw/perfile-leader_settings_closeout_test.stdout.jsonl:17–24` 同样发生。 | **INFERENCE**：若真实安装超过240秒仍可能级联污染。新版DS1任务补独立用例进程或超时即停且收尾门；最终完整套件和单例分别报告。240是否足够仍UNKNOWN，需要最终组合实跑。 |
| leader旧封存脚本不拒绝输入损坏 | **FACT**：上一轮 `seal-review.py:16–25` 写死originalHandoffsModified=false、deviceActions=0，仅双读本目录；`verify-handoffs.py` 收集mismatch但没有失败退出。脚本不能据此证明原交付未变。 | **FACT**：本目录verify-and-seal.py在封存前实核两份原交付固定清单身份及逐文件哈希，任一差异退出1；不写未经观测的设备操作计数。当前原交付和上一轮19个成员实际无哈希差异，旧门缺陷不等于交付已损坏。 |
| 精简提示词遗漏具体门 | **FACT**：v1 DS5/DS6任务未明确完整继承原任务，省略实际恢复APK、高版本/同签名、三处APK哈希、13工具/LSP/reset-canary及部分采集门；common又把16固定为唯一输入，未解释最终新冻结后的切换。DS4实际接口实现已有owner，仍是DS4-R1。 | **FACT**：新版DS5/DS6完整纳入原任务与DS4更正通知，开头明确新旧规则和阶段输入，明确只等实现/宿主接收而非等设备全关闭才冻结。没有把schema任务误报成无人负责。 |

**FACT**：上述前3项反例使用真实脚本方法与受控内存设备I/O；它们证明判据或调用合同有缺陷，不能当设备执行或App功能缺陷证据。复现代码与输出单独归档；执行者仍须对真实CLI入口补正负例。

## 小幅修正与验证边界

**FACT**：v1测试补丁注释保留了未实测冷热缓存归因，已另存为本目录 `tests-host-fresh-budget.patch` 和 `tests-host-first-save-budget.patch` 删除该归因。`TEST-PATCH-VERIFY.json` 记录严格按固定源码逐hunk上下文核对，两份补丁相对v1的非注释代码完全相同；括号修复和name=fresh范围保留。当前检查不是git apply、Dart执行或完整套件的新通过证据，最终执行者仍须check→apply→编译→运行。

**FACT**：本轮产出为新审核目录的文档、验证脚本和测试补丁，并在根CHANGELOG/TODO新增本轮进度与开放门。两份根文档原有字节均保留，记录见PROGRESS-CHANGES.json。没有运行设备命令，也没有重跑App完整套件。没有新建系统TEMP，不触碰旧被拒删目录。实际完整性复核见INPUT-VERIFY.json及SHA256.json。

**UNKNOWN**：settingsTransaction宿主调用绕过真实设置页面，不能证明首次保存期间页面提示、等待、失败后真实Future结束及重试行为；由DS6从真实页面补证。不把宿主90秒观察或测试240秒假定为UI等待规格。

**UNKNOWN**：语义label包含512K参数的设备开销与旧手机185.17秒未完成之间无确定归因；DS6应关联dump大小/时间、原始事件/进程/页面与内存。脱敏wire非可回放JSONL仍是已知边界，本轮不擅自修改产品脱敏或记录用户原始帧。

## 执行与关闭门

**FACT**：新版完整任务分别为本目录DS1-TASK.md、DS3-R1-TASK.md、DS5-TASK.md、DS6-TASK.md；旧版保留历史，派发用本版。DS2当前任务继续以固定16执行，DS4继续其既有DS4-R1接口任务。DS1/3可并行，DS5可核输入与准备；必要实现和宿主交付经leader接收后才冻结最终组合，DS6最终设备部分在冻结后补，不等待这些设备行先关闭。

**UNKNOWN**：完整九项schema消费者修复、lens Android13工具、最终同包平板/手机/正式覆盖与恢复、外部授权及最终完整套件仍需对应证据。只有平板当前可用，手机保持UNKNOWN。文档第二期的预览和明确发送模型仍保留。

**INFERENCE**：本轮更完整地列出了已知阻塞，不能推出没有其他问题；执行者的反例修复、独立复审及最终同包实测仍可能发现新缺陷。

## 收尾复盘

**INFERENCE**：旧负例通过不能证明新增场景受覆盖；集合去重会丢失重复卡证据；放宽超时不会取消真实Future；封存脚本应验证依赖输入而非写声明常量。现有AGENTS的回源、真实入口、失败不掩盖与证据纪律已覆盖这些要求，本轮不新增永久规则或修改长期记忆。
