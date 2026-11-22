# C2-R5 证据与续做入口

**FACT**：本目录记录未完成的隔离工作，范围和关闭材料见 [REPORT.md](REPORT.md)，13 项逐项状态见 [TOOL_MATRIX.md](TOOL_MATRIX.md)。本目录的 `lens-assets-candidate.tgz` 和两个 C2 产品补丁是候选，不是可部署产品。

**FACT**：`lens-assets-candidate.json` 是候选归档逐文件清单，`license-candidate-mapping.json` 是候选许可线索，`grammar-upstream-evidence.json` 是原发布包的字节对比，不代表最终分发闭包或法律审核。历史输入与固定 CLI 见报告中的 C2-R4 相对路径。

**FACT**：`SHA256.json` 列出本目录其余文件的字节哈希；自身不纳入清单。原模拟器输出保存为 `avd.stdout.gz`，解压流的哈希见 `cleanup-result.json`。

## 本地复核

从仓库根运行：

```powershell
python docs/pi-1.5-handoff/C2-R5/verify_lens_assets.py
python docs/pi-1.5-handoff/C2-R5/verify_sha256.py
```

**FACT**：第一条会重写 `lens-assets-verification.json`，所以运行后若字节发生变化需重新生成 SHA 清单；第二条只读验证。固定输入、补丁检查和 C3 v2 的过程记录分别为 `input-check.json`、`realpath-check.json`、`lsp-recovery-check.json` 和 `c3-v2-combination.json`。

**UNKNOWN**：模拟器和设备执行入口依赖新建独立临时根、可用的 Android SDK、对应固定 debug APK、交接和逐阶段安全门；原临时根已经删除，不能直接重跑原步骤。`start_avd.py`、夹具、诊断补丁与各阶段采集脚本提供过程材料，仍需依次重建隔离环境并核对当前设备；不能作为生产安装脚本。

**FACT**：C3 设备交接后新增的安装器草稿和本机复核记录在 `handoff-20261105/`；可从仓库根运行 `python docs/pi-1.5-handoff/C2-R5/replay_asset_draft.py` 在新系统临时目录复跑草稿。该脚本会重写本目录相应复跑记录，且不执行 Android 或引擎启动。
