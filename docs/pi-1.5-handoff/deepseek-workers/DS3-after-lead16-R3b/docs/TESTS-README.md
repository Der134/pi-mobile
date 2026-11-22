# DS3-R3 tests（可复现）

Host-only；不触碰设备、不发起真实模型调用、不读真实凭证。所有带输出的运行必须发生在
**新的、唯一的 D 盘任务根**：`D:/PiAndroidTemp/workspaces/...`，`TEMP/TMP/TMPDIR` 为
`D:/PiAndroidTemp/temp`（经 `Run-DS3.cmd`→官方 `Use-ProjectTemp.cmd`）。

## 一键重跑（推荐）

```
python -B tests/run_all_r3.py
# 或指定新的空目录：
python -B tests/run_all_r3.py --base D:/PiAndroidTemp/workspaces/DS3-r3-replay-manual
```

它会：校验本交付 `SHA256.json` → 新建唯一 D 根 → 校验 37ae 封存 zip 与 R2/R1b 补丁 →
重建 R3/R2-pristine/R1b 三棵树（逐文件哈希比对交付后像）→ 生成 fixtures → 依次跑
R1b 红例、R3 目标门、37 负例、CLI 套件、真实 Node 两请求合同、faux 元数据、faux 等价 →
按退出码**和**语义汇总到 `checks/FINAL-CHECKS.json`，任一门失败即整体非 0。
它从不写交付目录或封存输入；每个 patch 都是 `git -c core.autocrlf=false apply --check`
后再 apply。

## 分项命令（在重跑 base 内执行）

```
python -B tests/build_fixtures.py
python -B tests/repro_r2.py --tree <base>/r1b  --kind r1b --out <base>/checks/repro-r1b.json
python -B tests/repro_r2.py --tree <base>/work --kind r2  --out <base>/checks/repro-r3.json
python -B tests/run_negatives.py <base>/work <base>/checks/negatives-37.json
python -B tests/run_cli_suite_r2.py
python -B tests/real_request_contract.py --out <base>/checks/real-request-contract.json
node tests/faux-metadata-check.mjs <base>/checks/metadata/run1
node tests/faux-equivalence-check.mjs <base>/checks/equivalence/run1
python -B tests/build_patches_r3.py [--staging <交付目录>]
python -B tests/verify_hashes.py
```

注意：

- `repro_r2.py` 的 `--out` 父目录必须在 `PI_ANDROID_WORKSPACE_ROOT` 下；它只创建/清理
  自己的唯一 `TemporaryDirectory` 子目录，旧任务根路径已从源码移除（见
  `checks/repro-isolation-check.json`）。
- `faux-metadata-check.mjs` / `faux-equivalence-check.mjs` 的目录参数必须是**不存在的新目录**；
  脚本不会 `rmSync` 任何既有目录。请给每次运行新的唯一子目录。
- 真实 Node 合同测试会自行选空闲 loopback 端口，只监听 `127.0.0.1`，日志目录同样必须不存在。

## 预期数量（R3b）

| 项 | R3b | 历史（R2，原样保留） |
|---|---|---|
| R1b 红例 | 14/14，6 defect | 14/14，6 defect |
| R3 目标门 | 20/20 | 16/16 |
| 封存负例 | 37/37 | 37/37 |
| CLI 套件 | 78/78（原 41 + 新 37，含 driver 故障/foreign-tag 失败模式负例） | 41/41 |
| 真实两请求合同 | 10 组 / 18 条断言（9 客户端收到断言 + 9 红/绿/负期望） | 无此门 |
| faux 元数据 | 46/46（含 6 显式故障门 + 1 旧弱门/新门同样本对照） | 9/9（被更强客户端检查涵盖） |
| faux 等价 | 17/17、10 对客户端字节对（含 4 故障门 + 1 旧弱门同样本对照） | 10/10 对 |

`checks/FINAL-CHECKS.json` 的 `historicalR2Counts` 单列历史数量，`newR3Counts` 单列新门；
`notRun` 单列本轮未跑项（设备层、真实目视、真实杀进程、旧代晚帧、512K、subagent、模拟器）。
R3b 新增负例/对照见 `checks/cli-suite-r3.json`（`neg-gate-driver-failure-modes`、
`neg-gate-resume-foreign-tag`）、`checks/leader-foreign-run-sample.json`、
`checks/metadata/run1/metadata-check.json.weakGateComparison`、
`checks/equivalence/run1/equivalence.json.weakGateComparison`。

## seal 门（R3b）

`run_all_r3.py` 缺 `SHA256.json` 时记 `manifestMissing=true`、`pass=false`，直接非 0 退出；
只允许显式 `--allow-unsealed` 的 staging 运行继续（`delivery.seal.mode="staging"`，semantic
键 `delivery-seal-present-or-staging`），它的 FINAL-CHECKS 供 `checks/FINAL-CHECKS-STAGING-UNSEALED.json`
归档，绝不作为最终交付验证。封存后重跑的树摘要与门结果记在
`checks/SEAL-VERIFY-FINAL.json`（manifest 排除项）。

## 边界

- host 的 `--approve-visual` 是协议模拟，不是真实人工目视。
- `phase_crash_driver.py` 的两种边界是**构造的跨进程边界模拟**，不是真实进程被杀。
- `interrupt-tools` 只是“工具成功结束后 follow-up 截断”子场景；early 阶段永不 PASS，
  原 tool_started/image_kept/cancel_recovery 保持 OPEN。
