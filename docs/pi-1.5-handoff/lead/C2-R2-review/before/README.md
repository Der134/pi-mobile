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
