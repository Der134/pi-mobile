# 本轮复现范围与入口

1. 每次命令经本包Run-DS5.cmd或Run-DS-R.cmd；先Verify-Environment.py。在D:/PiAndroidTemp/workspaces下新建自己唯一根及owner。本包/作者封存只读，不执行会覆盖F归档或复用本轮已清理WORKSPACE路径的维护脚本。
2. 原始前像来自F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4/，完整输入值在INPUT-VERIFY.json。五份fix-*.patch先check再apply到自己的原R4脚本/entry副本；新增files/scripts/Get-DS1ResidualCandidates.ps1与两复跑脚本同目录。对照FIXES.json与清单核后像；不要叠到R3或修改原R4。
3. files/是完整后像，可直接复制到自己的工具目录并核hash。为兼容作者驱动布局，复制同一entry字节到entry/Run-IsolatedHostCase-R4.ps1；保持repo/app、probes、checks、ops属于自己根。最小骨架本轮仅从固定FINAL16 ZIP取74个app/lib与原leader_settings_closeout_test.dart，使用作者prep-fixtures-r4.ps1传明确Root生成受控probe。没有解完整资产、没有pub get。
4. 本轮执行test-small-fixes.ps1与check-io-block.ps1，传自己的Root。前者检查解析/受控选择器/真实样本不误选、后者仅对原新精确块的真实文件目录冲突做受控cleanup/exit观察。两个都不是完整App证据。
5. run-info-io-test.ps1传Root，故意在Set-Content调用处创建run-info同名目录，触发实际写拒绝。预期整个进程exit8，summary.cleanupVerified=true、job.assigned=false、handshakePassed=false、business machine bytes=0；外层脚本必须传播LASTEXITCODE。仅自产目录，不写用户路径。
6. 修后run-gates-fault-r4.ps1传显式反斜杠Root，预期15/59/0失败；run-kill-on-close-r4.ps1同样Root，预期6断言通过及post-death/+8字节相同。新残留扫描只报告候选，不杀；发现残留应失败并保留原始状态，不据字符串归属去清理。kill试验仍有唯一明确的本wrapper子entry强杀。
7. debug-flags.ps1显式传Entry。真实进程Part B本轮从修后run-gates-real-r4.ps1移除A1到B1之间的Part A执行体，仅运行原七例；原断言未改且scope已标明，适配hash见PART-B-ADAPTATION.json。完整脚本的Part A及九文件待DS5实际需要时实跑，不能把本轮7/23报15/52。

**FACT 事实**：完整原始argv、cwd、时长、退出码和stdout/stderr在RUN-CHECKS.json与logs，失败尝试保留。先前故障矩阵绑定与最后kill/PartB/debug均为IDENTITIES中的同一leader entry后像。所有模拟注入/实际受控进程/原始作者证据的边界见REVIEW.md。本说明是重建指引，不把旧日志中的已清理根当可执行入口。
