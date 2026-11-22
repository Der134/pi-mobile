# DS-R-01 独立审核报告：DS3-R3（批次 1，2026-11-06）

**结论（建议，非批准）**：DS3-R3 可按其声明的“宿主侧测试工具与证据门”范围接收。我未发现 P0/P1/P2 阻断；发现 6 项 P3（1 项证据溯源、1 项计数口径、1 项摘要命名、1 项文档路径、1 项 seal 门语义、1 项反例覆盖），均不改变本轮 host 结论，建议由 leader 决定是否要求 DS3 在下一次修订中一并清理。我没有独立复现任何设备证据，因此本报告不关闭设备层、真实目视、真实杀进程、旧代晚帧、512K、subagent status.json 或 Android 模拟器任何一项。

**FACT｜交付身份**：DS3-after-lead16-R3 目录 120 个文件；SHA256.json 声明 118 个成员（fileCount=118），清单自身与 checks/SEAL-VERIFY-FINAL.json 为自排除项；清单文件 sha256=0d266b63f08dbe06346693c8666efb27d9ed5b4804d9db7b24f5d6c1a3a5398c。我用同一清单做了两遍全量读取：118/118 匹配、0 缺失、0 不符、1 个预期外文件（SEAL 记录自身），与作者声明一致。tests/verify_hashes.py 在我在 D 盘的交付副本上独立执行：118 文件、0 问题、0 未列文件、pass=true。

**FACT｜独立重放**：把交付整树复制到 D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8/repro/ds3-r3/delivery，执行交付自带 tests/run_all_r3.py --base <我的新 D 根>：exit 0、耗时 128.9 s、8/8 门 exit 0、9/9 语义门 true、allPassed=true。数量与作者声明逐项一致：R1b 14/14（6 defect）、R3 目标门 20/20、封存负例 37/37（realSubprocessCalls=0）、CLI 71/71（历史 41 + 新增 30）、真实两请求合同 9 客户端断言 + 9 期望全真、metadata 45/45、equivalence 16/16（10 对客户端字节）。重建三棵树的逐文件后像与作者/封存后像一致：R2 tree 778abdd6…、R3 tree c46e7190…、R1b tree（按 run_all 方法）69ffb03a…；9 次 git -c core.autocrlf=false apply 全部 exit 0。

