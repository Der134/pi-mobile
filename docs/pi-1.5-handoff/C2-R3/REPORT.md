# C2-R3 阶段性记录：C2 未通过

**FACT**：本轮未生成 Android CLI、真实 LSP 包或 APK，未运行 13 个 Android 工具，也未操作模拟器或两台真机；不能标记 C2 通过。依据本目录预检与基线记录。

## 输入与基线

**FACT**：本轮逐文件核验 C2 清单 115 项、C2-R2 当前清单 100 项、W4-followup 清单 130 项，文件大小与完整 SHA256 全匹配，且各目录未发现清单外文件。逐项见 `input-verification.json`。该比较只证明文件一致，不证明历史结论正确。

**FACT**：根 HEAD `69ec483749f2139a548b6e2de4df968ca04e81b9`；App HEAD `7182ed947b97aba909dd39858d0ac0455b53262f`。原始状态与命令保存在 `root-head.stdout`、`root-status.stdout`、`app-head.stdout`、`app-status.stdout` 和 `input-verification.json`。App 跟踪文件无变更，根仓库有既有修改和未跟踪文件；未清理其他工作的文件。依据 `baseline/tracked-status.stdout` 和两仓状态。

**FACT**：C2-R2 冻结时的 TODO.md SHA256 为 `5f9f48f5d8cf20abdca180832715f527f04f573aca94adddd316e232844b1d09`，本轮为 `af3135e7b8aeae77cf712e051d2063d288a5281a48839cd12f1749821b31f0bd`，其余与 C2-R2 基线 INPUTS 有交集的直接输入相同。依据 `../C2-R2/baseline/INPUTS.json`、`input-verification.json`。

**UNKNOWN**：TODO.md 发生变化的具体责任者及每处变更目的；需取得该两版的原始内容或对照记录。本轮未覆盖或回滚它。

