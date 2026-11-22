# REPLAY：DS-R-01 / DS3-R3 的独立复现记录

所有命令都经 D 盘入口执行：

  D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106/Run-DS-R.cmd <program> <args>

入口内部调用 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd，
TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp、PI_ANDROID_WORKSPACE_ROOT=D:/PiAndroidTemp/workspaces。
每条命令都在我自己的 D 根 D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8 内做副本/输出；
该根已在归档后按精确绝对路径删除，CLEANUP.json 记录复读结果。交付目录与封存输入只读。

## A. 交付身份（两遍读取）

  & Run-DS-R.cmd F:/Program Files/Python314/python.exe -X utf8 -B repro/10-verify-delivery.py --dir <DS3-after-lead16-R3> --twice

预期：files=118、readPasses=2、mismatch={}、missingCount=0、unexpectedExtras=[checks/SEAL-VERIFY-FINAL.json]。
实测：见 logs/verify-DS3-after-lead16-R3.json 与 logs/20-ds3-inputs.json；另有独立执行交付自带
tests/verify_hashes.py（在我方交付副本上）：118 文件、0 问题、0 未列、pass=true。

## B. 输入身份（逐哈希回源）

  & Run-DS-R.cmd python ... repro/20-ds3-inputs.py

核 37ae zip（37aeed0d...，43 成员，CRC/路径安全）、R2 清单（17b33133...）、R2/R1b 双补丁、
FINAL16 六个夹具、两个历史参考；全部 match=true。结果：logs/20-ds3-inputs.json。

## C. 完整独立重放（核心）

  copy DS3-after-lead16-R3 -> <myroot>/repro/ds3-r3/delivery
  & Run-DS-R.cmd python -X utf8 -B <copy>/tests/run_all_r3.py --base <myroot>/repro/ds3-r3/run1

实测：exit 0，128.9 s；8/8 门 exit 0；9/9 语义 true；allPassed=true。
数量：R1b 14/14 + 6 defect；R3 20/20；37/37；CLI 71/71（41+30）；real 10 组/18 条期望全真；
metadata 45/45；equivalence 16/16、10 对。树：R2 778abdd6...、R3 c46e7190...、R1b 69ffb03a...。
原始 stdout/stderr/argv/exit：logs/21-ds3-replay.json。

## D. 补丁与文档保真

  repro/24-ds3-correction.py：leader DS3-repro-owned-directory.patch（e3ce813a...）对 R2 tests check/apply 0；
    后像 repro_r2.py=a35a7f5b...（与 CORRECTION 一致）。
  repro/25-ds3-testspatch.py：修正基线上应用 DS3-R3-tests-narrow.patch（4aeb871e...），13 个测试文件与交付
    tests/ 逐文件相等（treeEqual=true）。
  docs 补丁（07a64a9b...）对 R2 docs 严格 apply 通过；OPEN-ITEMS/REPORT/TESTS-README/DS6-RUNBOOK-R3/
    REQUEST-CONTRACT 五个后像与交付 docs/ 逐字节相等；DS6-RUNBOOK-R2.md 被删除。
  repro/23-ds3-verify2.py：R1b 树用 run_all 方法复算 69ffb03a...；SEAL 的 handoff tree d7ea28c1... 由
    118 成员 per-file 哈希的 json(sort_keys) 复算命中；SEAL cleanup 的 4 个 D 根 now absent=true。

## E. 证据抽查与历史不降级

  repro/22-ds3-verify.py：对比作者交付与我的重放：gates/counts/historical/notRun 全同；real-request
    expected 与 workerResults 全同；metadata/equivalence 检查名全同；CLI original/added 名称全同；
    K3 实际 waitedPolls=5、arrivalDeltaMs=336；resume actual phaseIndex=6/pending tag+round 精确。
  与我保存的 R2 交付对比：CLI 原 41 项名称/expected 完全相同且全过；37 负例名称/expected 相同（差异仅
    时间/temp 路径/config hash 等环境字段）；repro 原 16 项 rejected/status 全同。
  源码扫描：新增代码无恒真断言、无 except-pass、无 or True/assert True；metadata/equivalence 已移除对
    argv 目录的 rmSync，改为要求不存在的新目录。

## F. 日志清单（都在本交付 logs/）

  00-inventory.json          环境/仓库/到达状态初始快照（含两仓 HEAD/status）
  02-inputs.json             r2 派发包与 DS-R 包清单双读、candidate-source.zip 身份与 ZIP 安全
  20-ds3-inputs.json         DS3-R3 固定输入逐哈希回源结果
  21-ds3-replay.json         独立完整重放（argv/cwd/exit/stdout 尾部/elapsed/FINAL-CHECKS）
  22-ds3-verify.json         作者证据 vs 我的重放；K3/resume 实际值；清理路径；仓库状态
  23-ds3-verify2.json        docs 补丁保真、SEAL 树哈希复现、manifest bytes、范围/破坏性操作扫描
  24-ds3-correction.json     leader 修正链 check/apply 与后像 a35a7f5b...
  25-ds3-testspatch.json     tests 补丁对修正基线的逐文件保真（13/13）
  26-final-env.json          最终工具版本、交付补丁树摘要、清理前 D 盘可用空间
  verify-DS3-after-lead16-R3.json  两遍清单核验明细

## G. 复现注意

- 我的 repro 脚本里保存的是本轮绝对路径（DS-R-20261106130858-60f8、DS3-after-lead16-R3、R2/R1b 交付位置）；
  跨会话复用时只做路径参数适配，不改断言/不改 expected。
- 重放会写到 --base 指定的新 D 根；不要指向交付目录或旧任务根。
- 我没有重跑任何设备/模拟器/真实模型步骤；本 REPLAY 只覆盖宿主侧证据。
