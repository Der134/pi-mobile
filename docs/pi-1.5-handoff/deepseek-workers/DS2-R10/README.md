# DS2-R10：停止-启动竞态修复与平板复验（2026-11-09）

> 上一轮：[DS2-R9](../DS2-R9/README.md)。输入交接：`docs/pi-1.5-handoff/lead/r8-recheck-2026-11-07/DS2-HANDOFF-2026-11-07.md`。
> 设备：实体平板 `02888C1205441540`（本轮未用模拟器，AVD 已关闭）。
> 本轮唯一新交付 = 本目录；未改共享仓库文档、未动 R8/R9 交付、未动正式包与用户数据。

## 1. 本轮做了什么

1. **稳定性抽样**（R9 包）：矩阵活跃 + 真实 LSP 子进程下连续 6 轮启动/停止，全部干净。
2. **压力复现**：发现并稳定复现一个此前未记录、可复现的卡死路径——**启动准备进行中点击停止**会立刻失败并卡在
   `stopping`，必须手动「强制复位」才能恢复。在 R8 基线源码中已存在（非回归）。
3. **修复 R10**：停止时对"已取消启动"仍在执行的准备做**预算内等待**；准备在预算内结束 ⇒ 干净停止；
   超出预算 ⇒ 仍如实报 `准备未完成`（不谎报成功）。红例在基线失败、修复后通过。
4. **构建与平板复验**：R10 独立 APK 装机；同条件压力 9/9 干净；矩阵+LSP 3/3 干净。
5. **收尾**：清除本轮 probe 配置（扩展登记、`engine_args`、`workspace.current`、`r9probe` 项目），
   复读界面与进程状态；R10 测试包保留在装，正式包未触碰。

## 2. 稳定性抽样（FACT，R9 包 `5e01c501…`）

矩阵夹具 `ds2-probe-r9matrix.ts`（sha `a3237280…`）随每次引擎启动自动执行；每轮停止前实测子进程：
`pi` + `libnode.so`×4（LSP）+ `ast-grep`，`EngineForegroundService` 存在。

| 轮 | 停止耗时 | cleanupError | 引擎后代 | 前台服务 |
|---|---|---|---|---|
| 1 | 0.794 s | null | 全消失 | 消失 |
| 2 | 0.915 s | null | 全消失 | 消失 |
| 3 | 0.799 s | null | 全消失 | 消失 |
| 4 | 0.783 s | null | 全消失 | 消失 |
| 5 | 0.763 s | null | 全消失 | 消失 |
| 6 | 0.821 s | null | 全消失 | 消失 |

证据：`evidence/tablet/stab-r9-181655.jsonl`。

## 3. 新发现的卡死路径（FACT，R9 包）

压力序列 = start → 延迟 0/0.15/0.3/0.6 s → stop，每档 2 次（主机 32 逻辑核、设备侧另加 8 个忙循环）。

- **失败 6/8**：`清理超时或失败：准备未完成：底层准备操作仍在执行；可显式复位重查，仍挂起时需重启 App`，
  `status=stopping`、`cleanupError` 非空；引擎进程与前台服务均已消失（未 spawn 出引擎）。
- **时序测量**（`prep-182128.jsonl`，2 轮）：停止调用后约 **2.2 s / 2.5 s** 准备才真正结束（`_preparations` 归零），
  但状态**永不自动恢复**：再等 34.5 s / 35.1 s 仍为 `stopping`，只能 `forceReset`，复位后干净 `stopped`。
- **基线归属**（FACT）：该 `准备未完成` 抛点存在于 R8 基线 `317c5bdb…`（`engine_service.dart:1557`）与 R9
  `6fbca245…`（:1568），**R9 补丁未引入、未修复**该路径。
- 机理（INFERENCE）：`stop()` 先 `_attempt.cancel()`，已取消启动的在途准备仍登记在 `_preparations`；
  停止流程完成进程清理后立即检查该集合，非空即抛错并置 `stopping`，而准备稍后结束时没有任何代码清除该状态。

## 4. 修复（FACT）

补丁 `patches/R10-prep-stop.patch`（1,729 B，sha `777e3f61c4397c8a6ea03424093c248ddd36e67ad9f225839471785b840dcac7`）：
基线 `6fbca245…`（R9 后像）→ 后像 `93cf9fc92dfa31aaeffe894263bb3db9ce58e7cc59d491b36c81af1a40322c45`，`apply --check/apply = 0`，
后像逐字节一致。

改动仅一处（`_stopInternal` 内、原`准备未完成`抛点前）：

