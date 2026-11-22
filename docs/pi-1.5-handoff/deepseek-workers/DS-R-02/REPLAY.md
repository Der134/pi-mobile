# REPLAY：DS-R-02 / DS1-R4 独立复核记录

所有命令经 D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106/Run-DS-R.cmd 执行；
我的任务根为 D:/PiAndroidTemp/workspaces/DS-R-20261106135656-aa32（归档后已删除，见 CLEANUP.json）。
DS1-R4 交付与 F: 固定输入只读。

## A. 交付身份

python -X utf8 -B repro/30-verify-ds1r4.py
结果：manifest sha256=57ccbe4de37a279f2736e53f6a47e6f237396b3fe4cd99ea4fa3d0eea42c4906；
770/770 两遍匹配；0 missing/mismatch/unlisted；listedBytes=1,209,618=totalBytes；
773 文件=770+3 排除（SHA256.json / checks/SEAL-VERIFY-FINAL.json / checks/DELIVERY-VERIFY.json）。
（logs/30-verify-ds1r4.json）

## B. 最小骨架

从 sealed candidate-source.zip 只取 74 个 app/lib 成员 + app/test/host/leader_settings_closeout_test.dart；
复制 F: R2/R3 交付探针；复制交付 entry 与交付 scripts 到我的 D 根（logs/31-extract-skeleton.json）。
仅两处路径适配：run-gates-real 的 Part A 跳过并显式标注；fault/kill 脚本仅把默认 -Root 改为我的根（正斜杠）。
断言、检查、expected 未改。

## C. 独立重跑（全部在最小骨架上）

1. prep-fixtures-r4.ps1 -Root <myroot>        -> dart=4 cmd=5（probe 哈希与交付 FIXTURES-R4 一致）
2. step1-gates.ps1 -Root <myroot>             -> STEP1 ok=True，after=bdddf1cb...；六例矩阵语义一致（仅顺序不同）
3. validate-r4-entry.ps1                      -> ENTRY-STATIC ok=True，parser=0，leaderGate=0，sha=adc4dab1...
4. run-gates-fault-r4.ps1（默认根/正斜杠）     -> RUN-GATES-FAULT ok=True cases=15 checks=59 failures=0
   （第一次用显式反斜杠 -Root 时脚本收尾残留扫描杀掉了自己的驱动/祖先，job 被框架终止；
     15 个 case summary 已生成；见 P2-01 与 logs/35-first-repro-selfkill.txt）
5. run-gates-real-r4.ps1 Part B only          -> RUN-GATES-REAL ok=True cases=7 checks=23 failures=0
   （Part A 8 个真实 flutter 用例未重跑；交付的 checks/gates-real/ 原始 summary 已读）
6. run-kill-on-close-r4.ps1                   -> ok=True，leaf died 0.476 s，after=+8s 字节相同，residual 0
7. debug-flags 逻辑（用交付 entry 的 C# 类型）  -> nested readback 0 / Set true / query 0；top-level readback 8192 / query 8192

对照结果：logs/34-independent-comparison.json
  - step1/entry-static 语义一致（仅顺序不同）
  - fault：15/59、case keys、59 checks、injectedFaultsUsed、residual、entry sha 全同
  - real Part B：7/23、case exit、23 checks 全同
  - kill：行为同判据，leaf 死亡时间不同（0.476 vs 0.313 s），entry sha 相同

## D. 未独立重跑

- RUN-GATES-REAL Part A（8 个真实 flutter gate 场景）与 REAL-CASE-RUNS（install 117,427 ms / victim 352 ms）：
  需要完整 546 MB 解包 + pub get + flutter 资产，时间成本高；我改为核对交付原始 summary/machine 日志
  （toolVersion=R4、flutter argv、exit、cleanupVerified、finalActive、runNonce 等），并核 R2 原八场景 id/expected。
- 完整 9 文件套件：交付明确 NOT RUN/NOT CLAIMED，我没有补跑，也不把它当已通过。

## E. 补丁与输入链

- R4 补丁对 R3 entry c31ef59c 严格 check/apply=0，后像 adc4dab1（与交付 entry 一致）。
- leader patch（18a585be，CRLF）逐行 CRLF->LF 归一等价后 apply 后像 bdddf1cb=leader 候选。
- 派发包 DS1.md/REVIEW/CORRECTION/两检查脚本/leader patch 与 R3 entry/清单哈希全部匹配交付 INPUTS。
- R3 的 GEQ 600 goto run 在 R3 源码第 453 行存在；R4 patch 第 453 行为删除行；R4 保留 :giveup→exit /b 125。

## F. 目录

- logs/30-verify-ds1r4.json、31-extract-skeleton.json、32-ds1-evidence-check.json、34-independent-comparison.json
- logs/independent-fault/：我独立重跑的 15 个 fault case summary
- logs/independent-run/：my step1 / entry-static / fault / real-partB / kill JSON 副本
- repro/：我实际使用的脚本（含两处路径适配与 path-only 的 safe 副本），断言未改
