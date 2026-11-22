# DS1-R2 → DS5：EngineSetup / EngineService 逐块合并说明（对照 DS2-R1 + leader 小修）

**FACT**：本文件只写合入接口与逐块说明；未在本人副本叠任何未接受的 DS2-R2 产品，未改 DS2-R1 交付，未重打包资产。
**FACT**：本轮 DS1-R2 只改 2 个产品文件（`app/lib/engine_setup.dart«、`app/lib/engine_service.dart«）+ 1 个新测试；DS2-R1 的 EngineSetup 基于另一条基线（含 lens 资产、asset14 route），两边不能整文件互相覆盖。

## 1. 三方 EngineSetup 差异事实

| 来源 | sha256 | 关键块 |
|---|---|---|
| C3 基线 `app/lib/engine_setup.dart« | `f767612b76e88a6ec49dab7762efb05b89ef11c93bcfdbf2e985a4de78d08809« | 无异常类型；piCli 只返回路径（无判定） |
| DS1-R1 后像 | `7c866f373868766c1c94893575f46e5463a61eb03dd49615f07f87df4c0aff94« | 新增 EngineAssetsNotInstalledException；piCli 版本判定 |
| **DS1-R2 后像（本交付）** | `c983f6797134694d3da1e540e93d7391be654a30d450b67c495dfe6cddcc83ac« | 异常分为 NotInstalled/Unusable；piCli 分类；新增 hasRuntimeAssets |
| DS2-R1 产品后像 | `6ab5e90839d2ef0308f1efc7682b4c58efa53cb53245684ef3f3415541e97c15« | 新增 `ensureLens«/`_prepareLens«（lens 资产）；`resetEngineAssets« 扩为 forceResetBundle→LensAssets.reset→extractPi→retainLatest；piCli 仍抛 `StateError«（无类型化异常） |
| leader 小修后 DS2 文件 | `7bacd3be6943cb7f1a19b2c42a41d788b8809e9c9aa2400907a8f087d6442ccc« | `_prepareLens« 的 catch 改为 `catch(e,stack)+Error.throwWithStackTrace« |

**FACT 证据位置**：DS2 `product/app/lib/engine_setup.dart` 行 47-66（lens）、104-114（piCli）、226-235（resetEngineAssets）；leader `small-fixes/DS2-R1-small.patch« 与 `small-fixes/VERIFICATION.json«。

## 2. 逐块合并顺序（DS5 必须按块，禁止整文件覆盖）

