# C2-R4 首次阶段性交付（历史）：C2 未通过

**FACT（阅读入口更正，2026-11-05）**：本文件下文仅记录首次受限环境阶段。后续实际 Android CLI 构建及部分模拟器结果见 resume-20261105/REPORT.md；最新宿主诊断标记及环境失败记录见 continue-20261105/REPORT.md。leader复核、当前可用执行入口及许可证文本补证见相邻 lead/C2-R4-review/REVIEW.md。C2仍未关闭，不能把不同阶段结果混作同一执行环境或最终验收。

**FACT**：本轮取得真实 Windows 离线 LSP 与 pi 1.5.0 → pi-lens 4.4.8 → LSP 的调用结果，包括 trusted 与 untrusted 观察；没有 Android arm64 ast-grep、Android APK、模拟器或实体设备实测。不能关闭 C2。依据本目录 `offline-lsp-replay/`、`lens-host*/` 与 `preflight-001/`。

## 输入、预检和清理

**FACT**：逐项重算 C2 115 项、C2-R2 100 项、C2-R3 修订清单 63 项、W4-followup 130 项、C2-R3-review 57 项，全部大小与 SHA256 相符；每项期望与实测见 `input-verification.json`。C2-R3 历史报告未覆盖；修订后的探针与离线归档列在其清单及本轮直接输入中。根、App HEAD 与 status 的原始输出见 `root-head.stdout`、`root-status.stdout`、`app-head.stdout`、`app-status.stdout`。

**FACT**：收尾再次核对直接输入 18 项，哈希均与本轮冻结值一致；见 `input-final.json`。`verify_evidence.py` 对 LSP 锁文件匹配、untrusted 拒绝、trusted 定义／引用／目标诊断及部分覆盖标记进行 8 项证据断言，全部为 true；见 `evidence-check.json`。这些断言不覆盖 Android。

**FACT**：先运行 `preflight.py`，仅将进程 TEMP/TMP 指向允许写入的用户系统临时目录；ADB version 退出 0，ADB devices 退出 1，错误为无法连接 daemon；官方 tag 查询 Git 128（GitHub DNS 失败）、Rust curl 6（DNS 失败）、独立 npm 请求 1（registry DNS 失败）。原始 stdout/stderr、完整 argv 和 cwd 在 `preflight-001/`，调用链为 `functions.exec` → `tools.exec_command` → Python subprocess。没有更改全局网络或代理、停止共享 ADB、开启独占 server。leader 先前成功只能证明其当时的会话，不能替换本次输出。

**UNKNOWN**：本次与 leader 会话环境差异的确切原因、设备是否物理在线和官方入口在其他进程的可达性；需能访问现有 ADB 服务及三个官方源的本机执行配置，重新运行相同预检并核对输出。ADB 问题不等于全机不可访问。

**FACT**：C2-R3 原首次预检异常的精确临时路径来自当时工具输出，本轮对该路径单独 `os.stat` 返回 WinError 3；见 `c2r3-orphan-check.json`。该路径位于本会话允许写入的目录范围之外，本轮没有删除或访问其他 worker 目录。

**UNKNOWN**：原沙箱命名空间中该目录是否仍存在；当前查不到原路径不证明跨会话目录被清理。需要原命名空间或可核实的清理回读。

## 离线 LSP 与许可

**FACT**：独立验证两份官方归档的 SHA256、大小及 sha512 integrity，并与归档 package-lock 的版本、URL、integrity 一致；见 `lsp-package-check.json`。包为 typescript-language-server 5.3.0 与 TypeScript 5.9.3，包和随附 LICENSE／TypeScript ThirdPartyNotice 在 `../lead/C2-R3-review/offline-lsp/`。通过 `../lead/C2-R3-review/replay-lsp.py` 在本轮全新系统临时目录离线解包，以 Node 24.21.0 启动真实服务，命令退出 0。

**FACT**：原始 stdio 协议 `offline-lsp-replay/probe/protocol.jsonl` 表明 initialize、打开隔离 `sample.ts`、定义位置、包含声明及两个调用的 3 处引用、目标文件 TS2322；结果文件在 `offline-lsp-replay/probe/result.json`。这是 LSP 协议，不是 C2-R2 的编译器／语言服务 API 探针。

**FACT**：服务器 `cli.mjs.map` 含 239 个来源路径，其中可辨识 commander、semver、vscode-jsonrpc 等多项第三方包；逐路径清单与 source map 哈希见 `lsp-bundled-sources.json`。它们说明需要审查的 bundle 材料，不等于锁定版本或许可结论。

**UNKNOWN**：服务器 bundle 中第三方版本、完整许可证原文和分发义务；需取得对应构建锁及各组件许可证并核对映射。两个 npm 包及其顶层声明不足以证明闭包。尚未将归档加入产品或 APK。

## 真实 lens 发现和诊断（仅 Windows）

**FACT**：用 W3 pi.tgz、C3 固定 npm 归档（提取前校验完整 SHA256、拒绝包含 auth.json 的归档）、本地 faux 驱动真实 pi 与 lens；隔离 HOME、agent、cwd、tmp、PI_LENS_HOME，设置 `PI_LENS_DISABLE_TOOL_INSTALL=1`。版本和资产哈希在 `lens-setup.json`；faux 只产生模型响应，没有替换工具实现或发计费请求。

**FACT**：默认 untrusted 的两轮 `lsp_navigation` 返回 `no_server`；`lens_diagnostics` 显示目标文件 0 确认、1 未确认，不能解释为无诊断。日志明确记录 `project is not trusted (host isProjectTrusted() === false)`；原始结果和日志在 `lens-host/`。

