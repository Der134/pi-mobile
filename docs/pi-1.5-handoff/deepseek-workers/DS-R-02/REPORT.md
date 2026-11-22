# DS-R-02 独立审核报告：DS1-R4（批次 2，2026-11-06）

**结论（建议，非批准）**：DS1-R4 可按其声明的“宿主侧、Job 必需的安装类用例调度入口”范围接收；未发现 P0/P1，发现 1 项 P2（仅影响复核脚本自身的可复现性/副作用，不影响交付证据有效性）、6 项 P3，以及 1 条环境 NOTE。该交付不构成设备/Android/产品性能/完整 9 文件套件证据；DS5 在 leader 接收前不得把新入口当标准门。

**FACT｜交付身份**：DS1-after-lead16-R4 共 773 文件；SHA256.json 声明 770 成员、totalBytes=1,209,618，显式排除 3 个后写文件（SHA256.json、checks/SEAL-VERIFY-FINAL.json、checks/DELIVERY-VERIFY.json）。清单 sha256=57ccbe4de37a279f2736e53f6a47e6f237396b3fe4cd99ea4fa3d0eea42c4906。我做了两遍全量逐文件读取：770/770 匹配、0 缺失、0 不符、0 未列文件，实际字节合计=1,209,618。三个排除文件均存在，SEAL/DELIVERY-VERIFY 记录的相互哈希与我复算一致。

**FACT｜补丁/后像**：窄补丁只动 entry/Run-IsolatedHostCase.ps1 一个文件（patch sha256=3dbae1e9…，44,321 B，LF）。我在自己的副本把 DS1-after-lead16-R3 的入口（c31ef59c…，26,817 B）作为 base 执行 git -c core.autocrlf=false apply --check→apply：均 exit 0，后像=adc4dab1…（43,486 B），与交付 entry 及交付声明完全一致。leader 的 DS1-job-result-gates.patch（18a585be…，CRLF）经逐行内容恒等的 CRLF→LF 归一后，亦在我的副本复现后像 bdddf1cb…=leader 候选。

**FACT｜独立重放（最关键）**：我在自己的 D 任务根构造最小受控骨架（从封存 candidate-source.zip 提取 74 个 app/lib 成员与 leader_settings_closeout_test.dart；从 F: 的 R2/R3 交付复制探针；未改断言），然后独立重跑：
1. step1 旧门/leader 补丁检查：PASS（ok=true；旧/新 6 例受控矩阵语义完全一致，仅行顺序不同；job 门 before/after exit 0；handshake 前块复现 exit 0；后像=leader 候选）。
2. 入口静态校验：PASS（parserErrors=0；leader 6 例矩阵在 R4 字节上 exit 0；9 个段标记各 1；hasGotoRunFallback=false；uniqueNonceInPaths=true；entry sha=adc4dab1）。
3. 注入故障/非ce 门：**15 例 / 59 检查 / 0 失败**，与交付 RUN-GATES-FAULT-R4.json 的 15/59、每个 case 的 id/exit/expected/injectedFault、59 条检查名称与结果、injectedFaultsUsed 集合、residualOwnProcesses after=0、entry sha 全部一致。
4. 真实进程门 Part B（stub 真进程 7 例）：**7 例 / 23 检查 / 0 失败**，与交付 RUN-GATES-REAL-R4.json 中这 7 例的 exit 与 23 条检查结果逐条一致。Part A 的 8 个真实 flutter 用例与 2 个真实资产用例未独立重跑（见“未独立重跑”）。
5. kill-on-close 实进程：PASS（只强杀入口 pwsh；叶子 0.476 s 后死亡；死后快照与 +8 s 逐字节相同；无驱动树杀；残留自有进程 0；entry sha 一致）。交付的 leaf.log 我按字节复算：sha256=684feaa4…、1163 B，与 JSON 的 after/+8 两处声明一致。
6. R3 假阳性复现：用交付 entry 的 C# 类型定义独立重跑 debug-flags 逻辑：嵌套结构赋值回读 0、Set 返回 true 但 QueryInformationJobObject 回读 flags=0；整块 BASIC_LIMIT 赋值回读 8192、Set true、Query 回读 8192。与交付 logs/ops/debug-flags.stdout.txt 数值完全一致；并回源确认 R3 入口第 122/125/128 行确实使用嵌套赋值且 killOnClose 只记 Set 返回值。