- 若 `_preparations` 非空，用**剩余停止预算**等待这些已取消启动的准备 settle；
- 等待超时或准备失败时不吞错：随后**复查**集合，仍非空才抛原来的 `准备未完成`（判据不变、语义不变）；
- 已取消的启动不会再 spawn 引擎（`_prepare` 的 intent 检查），所以等待不会放过新进程。

## 5. 验证（FACT）

| 项目 | 结果 | 证据 |
|---|---|---|
| 新红例（R9 基线） | 1 失败（`准备未完成`），1 通过 | `evidence/host/r10-test-red.log` |
| 新红例（R10 修复） | **2/2 通过** | `evidence/host/r10-test-green.log` |
| 相关运行测试（7 文件） | **71/71 通过**（原 69 + 新 2） | `evidence/host/r10-regression.log` |
| `dart analyze lib` | No issues found | `evidence/host/r10-analyze-lib.log` |
| 构建 | APK `73c4d6bd4dbc55248f7a7f92fcb8eef804ccec053796b99f2adc08d39f5ee535`，192,914,677 B，ZIP 完整，5 引擎资产哈希与基线一致 | `checks/BUILD-RESULT-R10.json` |
| 三方哈希 | 构建物 = 归档物 = 平板拉回 `base.apk` | 本文件 §6 |
| 平板压力（原失败档位） | **9/9 干净**（0.15/0.3/0.6 s 各 3 次），停止 0.86–4.05 s，`cleanupError=null`，无卡死 | `evidence/tablet/stress-r10-183346.jsonl` |
| 平板矩阵+LSP（R10） | **3/3 干净**，0.738/0.770/0.773 s，子进程与前台服务全消失 | `evidence/tablet/stab-r10-183532.jsonl` |

## 6. 安装与三方哈希（FACT）

MIUI 需要「USB调试（安全设置）」开启并对安装弹窗点「继续安装」（UI 自动化逐个新鲜节点点击）。

| 来源 | SHA256 | 字节 |
|---|---|---|
| 构建产物 | `73c4d6bd…ee535` | 192,914,677 |
| 归档 `artifacts/pipocket-r10-debug.apk` | `73c4d6bd…ee535` | 192,914,677 |
| 平板拉回 `/data/app/…/base.apk` | `73c4d6bd…ee535` | 192,914,677 |

## 7. 收尾与状态复原（FACT）

- 已删除：`files/engine_args.json`、`files/pihome/extensions/ds2-probe-r9matrix.ts`（目录已空）、`files/r9probe/`；
- 已复原：`pihome/settings.json` 去掉 `packages` 测试项；`shared_prefs` 只保留 `ext_trust_ack=true`（无 workspace 覆盖）；
- 复读：无 `pi`/`libnode`/`ast-grep` 进程、无 `ServiceRecord`、App 前台正常；
- 保留：R10 测试包 `com.pipocket.pipoc.leadrecheck.debug` 在装；正式包 `com.pipocket.pipoc` 1.4.4 与用户数据未触碰；
- 输入法为 `com.iflytek.inputmethod.miui/.FlyIME`（用户自选，本轮未改）；自动旋转 `accelerometer_rotation=1`。

## 8. UNKNOWN / 开放项

- **原始两次「清理超时」的直接根因仍未复现**（本轮新增的卡死路径是其家族成员，但错误串不同）。R9/R10 修复只关闭
  两个已证实的时序缺陷，不等于原始现场被复证关闭。
- 六扩展逐包主功能：本轮仍只验证 `pi-lens`（其余扩展目录在设备上存在但未登记加载）。
- 手机侧、正式包覆盖升级/恢复、二期文档预览与送模型：未涉及。
- AVD 上曾出现的"stop 60 s 未收敛且无 cleanupError"仍为未定级异常；本轮平板未再出现。
- 行为变化：stop 与启动准备竞态时最多等待剩余预算（约 3 s），实测最长 4.05 s 完成；正常停止不受影响。

## 9. 交付清单

- `patches/R10-prep-stop.patch`、`after-images/lib/engine_service.dart`、`after-images/test/runtime/r10_prep_stop_test.dart`
- `artifacts/pipocket-r10-debug.apk`（`73c4d6bd…`）
- `checks/BUILD-RESULT-R10.json`、`checks/SHA256.json`
- `evidence/host/`（红/绿/回归/analyze/build 日志 + 全部可复跑脚本）
- `evidence/tablet/`（稳定性、压力、准备时序、失败截图/采样/logcat、收尾前设备事件快照）
- 首轮证据仍在 `../DS2-R9/`，**未改动**。
