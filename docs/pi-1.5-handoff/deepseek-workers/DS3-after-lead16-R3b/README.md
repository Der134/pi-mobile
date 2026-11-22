# DS3-after-lead16-R3b

Host-side delivery for the DS3 lifecycle test-tooling rework. This is the **R3b narrow
revision** of the sealed `DS3-after-lead16-R3` delivery (which is NOT overwritten): same
test criteria, no product byte change, no device operation.

**FACT｜R3b 范围**：只按 leader 的 P3 建议修证据机制/覆盖/计数口径，不改目标门判据、
不改 expected、不重做产品与设备。产品字节 0 改动；assetVersion 不由本 worker 变更；
本交付不是设备 PASS。

- **P3-01**：`checks/FINAL-CHECKS.json` 如实标为 **runA staging 快照**
  （`delivery.seal.mode="staging"`、`manifestMissing=true`、
  `patchRegeneratedAfterRunA=true` 及 runA 步骤/补丁 mtime 时间线）；封存后重跑的
  `testsTreeSha256`/`patchesTreeSha256`（由最终 tests/patches 树复算）与门结果写在
  manifest 排除项 `checks/SEAL-VERIFY-FINAL.json`。
- **P3-05**：`run_all_r3.py` 缺 `SHA256.json` 时记 `manifestMissing=true`/`pass=false`，
  无 `--allow-unsealed` 直接非 0 退出；semantic 键改名
  `delivery-seal-present-or-staging`；staging 证据见
  `checks/FINAL-CHECKS-STAGING-UNSEALED.json` 与 `checks/seal-policy-probe.json`。
- **P3-06**：新增 driver 故障模式负例（`wrong_marker`/`early_exit`）与 leader 原
  FOREIGN-RUN 反例具名样本 `checks/leader-foreign-run-sample.json`；元数据/等价各加
  “旧弱门 PASS、新客户端字节门拒绝”的同样本对照（JSON 内 `weakGateComparison`）。
- **P3-02/P3-03/P3-04**：`realRequestChecks={groups:10,assertions:18}`；
  `INPUTS.json.r1bDelivery` 分列 R1b 自述摘要与本文交付复算摘要并标方法；REPORT 清理
  记录指向 `checks/SEAL-VERIFY-FINAL.json.cleanup`。

- **`docs/REPORT.md`** — 修复、红→绿、重跑证据、未决；第 8 节逐项对应 P3 建议。
- **`docs/REQUEST-CONTRACT.md`** — 两请求（工具请求 + follow-up）的真实合同与拒绝理由。
- **`docs/OPEN-ITEMS.json`** — 设备层/真实目视/真实杀进程/旧代晚帧/512K/subagent 等
  仍未证项，以及 C 阶段命名的如实边界（early 永不 PASS）。
- **`docs/DS6-RUNBOOK-R3.md`** — 设备执行手册；host transport 标 SIMULATED。
- **`docs/TESTS-README.md`** — 完整重跑入口、seal 门语义与逐项数量。
- **`checks/`、`logs/`** — 原始证据（argv/cwd/exit/原始输出）；`checks/post-image-r3.json`
  是精确后像。
- **`patches/`** — 必要原工具代码修复（`DS3-R3-request-contract.patch`，单列）与
  测试/文档窄补丁。
- **`fixtures/`** — 受控 faux 服务端派生副本与类型声明（只读输入仍以 F 盘为准）。

**Verify**：`python -B tests/run_all_r3.py` 从封存输入重建全部树并跑全门（写入新的 D 盘
任务根，绝不改交付目录或封存）；`python -B tests/verify_hashes.py` 校验 `SHA256.json`
（不自包含；`checks/SEAL-VERIFY-FINAL.json` 为交付后封存记录，另列）。

**UNKNOWN**：真实设备 C/D/E、真实人工目视、真实进程被杀、真实旧代晚帧、512K 语义 label、
subagent status.json 仍由 DS6/leader 关闭；本交付不把它们写成通过。
