# DS3-after-lead16-R3

Host-side delivery for the R3 rework of the DS3 lifecycle test tooling. It is **NOT
device evidence**: no phone/tablet command, no model call, no product byte was changed.

**FACT｜结论**：本轮只修测试工具与证据门。真实本地 Node 服务逐请求序号已与验证器合同
一致（旧 R2 验证器把真样本拒掉、把同 serial 旧形状当 PASS，现按同一判据转正/转拒）；
CLI 恢复测试现在断言 driver/resume 的指定持久化边界与 PAUSED 状态，并补了“sends 已
持久化、round 未保存”的更早领养断点；faux 元数据/等价检查改为以客户端实际收到的字节为准
并带显式故障门。旧 R2 历史数量（37 负例 / 41 CLI / 9 元数据 / 10 等价对）原样保留并分列，
新门另计。产品字节 0 改动，assetVersion 不由本 worker 变更。

- **`docs/REPORT.md`** — 修了什么、红→绿、重跑证据、未决。
- **`docs/REQUEST-CONTRACT.md`** — 两请求（工具请求 + follow-up）的真实合同与拒绝理由。
- **`docs/OPEN-ITEMS.json`** — 设备层/真实目视/真实杀进程/旧代晚帧/512K/subagent 等
  仍未证项，以及 C 阶段命名的如实边界（early 永不 PASS）。
- **`docs/DS6-RUNBOOK-R3.md`** — 设备执行手册；host transport 标 SIMULATED。
- **`docs/TESTS-README.md`** — 完整重跑入口与逐项数量。
- **`checks/`、`logs/`** — 本轮原始证据（argv/cwd/exit/原始输出），`checks/FINAL-CHECKS.json`
  是总汇总；`checks/post-image-r3.json` 是精确后像。
- **`patches/`** — 必要原工具代码修复（`DS3-R3-request-contract.patch`，单列）与
  测试/文档窄补丁。
- **`fixtures/`** — 受控 faux 服务端派生副本与类型声明（只读输入仍以 F 盘为准）。

**Verify**：`python -B tests/run_all_r3.py` 从封存输入重建全部树并跑全门（写入新的
D 盘任务根，绝不改交付目录或封存）；或 `python -B tests/verify_hashes.py` 校验
`SHA256.json`（不自包含；`checks/SEAL-VERIFY-FINAL.json` 为交付后封存记录，另列）。

**UNKNOWN**：真实设备 C/D/E、真实人工目视、真实进程被杀、真实旧代晚帧、512K 语义
label、subagent status.json 仍由 DS6/leader 关闭；本交付不把它们写成通过。
