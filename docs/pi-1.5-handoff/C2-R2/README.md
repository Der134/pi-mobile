# C2-R2 复跑说明

**FACT**：`REPORT.md` 为当前阶段结论。所有原始记录、C2/基线输入哈希、C3 比较、诊断夹具和工具链预检保存在本目录；没有 Android 实跑结果。`SHA256.json` 为本目录逐文件校验清单，不含清单自身。

**FACT**：`ts-offline-probe.cjs` 是宿主机编译器 API 探针，不是 LSP 测试；设置 `C2_TYPESCRIPT_ROOT` 为已核对的 TypeScript 5.9.3 目录后用 Node 执行即可。`prerequisites/` 是首次失败、`prerequisites-2/` 是修正后原始记录，任何重跑应另建输出目录。

**UNKNOWN**：`build_ast_android.py` 需要联网或经可信渠道先取得并独立校验官方 0.51.0 Git tag 的完整 commit、Cargo.lock SHA256、明确版本的 Rust/Cargo、Android target 标准库和完整离线依赖。它会拒绝缺参、脏源码及不匹配 tag/lock；它没有验证通过实际构建。源码依赖若无 vendor/config 将因新隔离 CARGO_HOME 离线失败，需先在隔离目录准备经过审计的依赖，不能读取或升级全局环境。

```powershell
$env:C2_AST_SOURCE = '<独立源码目录>'
$env:C2_AST_COMMIT = '<独立核验的完整40位commit>'
$env:C2_AST_LOCK_SHA256 = '<独立核验的64位SHA256>'
$env:C2_RUST_VERSION = '<实际锁定版本>'
$env:C2_RUSTC = '<独立工具链rustc.exe>'
$env:C2_CARGO = '<独立工具链cargo.exe>'
$env:C2_BUILD_OUTPUT = '<系统临时目录下此前不存在的输出目录>'
python docs/pi-1.5-handoff/C2-R2/build_ast_android.py
```

**FACT**：成功运行构建脚本仍需独立读取构建产物、检查 `llvm-readelf` 的 ABI、interpreter 和动态依赖、记录许可证与两次构建哈希，并在设备测试权限与执行。不得直接把产物作为已完成的 App 资产。不要从主机目录复制 `auth.json`；不访问真实 provider。

**FACT**：设备复查使用 `C2/device-check.py`，`C2_DEVICE_OUTPUT` 必须指向新目录；不启动独占的 adb 服务。先完成 C3→C2→C4 交接再动实体设备。实体覆盖、签名和备份恢复由 W6-A 负责。

## leader 复核补充（2026-11-05）

**FACT**：ADB 原始命令记录的准确路径是 [device-check/adb-commands.json](device-check/adb-commands.json)。本目录的 `check_evidence.py`、`final_checks.py`、`cleanup.py` 等为历史执行脚本，绑定原输出目录或已经清理的临时副本；不要直接作为新轮复跑入口，不能覆盖归档记录或操作其他任务目录。

**FACT**：leader 当前环境的原生 ADB/Git/curl/npm 检查成功；这不改变本目录历史失败。可用 [preflight.py](../lead/C2-R2-review/preflight.py) 先检查新会话环境，唯一参数为不存在的新证据目录。脚本只查询入口，不下载工具链、不安装设备；退出0后仍应核对设备列表和tag输出。

**UNKNOWN**：当前worker环境是否具备同等访问能力仍需实际运行。后续按 [C2-R3完整续做要求](../lead/C2-R2-review/C2-CONTINUE.md)执行；完整复核见 [REVIEW.md](../lead/C2-R2-review/REVIEW.md)。原README和清单保存在对应review的before目录，原始失败日志未改。