**FACT**：对本轮自建隔离样本以 pi 的 `--approve` 运行 trusted 情况，未更改用户工作区信任设置。lens 的受控工具目录发现两个包，从 `typescript-language-server.cmd` 以 `--stdio` 启动真实服务，并由固定 lens 源码在启动环境传入解析到的 `TSSERVER_PATH`；见 `lens-host-trusted/sessionstart.log`、`lens-host-trusted/command.json`。本次 Windows 命令垫片是测试夹具，不能作为 Android 启动入口。

**FACT**：trusted 下 `lsp_navigation` 定义返回 1 处、引用 3 处，分别重复两次；`lens_diagnostics` 记录 TypeScript 对目标文件确认 1/1，并返回 `[typescript:2322]`。样本未放入 tsconfig，lens 明确说明使用推断设置；辅助 typos 服务器未响应，覆盖为部分而非全项目无问题。全部输入、工具结果和详细覆盖状态见 `lens-host-trusted/input.json`、`lens-host-trusted/lens-raw.json`。已保存 untrusted、trusted 原始结果，不能因外层退出 0 混同业务通过。

## Android 与 C3 接口

**FACT**：本轮在真实 lens 发现调用之后才重建系统临时 App 基线：共享 HEAD → W3 文本及固定 pi.tgz → W4 v2 → stable fixes；每一补丁 check/apply 均退出 0，资产复读 13／1.5.0。W3 pi.tgz SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，W4 v2 SHA256 `ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`。逐文件起止哈希和 25 项差异在 `baseline/`。没有重复 dialog-route 或合入 startup。

**FACT**：C3/status-tests.patch 与 C3-R2/status-tests.patch 均为 SHA256 `ac25f7f9d82c3e93d28419ab2e54363d4e0096fc48d4d20a71f739cfd1e4c522`；原 C3 补丁对本轮 stable 基线 check 退出 0，未应用。C3-R2 REPORT 指出 C2/C4 环境接口尚不可核实；两者哈希及报告哈希见 `c3-interface.json`。适用检查不证明运行组合安全。

**UNKNOWN**：Android 应用用户、工作目录、CLI/Node/LSP 的实际安装路径、PATH、临时目录、清理生命周期、权限、ABI、TSSERVER_PATH、trusted/untrusted 行为及与 C3 环境接口的集成；必须在绑定具体 APK 和资产的隔离设备上核验，并由 EngineService 统一进程环境。

**UNKNOWN**：官方 ast-grep 0.51.0 检出提交对象、Cargo.lock、Rust/Cargo 与 Android 标准库、离线 crate 闭包、许可证、两次 Android arm64 构建及 ELF/API 核验；当前官方 Git/Rust 入口 DNS 失败，没有产生 Android 产物。需可访问官方源与分发地址或提供可核验的离线官方源码、固定工具链、target 和 crate 缓存；随后修正 C2-R2 构建脚本对全新 CARGO_HOME 的依赖配置，再真实 `--locked --offline` 构建和检查。不得以 NDK clang、固定 tag 字符串或 Windows CLI 代替。

**UNKNOWN**：两设备和模拟器的可用性、C3→C2→C4 交接、APK/资产大小增量、安装体积、冷加载、冷索引、内存及释放；需要 ADB 实际可达、专用调试 APK 和逐设备结果。正式覆盖安装与备份恢复仍由 W6-A 负责。

## 13 工具对账

**FACT**：以下 Android 条件、输入、输出、故障注入均未执行；状态为 UNKNOWN，不以本轮 Windows 实测替代。关闭条件依赖真实 Android 进程、固定 CLI／LSP、专用隔离样本和原始输出。宿主仅实际执行了激活、导航和诊断。

| 工具 | 后端及尚需 Android 证据 |
|---|---|
| pi_lens_activate_tools | pi + lens；激活返回及工具生效 |
| ast_grep_outline | Android CLI；结构输入及结果 |
| ast_grep_search | Android CLI；真实匹配 |
| ast_grep_replace | Android CLI；预览、实际写入及差异 |
| lsp_navigation | TypeScript LSP；定义及引用 |
| lens_diagnostics | TypeScript LSP；目标文件覆盖及已知诊断 |
| lens_diagnostic_mark | 真实诊断 ID；defer/suppress 分列，写入与恢复 |
| symbol_search | 项目索引；冷索引初始状态和有界重试 |
| module_report | 项目索引；真实样本结果 |
| project_report | 项目索引；真实覆盖范围及结果 |
| read_symbol | 项目索引／源码；定位结果 |
| read_enclosing | 源码及位置；结果 |
| effective_config | lens 实际配置及输出 |

**UNKNOWN**：缺 CLI、错误 ABI／权限、缺语言服务的 Android 故障注入、实际替换与标记写入结果，均需在独立测试资产上执行。

## 收尾与复盘

**FACT**：本轮 LSP／lens 临时目录与 App 基线临时目录删除并复读不存在；记录在 `cleanup.json`。两次 pi 外层进程退出 0；日志记录的相关 PID 在本会话 `Get-Process` 不可见，`tasklist` 查询退出 1 并返回用户名或密码错误，原始字节见 `tasklist.stderr`。没有操作或安装设备，也未更改共享 App、公共 pi.tgz、桌面 .pi 或用户配置。

**UNKNOWN**：仅靠本会话 PID 可见性不能证明所有系统命名空间中子进程均结束；需要具备适当进程查询权限，按已记录的进程及任务路径核实。清理目录成功也不能替代此判据。

**INFERENCE**：本轮 `no_server` 与 untrusted 拒绝直接相关，trusted 运行得到对应成功结果支持此解释；若同一 untrusted 条件下出现成功启动，应重新核验。现有信任、原始证据与禁止把空诊断当通过的规则足够，无须新增永久规则。