1. **类字段与常量**：保留 DS2 的 `_lensEnsure«/`ensureLens«/`_prepareLens«（行 49-66，含 leader 的栈保留小修；若小修未合入先合入）、`_piRequired«/`_npmRequired«/`_tgzAsset«/`_npmTgzAsset«/`engineAssets«。DS1-R2 未动这些常量。
2. **异常分类块**：把 DS1-R2 的 **两个** 异常类（`EngineAssetsNotInstalledException« 收窄版 + `EngineAssetsUnusableException«）插在 `EngineAssetsStatus« 之后、`class EngineSetup« 之前。DS2 文件没有这两个类型，不存在冲突；不得只留 NotInstalled（否则 Unusable 会退回裸写路径）。
3. **piCli()**：用 DS1-R2 版本整体替换 DS2 的 piCli（DS2 行 104-114 是 C3 老版本，抛 StateError）。这是本任务的核心：可用→返回 cli；已有资产不可用→Unusable；从未有资产→NotInstalled。
4. **hasRuntimeAssets()**：DS1-R2 新增块紧跟 piCli 之后，直接取用；不依赖 DS2 lens 字段。
5. **lens 块**：原样保留 DS2 `ensureLens«/`_prepareLens« 与 leader 栈修（`catch (e, stack) { Error.throwWithStackTrace(StateError('lens 资产准备失败（$e）；可在引擎页点「重置引擎资产」重新安装'), stack); }«）。**不得**把 lens 错误改成 Unusable/NotInstalled（不在本任务分类范围，会扩大含义）。
6. **resetEngineAssets**：保留 DS2 行 226-235 的 lens 隔离 + extractPi + retainLatest 顺序；DS1-R2 未改此函数。注意 DS2-PRODUCT-REVIEW 已指出“两份 quarantine 只留最新”的保留范围问题仍待 DS5/leader 决策，不因本合入关闭。
7. **其余函数**（`manifestAssetVersion«/`manifestPiVersion«/`assetsStatus«/`ensureLibs«/`extractPi«/`extractNpm«/`_ensurePiHome«/`runPiVersion«）：DS2 与 DS1-R2 在这些块的差异只来自各自基线，按 DS2-R1 已接受后像保留；`_ensurePiHome« 仍是共同锁外的已知 OPEN（DS1-R1-O2），本任务未关闭。
8. **版本/资产口径**：DS1 线资产基线仍是 **13**；DS2 的 asset14/schema14 route 与真实 schema14 安装由 DS5 统一集成（按 `DS2-R1/patches/route-r1-vs-asset14-pi.patch« 的前置/结果 SHA），**不得**把 asset13 写回 manifest 覆盖 schema14，也不得把 DS2-R2 未接受产品叠进本副本。

## 3. EngineService 合并（DS1-R2 只加 2 个 hunk）

**FACT** DS1-R2 对 `engine_service.dart« 的两个 hunk（相对 DS1-R1 后像 `1c2fd92f…«）：
1. `_cliContext« 的 catch 列表加 `on EngineAssetsUnusableException { rethrow; }«；
2. `settingsTransaction« 加 `on EngineAssetsUnusableException catch (e) { throw RpcException(e.toString()); }«，其语义是“不可用 ⇒ 明确失败、保持原字节、不进入 `_preInstallSettingsWrite«”。

**合并要求**：
- 若 DS5 的 engine_service 底稿来自 DS1-R1 后像：直接应用本交付增量补丁 `product-engine-setup-unusable-R2.patch«。
- 若 DS5 在 DS2 基线上重建 engine_service：先按 DS1-R1 的 `INTERFACE-DS4-DS5-R1.json« 合入 settingsTransaction/_preInstallSettingsWrite/settingsTransactionOverride 等块（删除旧 `_startupSettingsTransaction«/`_settingsTransaction«/`_settingsIdleNoWriter«），**再**加 DS1-R2 的两个 hunk；不得让 Unusable 落进 NotInstalled 的安装前写分支。
- 保留 R1 的 helper 生命周期与 5s/1s 预算不动；DS1-R2 未改 `settings_file_lock.dart«。

## 4. 合入后的必跑验证（在最终字节）

1. `dart analyze« → 文本 `No issues found!«；
2. DS1-R2 用例（env `DS1R2_ROOT«/`DS1R2_NODE«，fixture 见 `checks/fixtures«）→ 6/6；
3. DS1 R1 host 三套 + 两个 leader repro（原文件）→ 全绿；
4. `tools/run-logic-tests.ps1« → exit 0/64 文件；受影响 runtime 8 文件 → 99/99；
5. 15 场景 harness → 15/15；
6. DS2 的 `startup4«（4 启动）与 lens 三文件（Windows/Linux 分开，不合并成 63/63）→ 按 DS2-R1 INTERFACE 的口径重跑；
7. 最终 APK 之前再核：powerline index.ts = `ffb03250…«、fixed-npm.tgz 已重打包并记录新 tgz/成员哈希、manifest 与真实资产一致。

## 5. 明确禁止（合入时）

- 整文件用 DS1 或 DS2 后像互相覆盖；
- 把 `EngineAssetsUnusableException« 改名/删除/并入 `NotInstalled«（会恢复无锁写退路）；
- 把 DS2 的 `ensureLens« 错误包装换成裸 `StateError«（丢 leader 栈小修）或把 lens 错误塞进 DS1 分类；
- 去掉 DS2 恢复入口（`resetEngineAssets« 的 lens 隔离）或 UI 的 crashed→stop→reset 路径；
- 用资产 13 覆盖 schema14，或用 DS2-R2 未接受产品替换本交付；
- 在未重跑上述验证前声称合并完成或设备通过。
