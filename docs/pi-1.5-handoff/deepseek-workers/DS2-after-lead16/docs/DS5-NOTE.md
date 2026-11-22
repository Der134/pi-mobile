# 交 DS5：引擎模块/lens 资产变更清单

**FACT｜本 worker 无产品改动、无测试补丁、无引擎模块改动**：交付目录只包含证据、脚本与文档。共享源码树（candidate-source.zip 解出的 TEMP 副本）未被修改；共享仓库 `F:/workspace/pi-mobile` 与 `F:/workspace/pi-mobile/pipocket` 无本 worker 的写入（见 `checks/REPO-STATUS.json`）。

**FACT｜独立 lens 资产未变**：
- `app/assets/engine/lens-assets.tgz` = `de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563`（13,596,385 B）
- `lens-assets-manifest.json` = `7ce8cf6a28937bf234072e6aa60285c737a1416c9f650311189100afd11d485c`（240,481 B，assetVersion 2 / piLensVersion 4.4.8）
- native CLI `libast_grep.so` = `ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def`（51,954,736 B）
- 因此**不需要**真实 bundle 重建清单；schema9 未触碰。

**观察项（供 leader 决定是否要产品修复，本 worker 未改）**：
- `app/lib/engine_asset_transaction.dart:12-18` 的 `_hash()` 用 FNV-1a 64 位后直接 `toRadixString(16)`；Dart int 为有符号，结果可能写成 `-xxxxxxxx…`（Android 真实 marker 实测：`piArchiveHash=-1924e28b8bc57417` 等）。内部 `isBundleInstalled` 用同一函数重算，功能上自洽；但跨工具/人读格式是有符号十六进制，建议 leader 复核是否作为独立缺陷登记。本 worker 不改产品。
