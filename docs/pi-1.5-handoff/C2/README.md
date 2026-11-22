# C2 交接与重跑

**FACT**：本任务未完成；先读 `REPORT.md`。`test-fixture.patch` 只适用于 W4 `packages/evidence/repro/` 的隔离副本，不是 lens 产品修复。`logs/` 保留本轮原始结果，`logs-attempt1/` 保留第一次临时目录错误；`INPUTS.json`、`logs/tracked-inputs.json`、`logs/npm-inputs.json` 和 `SHA256.json` 分别绑定主要输入、App 跟踪输入、复制的 npm 输入及交付物。

## 在新的隔离输出目录重跑 Windows 样本

**FACT**：脚本需要 Windows、Python、git、Node `D:\Programs\nodejs\node.exe`、指定 W3/W4 交接材料以及 W1 的当前 npm 依赖源；它不需要本轮临时目录。重跑前先核对原 npm 与 `logs/npm-inputs.json` / W1 包锁一致；若变化必须先比较，不要直接覆盖结果。脚本不复制 auth.json，但 pi 会在隔离 agent 内生成自身空配置文件；不可将该文件复制进证据。

```powershell
Set-Location F:\workspace\pi-mobile
$env:C2_OUTPUT = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C2\rerun-unique-name'
# 选一个此前不存在的输出目录；脚本拒绝覆盖已有 logs。
python docs/pi-1.5-handoff/C2/setup.py
if ($LASTEXITCODE -ne 0) { throw 'baseline failed' }
python docs/pi-1.5-handoff/C2/prepare-runtime.py
if ($LASTEXITCODE -ne 0) { throw 'runtime preparation failed' }
python docs/pi-1.5-handoff/C2/build-test-patch.py
if ($LASTEXITCODE -ne 0) { throw 'patch check failed' }
$env:C2_RUN = 'host-run'
python docs/pi-1.5-handoff/C2/run-host.py
if ($LASTEXITCODE -ne 0) { throw 'host probe failed' }
```

**FACT**：`run-host.py` 在新 agent 的 `extensions/` 安装 faux 扩展，设置 `W4_ROOT`、`W4_CLI`、`W4_NODE`、HOME、USERPROFILE、TMP/TMPDIR，并运行候选 pi 1.5.0 和精确复制的 lens 入口。faux 仅提供本地响应；`--offline` 本身不是完整网络隔离证明。`lens-raw.json` 的每个 `tool_execution_end` 和 `agent_settled` 才是结果；外层脚本退出 0 只代表脚本走到终点，不代表每项工具成功。

**FACT**：`wasm-probe.mjs` 是直接解析器能力实验，不经过 lens AST-grep；不可当作 `ast_grep_*` 或 Android 证据。设备检查单独运行 `python docs/pi-1.5-handoff/C2/device-check.py`；2026-11-05 lead修订：优先使用已存在的SDK adb，允许C2_ADB指定可执行文件；仅检查version/devices，不运行nodaemon server。默认写入lead/C2-review下唯一目录，也可用C2_DEVICE_OUTPUT指定一个尚不存在的目录；原始logs/adb-*不会被覆盖。旧脚本快照见lead/C2-review/before。

**UNKNOWN**：语法检查和 Windows 实测不能证明 Android 补丁、设备功能或完整逻辑套件通过。详见 `REPORT.md` 的逐项关闭条件。
