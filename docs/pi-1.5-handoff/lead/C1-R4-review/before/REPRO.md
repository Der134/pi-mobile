# C1-R4 重跑

**FACT**：主候选仍为 W3 13/1.5.0 + W4v2 + stable + C1v1 + guard + R2产品 + R2 tests。本包没有 App/引擎产品改动，不以 files 覆盖拼树。SDK README 仅采用652字节最小补丁，和原大补丁二选一。

**FACT**：首次新系统临时目录重建、逐步check/apply、源码/资产/依赖核验和本轮成功/失败原始日志均已归档。scripts/rerun.py 是冻结的组合重跑入口；本轮检查了它的命令展开与语法，未再次批跑所有充分验证的实验。各组成入口均有本轮实际日志；不要把组合入口的计划检查写成第二次全链执行。

```powershell
$packet = 'F:/codex/projects/2026-11-05/1-agents-project-todo-memory-c1/outputs/C1-R4'
$newRoot = Join-Path ([IO.Path]::GetTempPath()) ('pipocket-C1-R4-replay-' + [guid]::NewGuid().ToString('N'))
python -X utf8 "$packet/scripts/rerun.py" $newRoot --posix
```

**FACT**：入口拒绝已有目录，先验本包 SHA256，再调用原 C1-R3 bootstrap；后者核对当前736项、固定共享输入/包归档、App HEAD、manifest及七文件。输入变动立即停止，先定位差异。--posix 仅在 Ubuntu-26.04 WSL 可用时使用；去掉该参数不产生新的POSIX证据。所有新目录由运行者归档复核后按绝对范围检查清理。旧审批拒绝目录不得触及。

**FACT**：重跑使用本包官方源码、minimatch11.0.3、Node24.21.0 Linux、原 bundled npm和真实本地包归档；原 C1/C1-R2/C1-R3/W3/W4/leader归档与 Dart缓存仍是被绑定的共享依赖，不依赖旧临时目录。archives清单和来源见 ARCHIVES.json。原R3类型目录有73个旧重复副本；规范路径字节相同，差异完整保留，不能补回旧副本来宣称完全相同。

**UNKNOWN**：实体 Android/macOS/ARM32、外部OAuth及schema benchmark没有本轮新执行。macOS/ARM32完整守卫入口为 scripts/rerun-macos.mjs 与 scripts/rerun-arm32.mjs；传固定pi-apk目录及全新系统临时输出，外层限制60秒。Android由C3→C2→C4排程，以最终App UID/nativeLibraryDir/LD_LIBRARY_PATH/HOME/TMPDIR运行同等自建样本并记录进程关系/权限，C1没有操作设备。