**FACT｜保护性与边界**：交付顶层无 app/lib/ondevice-android/产品目录；唯一补丁只改 harness；CHANGED_FILES 的 productChanges=[]、testAssertionChanges=[]；两个原测试文件的 ZIP 哈希（62fec0d6… 11,879 B、2f215dc9… 15,187 B）与我在 sealed ZIP 内实际计算一致；ORIGINAL-ASSERTIONS-R4 记录 74 个 app/lib 成员与 ZIP 全同、zipMemberMismatches=[]、addedFiles 仅 generated-by-toolchain(89)+allowed-added(7)、unexpectedAdded=[]。派发包/DS1-R3 封存输入哈希与交付 INPUTS 一致（DS1.md 0d9be025…、DS1-REVIEW 36de29a6…、CORRECTION 52fabc03…、leader 两检查脚本与补丁、R3 entry c31ef59c…、R3 清单 d7e62b7a…）。R2 原八场景 id/expected 与 R4 检查逐项一致（empty-name 2、wrong-name 3、duplicate 4、failure 1、exit-inside-test 1、success-victim 0、external-kill 6、hard-timeout 124）。R4 删除了 R3 的 if %n% GEQ 600 goto run 兜底（R3 原文第 453 行确认存在；R4 patch 第 453 行为删除行，R4 入口保留 :giveup → exit /b 125，绝不进业务）。

**FACT｜环境与清理**：DS1-R4 的 cleanup 记录目标 D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3 现不存在（我复读）；卷空闲差额它自己声明不归因，逻辑量 55,649 文件/1,620,154,799 B 无法复算但记录具体。交付 OPERATIONS 显示 42 次入口调用，中间失败尝试（step1、build、validate、smoke、gates-real ×3、gates-fault ×1、kill-on-close ×2）均保留，最后成功调用与 *_R4.json 权威矩阵对应；这是允许的“失败保留”而非隐藏。交付全文扫描：无 adb/设备命令（仅 PLAN 的一句 no-device 说明）、无 sk-/Bearer/凭证字段命中。

**UNVERIFIED｜未独立重跑（证据已读）**：RUN-GATES-REAL 的 Part A 8 个真实 flutter 用例（startedAt 证据与原始 summary 已读，flutter argv/时长/退出码在 checks/gates-real/ 中）与 REAL-CASE-RUNS 的 2 个真实资产用例（原始 summary 复核：install case 117,427 ms/wall 130.668 s/cleanupVerified/finalActive 0/killOnClose true；victim 352 ms/15.795 s 同）未在本次独立重跑：需要完整 546 MB 解包、pub get 与 flutter 资产；这不改变其余独立结论，但这两层的“我独立执行”仅限原始日志复核。

## 发现

- **DS1R4-P2-01｜复核脚本的残留进程扫描可杀掉自己的驱动/祖先进程，且匹配面过宽**：scripts/run-gates-fault-r4.ps1:206/210/214 用 Win32_Process.CommandLine.Contains($Root) 找残留，并对命中 PID 执行 taskkill /PID /T /F；scripts/run-kill-on-close-r4.ps1:98-106 同构。FACT：我第一次用显式 -Root <反斜杠绝对路径> 重跑故障矩阵时，15 个 case 的原始 summary 均已生成，但脚本在收尾残留扫描中匹配到命令含同一 -Root 字符串的自身祖先进程（驱动 pwsh/cmd 与 harness 子进程），把自己和父链杀掉，job 被框架报“subprocess-local … exited with exit code 1 before proving its managed range empty”；改为“默认根（正斜杠）/不显式传 -Root”后同一脚本完整跑完 15/59。影响：仅复核脚本；交付证据本身在作者默认根（正斜杠）下生成，复核其数值有效。风险：任何命令含该根路径的无关进程也可能被 /T 杀。最小修复：比较前统一分隔符；排除 $PID 及其祖先链；只匹配 probes/entry/run-dir 模式或以显式创建 PID 集合为准；保留一个故意泄漏的正例。关闭：显式反斜杠 -Root 重跑可完成且不再自杀，泄漏正例仍被抓。
- **DS1R4-P3-02｜套件时间字段不代表真实跨度**：checks/RUN-GATES-REAL-R4.json:4-5 的 startedAt 与 finishedAt 相差约 1.2 ms（两者都在脚本末尾写），而 OPERATIONS.jsonl 同一入口的 seconds=345.606；RUN-GATES-FAULT-R4.json 只有 finishedAt、无 startedAt。影响：审阅者可能误判套件瞬时完成。修复：顶部记录 suiteStart，末尾写 suiteEnd/elapsedSec。关闭：矩阵三元时间自洽且与 OPERATIONS 对得上。
- **DS1R4-P3-03｜REPORT 的 debug-flags 证据路径错误**：REPORT.md:16 引用 checks/debug-flags.stdout.txt；实际文件是 logs/ops/debug-flags.stdout.txt（SHA256.json:681 也登记在该路径）。修复：更正引用。关闭：REPORT 引用的每个证据路径都存在。
- **DS1R4-P3-04｜kill-on-close 矩阵没有断言清单**：checks/KILL-ON-CLOSE-R4.json:9 的 checks=[]，通过与否只体现在 failures，DIGEST 也没有 check 数；而同批 gates 矩阵都有 15/59、15/52。修复：把 6 条核心断言（entryKill exit、leaf alive before、leaf died、no writes、residual 0、entry sha）写成 checks 列表。关闭：kill JSON 与摘要包含可枚举断言及数。
- **DS1R4-P3-05｜真实进程矩阵没有 expected 字段**：RUN-GATES-REAL-R4.json 的 15 个 case 无 expected（故障矩阵有）。影响：任务第 6 条“原名称/expected 不变”在真实矩阵里只能从 Chk detail 读，机读性差。修复：每例加 expected（原八场景从 R2 ENTRY-GATE-MATRIX 映射；R4 新例写其声明 exit）。关闭：real 矩阵每例有 expected 且与检查一致。
- **DS1R4-P3-06｜tree-only 模式实际被整体移除，但报告只写“树杀不承载安装用例”**：entry/Run-IsolatedHostCase.ps1:303-304 仍解析/记录 DS1_R3_ALLOW_TREE_ONLY，但第 731 行对未 assigned 的任何运行都 exit 9，DS1_R2_DISABLE_JOB 也启动前 exit 9；即所有运行都要求 Job，不只是安装类。任务原文只要求“安装类没有 Job 就拒绝”。影响：DS5 若用该入口跑非安装的旧树杀宿主用例会全部 exit 9；文档措辞与代码范围不一致。修复：在 REPORT/入口合同明确“all runs require an assigned job；ALLOW_TREE_ONLY 仅记录不生效”，或按任务范围保留非安装 tree-only（若需要）。关闭：文档与代码一致，或死 flag 被移除。
- **DS1R4-P3-07｜debug-flags.ps1 硬编码旧 D 根入口路径**：scripts/debug-flags.ps1:3 写死 D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3/entry/...；交付后该根已删，独立复跑必须先改路径。修复：加 -Root/-Entry 参数。关闭：脚本在交付目录可直接按参数运行。
- **NOTE（非级别）｜ACL 修复的授权/留存需 leader 确认**：REPORT.md:40 记载开工时 DSH 沙箱无法给 F:/workspace/pi-mobile 授权（SetNamedSecurityInfoW win32=5），DS1 用官方诊断脚本修了目录 WRITE_OWNER/完全控制，恢复记录在 F:/workspace/acl-recovery-DS1-20261106/（我确认目录与 3 个文件存在）。这不是产品/交付内容，但修改了共享工作区 DACL；我未改动、未回滚。请 leader/用户确认该环境修复的授权与备份留存。