**FACT｜补丁/文档保真**：DS3-R3-request-contract.patch（sha 198e4a00…，4 个工具文件）、DS3-R3-tests-narrow.patch（sha 4aeb871e…，9 改 3 增 1 删）、DS3-R3-docs-narrow.patch（sha 07a64a9b…，3 改 2 增 1 删）均只触 tests/tools/docs，不含 app/lib 或产品目录。我另做两链条复现：① leader DS3-repro-owned-directory.patch（sha e3ce813a…）对 R2 tests 严格 check/apply 通过，后像 a35a7f5b… 与 CORRECTION 一致；② 在该修正基线上应用 R3 tests 补丁，得到的 13 个测试文件与交付 tests/ 逐文件相等；③ R3 docs 补丁对 R2 docs 严格 apply 通过，5 个后像文件与交付 docs/ 逐字节相等（DS6-RUNBOOK-R2.md 被删除）。fixtures/* 与固定衍生值一致（faux-server-r2.mjs=931d38f6…）。

**FACT｜范围**：交付顶层无 app/lib/releases/APK；CHANGED_FILES.json 的 notChanged 明确产品字节与 assetVersion 未改。我的 pipocket 仓在审核期间 53 条 status 行不变；我没有任何 F 盘产品/作者目录写入。OPERATIONS 与全部 logs 中未发现 adb/设备命令；交付文本未命中 sk-/Bearer/JSON 凭证模式（0 命中）。

**FACT｜重点修复的同判据红→绿**：① 真实 Node loopback 四次请求（serial 1..4）样本喂入 R2 树验证器：真样本被错误拒绝（唯一失败 followup-row-bound-to-round；serial 3/4），旧同 serial 形状被错误 PASS；喂入 R3 树：真样本 PASS，旧同 serial/错轮/迟到旧行/反序/缺 follow-up/错 toolIds 全拒。② CLI 正例 K3 实际值 rows=2, waitedPolls=5, arrivalDeltaMs=336（有界等待生效）；三个 follow-up 缺失/错序负例均 BLOCKED/exit4。③ 两种恢复边界的 driver marker、身份、持久项、resume 到 PAUSED_FOR_VISUAL_REVIEW/exit3/phaseIndex=6/D-resumed-terminal 绑定 r01 均逐值断言；held 边界 roundsPersisted=0 且 adopted-from-persisted-send、resumeAdoptedSession 存在，committed 边界为 allowed。④ metadata 门以客户端 arrayBuffer 的 status/长度/SHA/结束标志与服务端派生行比对（45/45，6 个显式故障门）；equivalence 两边 200 + 客户端字节相等 + 10 对耐久记录（16/16，4 个故障门）。⑤ case-c early 仍为 FAILED/exit1，未 PASS，原 tool_started/image_kept/cancel_recovery 保持 OPEN。

## 审核范围与方法

1. 完整性门：交付 120 文件、清单 118 成员、两遍读取、bytes 与实际大小逐项一致、清单自身与 SEAL 排除项复读；SEAL-VERIFY-FINAL.json 的 handoff tree 摘要 d7ea28c1… 可由“118 成员 per-file 哈希的 json(sort_keys) 摘要”在我方独立复算命中。
2. 输入身份：按交付 INPUTS.json 逐个回源核验 37ae zip（37aeed0d…，43 成员，CRC/路径安全 OK）、R2 清单（17b33133…）、R2 双补丁、R1b 双补丁、FINAL16 六个夹具与两个历史参考哈希，全部匹配。
3. 补丁门：工具/测试/文档三条补丁分别以 git -c core.autocrlf=false check/apply；后像与交付声明逐文件比对。
4. 实现审查：通读工具补丁 4 文件全部 hunk 及重建树中的关键调用链（cases.py::_send_mode 写 fixtureRequest/sentAtMs；lifecycle_extra.py::_await_round_fixture_rows/_round_fixture_rows/K6 调真实验证器；expectations.py::verify_tool_started_truncation 新绑定块；fakeworld.py 逐请求 serial/延迟/故障注入；phase_crash_driver.py 两边界），并核 run_cli_suite_r2.py、repro_r2.py、两份 Node 检查、real_request_contract.py 的断言是否恒真/吞异常/异常算绿。
5. 反例审查：检查新门是否把“异常”或“缺失”当选通过；确认 repro 的 run() 把异常记为不通过、metadata/equivalence 的负数门为显式注入、CLI 无进展即失败；except Exception: pass、恒真 every(()=>true)、or True、assert True 均未出现在新增代码。
6. 历史不降级：把 R3 与原 R2 交付对比：CLI 原 41 项检查的报告/名称/expected 逐项相同且全过；37 负例名称/expected 相同（仅时间/temp 路径等环境字段不同）；repro 原 16 项 rejected/status 全同；metadata 原 9 项语义被更强客户端检查覆盖；equivalence 原 10 对保留为 10 个客户端字节对。
7. 独立执行与分层：真实本地 Node HTTP（真实 socket）> 真实 CLI 子进程（文件后端 scripted transport，SIMULATED）> 静态源码审查；三层均通过。未执行：任何设备/模拟器、真实模型、正式恢复。

## 逐项结论

| 层 | 结论 |
|---|---|
| 输入完整性（清单/文件集/哈希/双读） | PASS |
| 源码逻辑（工具/测试补丁与调用链） | PASS（无 P0–P2；6 项 P3 见下） |
| 宿主模拟（文件后端 CLI、负例） | PASS（独立重放） |
| 真实本地 HTTP（Node loopback） | PASS（独立重放） |
| Android 模拟器 host transport | 未运行（作者、我均未跑） |
| 实体设备 C/D/E、真实目视、真实杀进程、旧代晚帧、512K、subagent status.json | UNKNOWN，保持 OPEN/UNKNOWN |

## 发现（P3，均不阻断宿主范围接收）

- **DS3R3-P3-01｜runA 的 patchesTreeSha256 不可由最终交付字节复算**：checks/FINAL-CHECKS.json:15 记录 e20b65cc…，但三份 R3 补丁的 mtime 为 2026-11-06 13:14:05–09（runA 起始 13:08:41），即 runA 用的是补丁重新生成前的暂存字节；我用最终交付 7 份补丁按 run_all 方法复算不等于该值。影响仅限证据溯源；从最终交付字节独立重放 8/8 通过。建议：交付 runB（封存后）的 FINAL-CHECKS 或在 SEAL 里记录 runB 的 tests/patches 树哈希，并把现有 FINAL-CHECKS 标注为 runA staging 快照。关闭：该记录出现且其 patchesTreeSha256 等于由最终补丁复算的值。
- **DS3R3-P3-02｜realRequestChecks 计数口径与文档“18/18”不一致**：checks/FINAL-CHECKS.json:243 计 10（len(expected)，即 1 个 client 子字典 + 9 个红/绿期望键）；docs/REPORT.md:13 写“18/18 断言”，docs/TESTS-README.md:54 写“9 客户端断言 + 9 红/绿/负期望”。两者都可为真但单位不同。建议：统一成 assertions=18 或注明“10 组/18 条”。关闭：三处单位一致。
- **DS3R3-P3-03｜同一 R1b 树出现两种树摘要且未标方法**：INPUTS.json:29 记录 R1b 交付自报 0629addad…，checks/FINAL-CHECKS.json:24 记录 R3 重算 69ffb03a…（run_all 的 json.dumps(sort_keys) 方法）。两值来自不同摘要配方，逐文件哈希实际相等，故无功能影响。建议：注明算法或统一为一个权威值。关闭：文档/JSON 对同一树只给一种算法标注，或并列两值并标注方法。
- **DS3R3-P3-04｜REPORT 指向不存在的 cleanup 路径**：docs/REPORT.md:188 仍写 checks/cleanup.json；该文件在封存前合并进 checks/SEAL-VERIFY-FINAL.json 的 cleanup/errata 字段。建议：更新 REPORT 指向 SEAL 文件。关闭：报告路径与交付文件集合一致。
- **DS3R3-P3-05｜run_all 的 delivery-seal 门在清单缺失时仍为 true**：tests/run_all_r3.py:124-129 在 SHA256.json 不存在时返回 pass=true + note，:277 将 delivery_seal[pass] 记入语义门；因此交付的 runA FINAL-CHECKS 出现“delivery-seal: true + delivery not sealed yet”。暂存期合理，但门名易误读。建议：缺清单仅在显式 --allow-unsealed 时为预检通过，或把语义键改名 delivery-seal-present-or-staging。关闭：缺清单时该语义门为 false/N/A 且显式区分。
- **DS3R3-P3-06｜恢复门缺“失败模式反例”的落盘演示**：任务第 4 条要求“driver 提前失败、resume 在恢复前失败、无进展、错误状态、缺/错持久项分别必须使对应测试失败”。新检查以逐值断言实现（tests/run_cli_suite_r2.py:518/547，tests/repro_r2.py:202-212），按断言结构失败即不通过（INFERENCE），但未见把 leader 原反例（FOREIGN-RUN/错误 tag）或错误 marker 作为负例重跑并记录“必须失败”的证据；交付中检索不到该 FOREIGN-RUN 反例。建议：加 1–2 个显式负例（resume 前失败/错误 marker）断言“测试失败”。关闭：负例落盘且在新判据下失败。同类：metadata/equivalence 也未归档“旧弱门对同一样本误 PASS、新门拒绝”的对照，建议补一条（属任务第 7 条的完整落盘）。

*上述 P3 的机器可读字段见 FINDINGS.json；关闭条件即同判据复审方式。*

## 当前批次队列（本轮证据索引，不另立全项目进度权威）

| Worker | 收到/状态 | 本轮处理 |
|---|---|---|
| DS3 | DS3-after-lead16-R3 已到达（120 文件，12:15 前后封存） | 本轮已审；建议按宿主测试工具范围接收 |
| DS1 | 最新 DS1-after-lead16-R3（11:53），DS1-R4 未到 | WAITING_INPUT（未审 R4） |
| DS2 | DS2-after-lead16-R4 目录 12:51 出现，但截至扫描仅 38 个 raw/prior-round 文件，无顶层 REPORT/INPUTS/SHA256，不构成完成交付 | WAITING_INPUT（未审 R4） |
| DS4 | DS4-after-lead16-R2，leader 已条件接收 | 本轮不重审（不在“检查 DS3 工作”范围）；既往接收依据未推翻 |
| DS5 | 无交付目录 | WAITING_INPUT |
| DS6 | 无交付目录；无同冻结包设备证据 | WAITING_INPUT |

## 未审核 / 无问题分开

- 未审核：DS1-R4、DS2-R4、DS5 组合/恢复配对、DS6 同冻结包设备矩阵、DS4 重审；设备层全部。
- 已审核且未发现 P0–P2：本报告“逐项结论”中 PASS 的层；P3 已单列，不掩盖。

## 给 leader 的建议动作

1. 若接受 DS3-R3 的宿主脚本范围，建议在 leader CHANGELOG/接收记录中写明：仅 tests/tools/docs + host 证据；不构成设备通过；DS6 使用前仍需 leader 对脚本与最终包接收。
2. 6 项 P3 可作为 DS3 下一次窄修订的清理项，不要求重跑全部实验；P3-01/P3-05 涉及证据口径，优先修。
3. 继续等 DS1-R4、DS2-R4 完成交付与新 DS3-R3 之后的新材料；DS5/DS6 仍按 leader 冻结接收顺序推进。

## 边界声明

本报告是审核建议；最终接收/范围由用户与 leader 决定。我未修改共享产品、作者交付、派发包或 leader 记录，未提交/发布，未操作设备/ADB，未调用外部模型或计费接口，未读取用户凭证/会话正文。所有带输出探针在 DS-R-20261106130858-60f8 自有 D 根执行，归档后已按精确绝对路径删除并复读不存在（见 CLEANUP.json）。
