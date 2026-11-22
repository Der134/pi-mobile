# DS1 R4 接收收尾记录（receipt pi-1.5-ds1-r4-receipt-20261106）

**FACT 事实｜性质**：本目录是 DS1 对 leader“R4 范围接收与收尾”通知的**只读核验记录**。它不是新交付、不是再封存、不是自批；原始 `DS1-after-lead16-R4` 包未被修改、未被重封（见 §4 收尾复核与原始清单哈希）。

**FACT 事实｜leader 接收范围（转述 REVIEW.md，不是本记录的判定）**：接收 DS1-R4 作为“宿主侧、所有运行必须使用 Job、单安装用例单进程”的调度入口；DS5 后续采用随包 leader 后像与安全复跑脚本，不叠旧 R2/R3 调度、不启用 tree-only。该接收**不包括**完整九文件、240 秒预算、Android/设备、产品性能或正式恢复。原始 R4 交付、真实资产与失败记录保留。

## 1. 新旧字节核验（IDENTITIES / FIXES / ADDED-FILES / INPUT-VERIFY）

| 项 | 期望 | 实测 | 结论 |
|---|---|---|---|
| 原 R4 清单 sha256 | `57ccbe4de37a279f2736e53f6a47e6f237396b3fe4cd99ea4fa3d0eea42c4906` | 同值 | MATCH |
| 原 R4 清单规模 | 770 成员 / 773 实际 / 1,209,618 B | 770 / 773 / 1,209,618 | MATCH |
| 原 R4 排除项 | SHA256.json `57ccbe4d…`；checks/DELIVERY-VERIFY.json `555faa2d…`；checks/SEAL-VERIFY-FINAL.json `40724ced…` | 三个值全部一致 | MATCH |
| 原 R4 逐文件复算 | 770 文件 | 0 缺失 / 0 不符 | MATCH |
| 原入口（作者前像） | `adc4dab1e41fe66ca7a1a1bfdf40a1d74342dd46698a9d76e4dd2cb9836a4029` | 同值 | MATCH |
| 领导后像入口 | `7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80` | 同值（files/entry） | MATCH |
| 4 个复跑/调试脚本前像 | FIXES.beforeSha256（fault `1a934a8e…`、kill `e06f22e2…`、real `c69d3ee1…`、debug `c9c22b9c…`） | 全部一致 | MATCH |
| 4 个复跑/调试脚本后像 | FIXES.afterSha256（`d46be506…`、`b773a22e…`、`93a9c97e…`、`4df7a20b…`） | files/scripts 全部一致 | MATCH |
| 新增共享小函数 | `files/scripts/Get-DS1ResidualCandidates.ps1` = `a5e113d5ae6e415e879715aee8c1768a1dfafa4482403947c41c92ba9b8a5cd3` | 同值；files/ 恰 6 个文件、无多余/缺失 | MATCH |
| 五份补丁 | 每份对作者前像 `git apply --check` 与 `apply` 均 0，后像 sha 与 FIXES 一致 | 5/5 check=0 apply=0；后像全等 | MATCH |
| PART-B 适配脚本 | `adapted-partB.ps1` = `26c1cd4f0821e828050dad13ef7dfaa78b3ebbbe8e3e928364fec49806514de2` | 同值（源为 real 后像 `93a9c97e…`） | MATCH |
| DS-R-02 清单 | `019dce18b8f1a0a0660bf450f76cf208d9e5b1ebea17e2be9d1834ba3d542f81`；44 成员/45 实际/405,180 B | 同值；逐文件复算 0 不符、字节数全符 | MATCH |

**FACT 事实｜核验方法**：五份补丁只应用到本任务新建的唯一 D 工作根内的作者前像副本（`D:\PiAndroidTemp\workspaces\DS1-closeout-20261106-*`），不叠到 R3、不写 F: 作者封存；核验后该 D 根已删除并复读不存在。机器可读结果见 [IDENTITY-VERIFY.json](IDENTITY-VERIFY.json)；核验脚本见 [scripts/verify-identities.ps1](scripts/verify-identities.ps1)。

## 2. NOTE：原报告 debug 证据路径更正

**FACT 事实**：原 R4 封存报告引用 `checks/debug-flags.stdout.txt`，该路径在原包中不存在；正确位置是 `logs/ops/debug-flags.stdout.txt`（329 B，sha256 `3a847b47128b639e4b20f89a805817a6cab97c9362f14153a4d9e4bfb1788dab`），其内容为 R3 嵌套结构赋值回读 0 / 整块赋值回读 8192 的原始输出。**FACT**：原 R4 包未修改、未重封（收尾复核清单哈希与开工前一致）；更正仅记录在本文件与 DS1 回复中。**INFERENCE 推断**：该更正不影响原 README/REPORT 的“killOnClose 假阳性”结论方向，只修正引用位置。

## 3. NOTE：ACL 来源链（只读，不追认、不改权限）

**FACT 事实**：本收尾只读复核 `ACL-NOTE.json` 所列 3 个备份/报告文件，sha256 全部匹配（`852f63bc…`、`adba89f3…`、`fbd04c44…`），未执行任何 ACL 写入（`aclWritesByThisCloseout=0`）。**FACT**：按通知保留既有备份，不改权限、不自动恢复、不回滚。**UNKNOWN 未知**：事前授权与所称“官方脚本”来源仍需原会话/来源链，本记录既不确认也不否认授权；本收尾与代码接收均不追认该权限事件。

## 4. 收尾与复核

- **FACT**：所有核验动作完成后再次复读原 R4 清单 sha256 与磁盘文件数：`57ccbe4d…` / 773，与开工前相同 ⇒ 原 R4 未被修改。
- **FACT**：新建的临时 D 工作根（`D:\PiAndroidTemp\workspaces\DS1-closeout-20261106-161734-2f37387a`）含 10 文件 / 119,606 B，已用原生 `Remove-Item` 按精确绝对路径删除并复读不存在；卷空闲差额不归因（同卷并发活动）。
- **FACT**：D 盘临时 scratch（核验脚本、结果 JSON、两个修复脚本）在结果归档到本目录后删除；本目录是耐久记录。
- **INFERENCE 推断｜边界**：本收尾**没有**重跑 P2/P3 重型资产套件、没有设备/真实模型调用、没有改变产品/测试断言、没有新增代码门；九文件、性能、240 秒、Android/设备与正式恢复等 UNKNOWN 不因本记录提升。DS5 采用 leader 随包后像与安全复跑脚本；本记录不替代 leader 的接收记录，也不构成新的验收结论。

## 5. 本目录内容

- `README.md`（本文件）
- `IDENTITY-VERIFY.json`：逐项机读核验结果（含原 R4、leader 后像、五补丁、PART-B、DS-R-02、ACL、debug 路径、收尾复核、临时根清理）
- `scripts/verify-identities.ps1`：本次只读核验脚本（运行会写一个 D 临时结果文件并创建/删除自己的唯一临时根）
- `scripts/build-closeout.ps1`：本目录封存脚本
- `SHA256.json` / `SEAL-VERIFY.json`：本目录除自身与 SEAL 记录外全部文件的 sha256 清单与双读封存记录