## 分层结论

| 层 | 结论 |
|---|---|
| 输入完整性（770/清单/排除/字节/双读） | PASS |
| 源码/入口逻辑（补丁与 9 个段、Job/握手/终态/清理/所有权） | PASS（无 P0/P1；P2-01 仅复核工具） |
| 受控尾状态门（step1/leader 补丁后像） | PASS（独立重跑，语义一致，仅顺序不同） |
| 注入故障/非ce 门（15/59） | PASS（独立重跑完全一致） |
| 真实进程 stub 门 Part B（7/23） | PASS（独立重跑完全一致） |
| 真实进程 flutter 门 Part A（8 例） | 证据已读、未独立重跑（需要完整 repo/pub-get/flutter） |
| 真实资产 install/victim（2 例） | 证据已读、未独立重跑（原始 summary 字段复核通过） |
| kill-on-close 实进程 | PASS（独立重跑，行为同判据） |
| Android/设备/性能/9 文件套件 | UNKNOWN，本交付明确未主张 |

## 与前置与边界的对齐

- R3 审查五类阻断的修复在最终字节上成立：提前 Job/握手硬门、删除 goto-run、终态计数决定出口、错误路径 bounded 收尾、kill-on-close 回读；R3 的 job.killOnClose=true 假阳性已被独立复现（嵌套赋值不落盘）。R3 的 U3（入口被强杀时 kill-on-close 证据）由本包实进程实验关闭；自然 PID 复用、真实 CIM 失败、exit-5 真实路径、9 文件整套、Android 墙钟/性能仍按 OPEN-ITEMS 保持 UNKNOWN。
- 产品字节：无补丁、无产品目录；两个原测试文件与 sealed ZIP 逐字节一致；120 s 单测门未改；staged flush 未动；无提交/发布/设备/真实模型调用。
- 接收建议：将其作为“需要安装状态”的宿主用例调度候选（一例一进程；0/124 不延伸为产品性能）；完整 9 文件套件/Android/DS5 冻结/DS6 阶段 B 需别的证据与 leader 决定。

## 给 leader 的建议动作

1. 若接受：在接收记录写明仅 host 入口 + Job-required 范围；DS5 等待 leader 接收后才可把新入口当标准门；不关闭 9 文件/设备/性能。
2. 建议要求 DS1 修 P2-01（复核脚本自杀/过宽杀）与 P3-02/03/04/05（证据机读性），这些是窄修补，不需要重跑全部 14+ 分钟真实套件；修后按同判据重封存。
3. 明确 tree-only 政策（P3-06）与 ACL 修复授权（NOTE）。

## 边界声明

本报告是审核建议；最终接收/范围由用户与 leader 决定。我未修改 DS1-R4/R3 交付、未改共享产品、未提交/发布、未操作设备/ADB、未调用真实模型或付费接口、未读用户凭证。所有独立探针在我的 D 根内执行并归档，归档后按精确路径删除；派发包与 F: 交付未被写入。
