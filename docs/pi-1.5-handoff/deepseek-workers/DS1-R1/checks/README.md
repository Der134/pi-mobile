# checks/ 证据索引

- logs/：本轮全部命令的原始 stdout/stderr（analyze、leader 红/绿复跑、host/contract、runtime、harness 调用等）。
- raw/：复跑观测 JSON（R1 红、R2 helper 挂起、旧 harness 误判、最终红/绿观测）。
- red/：leader 两红例的复跑观测（R1 裸写；R2 helper 7s 仍活；旧 harness 判据时间线）。
- green/：两个 leader 测试在 R1 候选上的通过观测；纯 helper 5.482s 有界退出观测。
- harness/harness-results.json：15 场景真实交错结果与全部 operations（含修正后的 lock-timeout 判据字段）。
- harness/settingsLockProgram.extracted.cjs：从产品 settings_file_lock.dart 提取的 helper 程序（sha256 见 INPUTS.json）。
- patches-verify.json：补丁对 C3 基线 apply --check、apply 后后像逐字节匹配、powerline 前置/后像匹配。
- delta-vs-DS1-R0.patch：仅信息性，显示 R1 相对旧后像改了什么（不是交付补丁）。
- repro-inputs/：leader 两个 repro 原文件（逐字节，未修改；可直接复制进候选 test/host/ 重跑）。
- logic-suite-final.txt：原项目 tools/run-logic-tests.ps1 的 exit 与耗时（自然结束）。
- evidence-data.json：上述结果的机器可读汇总（输入哈希、后像哈希、冷启动样本、repo 状态等）。

注：本文件的证据来自本轮唯一测量根（交付报告 §1 记录的 TEMP），测量根已按纪律删除；原始日志已按 checks/logs/ 下的同名文件保存，OPERATIONS.jsonl 内的日志路径已归一化为 checks/logs/<basename>。argv/cwd 保留当时的绝对路径，属于命令证据的一部分。