**FACT**：以 App HEAD 跟踪内容，在本轮系统临时副本依次 check/apply W3 文本、复制 W3 pi.tgz、check/apply W4 v2、check/apply stable fixes，命令均退出 0；最终清单为 assetVersion 13、piVersion 1.5.0。W3 pi.tgz SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`；W4 patch SHA256 `ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`。逐文件前后散列与差异见 `baseline/tracked-files.json`、`baseline/final-files.json`、`baseline/differences.json`；命令见 `baseline/commands.json`。未叠 dialog-route 或 startup。

**FACT**：C3 的 `status-tests.patch` 对此稳定组合 check 退出 0，但没有应用，且此检查不验证与未来 C2 代码的组合。依据 `baseline/commands.json`。截至本轮检查，C3-R2 尚无 REPORT.md 可作为已完成的新接口或设备交接依据；需待 C3 明确交接并核对其最终产物。

## 当前会话入口

**FACT**：调用链为 `functions.exec` → `tools.exec_command` → Python。首次按要求运行 `preflight.py .../preflight-001` 时，脚本建立的默认沙箱临时目录内写入 `user.npmrc` 报 `PermissionError: [Errno 13] Permission denied`，随后临时目录自动清理亦报 WinError 5；尚未执行 ADB、Git 或网络命令。输出目录 `preflight-001/` 是空目录。此段为本次调用的工具输出记录，未伪造该脚本生成的原始日志。

**FACT**：随后将该进程的 TEMP/TMP 指向允许写入的 `C:\Users\12648\AppData\Local\Temp`，对新目录 `preflight-002` 重跑。ADB version 退出 0；`adb devices -l` 退出 1，原始错误为不能连接 daemon；官方 Git tag 查询退出 128、Rust HEAD 请求退出 6、npm registry 请求退出 1，均报告域名解析失败。完整 argv、cwd、退出码、stdout/stderr 和清理回读在 `preflight-002/`，调用结果在 `preflight-002-invocation.log`。ADB SHA256 `b4a6b455702684652cccf7b46258b29e653538904359a58fd4931cf3ef286b3f`。仅在本进程设置临时目录；未改全局网络或代理，未停止共享 ADB，也未开启独占 server。

**UNKNOWN**：当前会话不能从上述结果判定设备物理连接状态、网络全局状态、或 leader 同机成功与本次失败的具体原因。需要可连接既有 ADB 服务及解析并访问 GitHub、static.rust-lang.org、registry.npmjs.org 的本机执行环境，再原样重跑预检并读输出；入口成功后还必须取得并校验完整工具链与依赖。

## CLI、语言服务与接口

**FACT**：本机 NDK `source.properties` 显示 28.2.13676358。当前 PATH 上未列出 cargo、rustc、rustup；对 W1、C2、D:/Programs 的目录名检索未找到 typescript-language-server，也未在上述检索范围找到 rustc.exe。上述范围不能证明全机不存在。NDK 版本不是 Rust Android 构建证据。

**UNKNOWN**：官方 ast-grep 0.51.0 实际检出的 commit、Cargo.lock、固定 Rust/Cargo、Android 标准库、离线 crate 闭包及完整许可证、两次 Android ELF 构建和 ABI/interpreter/DT_NEEDED；需要可访问的官方源码及分发入口或经校验的离线输入。leader 记录中的 tag 字符串不能替代本轮检出和解析。

**FACT**：已审读 `../C2-R2/build_ast_android.py`；它为每次输出创建新的 CARGO_HOME，而本轮没有 vendor/config 或离线缓存，因此不能假设其可离线构建。尚无经过依赖准备的实际构建，未修改产品。可复用前须明确供应并验证独立 vendor/config，同时实际测试脚本及 ELF。

**FACT**：新增 `lsp_probe.cjs` 是待复跑的协议夹具，验证指定包版本并发送 initialize、didOpen、定义、引用请求，等待目标文件 TS2322 诊断，保存 JSONL。`node --check` 退出 0；这只验证语法，未启动真实 LSP 或验证夹具行为。需要已校验的完整 npm 包、许可证和依赖闭包后执行。

**FACT**：共享 `app/lib/engine_service.dart:570` 附近的 Node shim 和 `:676` 附近的 PATH/LD_LIBRARY_PATH 设置说明了现有进程管理入口。引擎与 cwd 仍由 EngineService/WorkspaceManager 路径管理；本次无产品适配，未确认 Android CLI 解包、执行权限、ABI、PATH、trusted/untrusted 或清理生命周期。依据现有源码及 `baseline/final-files.json`。

**UNKNOWN**：C3 与 C2 的最终运行用户、cwd、CLI/LSP/Node 路径、PATH 前缀、tmp、所有权和清理生命周期；需要固定资产后，在共享 EngineService 下的专用 Android 包实测并与 C3 最终补丁逐项对接，不能将候选路径视为已确认接口。

## Android 工具矩阵

**FACT**：下列所有行本轮均未在 Android 运行，缺少当前输入、原始输出、修复及设备证据；见各行关闭条件。宿主编译器 API 结果不能替代 LSP 或 Android 工具调用。缺 CLI、错误 ABI/权限和缺服务的故障注入也均未执行。

| 工具 | 后端与待取得证据 |
|---|---|
| pi_lens_activate_tools | pi + lens；实际激活和工具列表 |
| ast_grep_outline | Android CLI；受控源码输入及结构输出 |
| ast_grep_search | Android CLI；匹配输入及结果 |
| ast_grep_replace | Android CLI；预览、实际改写及前后差异 |
| lsp_navigation | TypeScript LSP；目标文件定义及引用 |
| lens_diagnostics | LSP；目标文件已处理及已知错误 |
| lens_diagnostic_mark | 真实诊断 ID；defer、suppress 写入及还原 |
| symbol_search | 实际索引；冷启动首轮及有界重试 |
| module_report | 实际项目索引及真实输出 |
| project_report | 实际项目索引、覆盖范围及真实输出 |
| read_symbol | 实际源码及定位结果 |
| read_enclosing | 实际源码位置及结果 |
| effective_config | 实际 lens 配置与结果 |

**UNKNOWN**：独立资产／APK 增量、安装体积、冷加载和冷索引、内存及释放；需绑定产物与源码依赖锁，在模拟器、手机、平板逐台测量。C3→C2→C4 的本轮设备交接也缺明确证据。正式覆盖安装和备份恢复由 W6-A 负责。

## 清理与复盘

**FACT**：本轮稳定基线系统临时副本已删除并回读不存在，逐文件哈希及构建步骤保存在 `baseline/`；第二次预检临时目录也已清理（`preflight-002/cleanup.json`）。没有安装包、设备配置或付费请求。首次预检默认沙箱临时目录清理曾报权限错误，尚无成功复读证据。

**INFERENCE**：入口差异与默认临时路径写入限制分别可能受会话执行配置影响；现有输出不能确定根因，可由同一时间、同一工具的执行配置对照推翻。项目现有隔离和证据规则足以覆盖本轮问题，无需新增永久规则。
