# C2：pi-lens Android 适配——未完成交接

**FACT**：本交接没有关闭 C2。已建立指定稳定基线、复核输入、纠正旧探针并在 Windows 真实 pi RPC 上做样本调用；未能在 Android 模拟器运行或产出 Android lens 实现补丁。不得据此宣布六包可用或进入正式发布。依据：本目录 `logs/`；`lead/W4-followup/REVIEW.md`。

## 基线、隔离和输入

**FACT**：根 HEAD `69ec483749f2139a548b6e2de4df968ca04e81b9`，独立 App HEAD `7182ed947b97aba909dd39858d0ac0455b53262f`；完整开工状态见 `logs/root-status.stdout`、`logs/app-status.stdout`。共享 App 的已跟踪文件开工时无修改；仓库均有未跟踪/其他已有工作，不能称整个仓库干净。各输入完整 SHA256 与长度见 `INPUTS.json`，跟踪文件逐项散列见 `logs/tracked-inputs.json`。

**FACT**：从共享 App 跟踪文件的当前字节建立系统临时副本，依次执行 W3 文本补丁、复制候选资产、W4 v2、stable 补丁；每个补丁的 `git apply --check` 和 apply 退出码均 0，记录见 `logs/commands.json`。W3、W4、stable 每步 manifest 均为 `assetVersion=13, piVersion=1.5.0`，pi.tgz SHA256 均为 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`（`logs/w3.json`、`w4.json`、`stable.json`）。未叠 dialog-route 或 startup 候选。`W4-followup/SHA256.json` 所列 130 项逐一核验匹配，记录 `logs/followup-hashes.json`。

**FACT**：隔离 npm 依赖固定副本 13,579 文件、231,128,930 B，逐文件来源与副本 SHA256 对比一致，见 `logs/npm-inputs.json`；复制过滤 auth.json。npm 根 package.json 与 lock 的 SHA256 分别为 `2cce1aa5e674561ba9c571f1a0d3ade962d09e1903cfcde1affbdb4e7421ca23`、`eec87a22081654b34eb658f63a8ef1bd5b0c17d71ce8dad62b0dbd327e413cdd`，与 W1 guard 一致。只复制 npm 子树；未读取或复制真实 auth.json。CLI 本身可能在隔离 agent 目录初始化空文件；无用户凭证进入夹具。整个进程树的网络行为未独立审计。

**FACT**：系统默认 AppContainer 临时路径创建子目录失败 `WinError 5`，原始首轮记录保留于 `logs-attempt1/`；明确使用 `C:\Users\12648\AppData\Local\Temp` 后基线成功。历史工作目录标识见 `work-location*.json`，它们只是溯源信息，复现不依赖目录继续存在。

## Android 受阻

**FACT**：`adb devices -l` 退出 1；`adb nodaemon server` 以退出码 3221226505 失败，stderr 为 `failed to create fdevent interrupt socketpair: Invalid argument`。命令及 cwd、超时和原始输出见 `logs/adb-commands.json`、`adb-0.*`、`adb-1.*`。

**UNKNOWN**：模拟器、手机 `3B1647011PA00000`、平板 `02888C1205441540` 当前在线状态、ABI/权限、语言服务和 13 项设备调用结果均未能复测。要关闭，先恢复本执行环境的 ADB 服务，准备本 worker 专用模拟器，再按 C3→C2→C4 预约物理设备，由 W6-A 进行恢复方案验证和正式覆盖验收。

**FACT**：W4 原 Android T4 使用了不符合 schema 的激活参数，后续工具又未激活，不能作为 AST-grep ABI 失败的实测。依据：`W4/android/W4-E3.md` T4。固定包的 `@ast-grep/cli@0.51.0` 和 `@ast-grep/napi@0.51.0` 平台包清单不含 Android；这是包供应链事实，不能代替设备运行失败证据。禁止将 Linux arm64 glibc 包当作 Android 包。

## 真实 RPC 样本与测试补丁

**FACT**：Windows x64、Node `v24.21.0`、W3 pi 1.5.0、pi-lens 4.4.8，在隔离 home/agent/cwd/tmp 下，通过真实 RPC 与本地 `createFauxCore` 驱动工具；原始输入、模型帧、工具结果、stderr、退出码和前后样本分别在 `logs/host-run/probe-input.json`、`lens-raw.json`、`probe-result.json`、`command.json`。无真实供应商模型请求；不能推断所有子进程的网络活动均被阻断。

**FACT**：主机调用成功：激活 5 个惰性工具、outline 三项、AST 搜索 `alpha(2)`、read_symbol、read_enclosing、module_report、effective_config、replace 预览及对隔离样本 `alpha(2)`→`alphaRenamed(2)` 的实际写入。`lens_diagnostic_mark` 对自行给出的非真实 diagnostic 做 defer 返回成功；这只验证 schema 和会话标记路径，不能证明对真实诊断的标记或 suppress 写入。`lens_diagnostics` 明示无文件经 LSP 确认，不能记为零问题；`lsp_navigation` 返回 `no_server`。首次 `symbol_search` 与 `project_report` 返回后台索引构建中，见原始结果。

**FACT**：第二个独立 Windows 会话中，两项在冷构建后再次调用：`symbol_search` 找到 `sample.ts`，`project_report` 报告覆盖 1/1 文件；样本的 replace 差异见 `logs/host-run2/sample.diff`。原始帧和当次执行脚本保存在 `logs/host-run2/`；这仍不是 Android 证据。

**FACT**：`test-fixture.patch` 只修 W4 归档的 p4c/p4d 测试副本：先激活，再使用 `rewrite`/`apply`、`operation`、`path`/`line`/`message`；defer 消息明确是假诊断。`logs/test-patch-check.json` 为独立副本上 check/apply 均 0。此补丁不是产品或包适配补丁；实际应用到工作副本的 repro 目录并重跑后仍需核验具体结果。`lens-probe.mjs` 是本轮更新后的可复跑样本，`logs/host-run/source/lens-probe.mjs` 保存首轮实际执行版。

**FACT**：本轮没有改 App 源码；没有重跑 `dart analyze` 或完整逻辑套件。当前稳定基线的完整逻辑结果仍 UNKNOWN，不能沿用历史 62/62。自编脚本语法检查及其退出码见 `logs/syntax-commands.json`，该检查不代表 Android 功能通过。

## 13 工具：资源、授权、写入与状态

**FACT**：以下资源和行为依据固定包 `dist/index.js`（SHA256 `59e40189c1b4c00b5bd928ee93f474762b9df8530debca90eb363d5ab2c1749c`）及其 `package.json`；Android 一列均 UNKNOWN，不能用 Windows 结果替代。表中的“源文件写入”不排除索引、日志或会话状态写入。所有访问仍受工作区文件权限及 pi/lens 的信任、编辑保护影响；不能从单个成功样本推定其他路径或权限。

| 工具 | 直接所需或条件资源 | 对工作区源文件写入 | Windows 本轮；Android |
|---|---|---|---|
| `pi_lens_activate_tools` | lens 本身；允许的惰性工具列表 | 否 | 合法 5 名成功；Android UNKNOWN |
| `ast_grep_outline` | 可执行 ast-grep CLI、对应语言支持；项目信任影响 PATH 回退 | 否 | TypeScript 样本成功；Android UNKNOWN |
| `ast_grep_search` | 同上，AST pattern；CLI 与 NAPI 是不同路径 | 否 | `alpha(2)` 成功；Android UNKNOWN |
| `ast_grep_replace` | 同上；`rewrite`、预览和实际应用；编辑保护及文件权限 | `apply=true` 可写 | 预览和隔离副本写入成功；Android UNKNOWN |
| `lsp_navigation` | 对应语言 LSP server、启动命令及运行时；操作所需文件访问 | rename 等操作在应用时可写 | definition 返回 no_server；Android UNKNOWN |
| `lens_diagnostics` | 对应 LSP/linter、规则/配置、文件及其运行资源；不同来源分别有覆盖边界 | 不以本次调用断言源码写入 | 没有 LSP 确认文件，非 clean；Android UNKNOWN |
| `lens_diagnostic_mark` | 文件、行、消息及处置；suppress 还需规则和真实可重定位诊断 | suppress 写 inline ignore；defer 会话态 | 假消息 defer 可达；真实诊断/suppress 未验；Android UNKNOWN |
| `symbol_search` | 工程索引及文件；构建与解析依赖语言、配置和可用后端 | 不以本次调用断言源码写入 | 首次冷索引未就绪，重试找到样本；Android UNKNOWN |
| `module_report` | 文件、模块分析和可用索引/解析资源，冷缓存可能降级 | 不以本次调用断言源码写入 | 样本返回 2 exports/3 symbols；Android UNKNOWN |
| `project_report` | 工作区、工程图/索引及其解析资源 | 不以本次调用断言源码写入 | 首次后台构建中，重试覆盖 1/1；Android UNKNOWN |
| `read_symbol` | 样本文件及符号解析/索引资源；记录已读覆盖 | 不写源文件 | 返回 alpha 实体；Android UNKNOWN |
| `read_enclosing` | 样本文件及定位/解析资源；记录已读覆盖 | 不写源文件 | 返回包围函数；Android UNKNOWN |
| `effective_config` | lens 默认值及存在的配置文件 | 不写源文件 | 返回聚合配置；Android UNKNOWN |

**UNKNOWN**：表中工程图、索引、符号解析在 Android 的具体后端组合及每项支持语言的完整依赖，需逐工具跟踪真实调用、移除/恢复 WASM 或 CLI 对照并核对资源解析日志，不能把它们统称“纯 JS 已可用”。

## 路线、版本和资产接口

**FACT**：固定包自带的 Android/Termux 说明建议从 Rust 源构建 ast-grep 并通过 PATH 寻找；其已证范围仅启动与服务发现，未测 ast_grep_search 端到端，而且 PATH 回退受项目可信状态影响。说明明确 NAPI 与 Biome 无 Android 构建。`dist/index.js` 中 outline 和 replace 的调用路径实际检查 `astGrepClient.ensureAvailable()` 后使用 CLI，不应把两者一概归因为必须有 NAPI。

**INFERENCE**：优先验证固定 ast-grep 0.51.0 的可审计 Android 原生 CLI 构建、配合实际需要的 LSP；这是复用现成客户端接口的候选，可能被 Android 私有目录执行限制、目标 ABI、trust、性能或 lens CLI 参数差异推翻。需保留 CLI 版本、源码 commit、Cargo.lock、Rust/NDK 版本、构建命令、源码许可、构建产物 SHA256/大小、依赖及可复现比对。当前未找到 Cargo；NDK `28.2.13676358` 的 Android clang 路径存在，但这并非完成构建的证据。没有下载或执行不明二进制。

**FACT**：可供比较的现成资源：`web-tree-sitter@0.25.10`（包声明 MIT）及其 `tree-sitter.wasm` 205,488 B，SHA256 `f38dcc4b43b818f9a0785bc1c6d5611a75ac4cdd428ff3f02757c34ca4e46d7f`；固定包 TypeScript grammar 2,342,690 B，SHA256 `8515404dceed38e1ed86aa34b09fcf3379fff1b4ff9dd3967bcd6d1eb5ac3d8f`，包旁 provenance 指 `tree-sitter-wasms@0.1.13`。Windows 主机 parser 测试成功，输出 `logs/wasm-host.stdout`。grammar 完整许可证、传递资源、Android 可运行性和安装后体积均 UNKNOWN。WASM 解析树并不自动实现 ast-grep pattern、rewrite 或 LSP 语义，不可称为等价替代。

**UNKNOWN**：可用的完整 Android CLI 构建、NAPI 适配、语言服务依赖闭包、产物许可证核对、APK 增量与内存/CPU 成本尚未得到，因此不能交付声称可应用的产品补丁或安装脚本。包的上游认证范围为 `>=0.86.1 <1.5.0`，pi 1.5.0 不在认证范围；Windows 本轮可调用并不能改变这一事实（固定包 `docs/release-qa-baseline.md`）。

**INFERENCE（接口需求，交 C3）**：资产安装接口应按版本和 ABI 精确绑定、校验 SHA256、部署可执行文件及其全部运行依赖到 Android 实测允许执行的位置；向由 EngineService 启动的进程提供受控 PATH/运行时路径，传给同一进程树中的 CLI 与语言服务，并分别处理项目可信状态、失败原因及回滚。具体目录、Android 加载策略和安装事务应经真实设备验证，不能直接假设 App 私有目录可执行。版本/许可证/尺寸清单随资产交接，不能将新二进制擅自混入公共 pi.tgz。

**INFERENCE（状态需求，交 C4）**：展示 CLI 不存在/ABI 不兼容/启动权限失败、语言服务未安装或启动中、诊断未覆盖文件、索引构建中、项目未信任等可证状态；状态必须来自实际探针或已知安装配置。不得把“未诊断”显示为零问题，也不能用展示或降级取代功能。

## 未关闭项目与可执行关闭条件

1. **UNKNOWN**：Android 13 工具。恢复 ADB，启动专用模拟器，完成正确 schema 的真实 pi RPC 调用；保存逐项输入、原始响应、平台/ABI、退出码和完整写入差异。
2. **UNKNOWN**：CLI 适配。取得已锁源码与许可证，搭建可复现的 Rust/Android NDK 交叉构建，生成可校验 Android arm64 产物，分别实测不存在、错误 ABI、不可执行/路径、正确构建四类情况，并在 trusted/untrusted 项目比较。
3. **UNKNOWN**：导航和诊断。固定具体语言服务/运行时及完整依赖、许可证、版本、大小；在含已知错误和定义引用的真实代码样本上验证成功及缺服务报错，保留文件覆盖与实际诊断；离线/启动失败不能判 clean。
4. **UNKNOWN**：mark。先以真实诊断产生可复核 identity，再在受控副本测试 defer 和 suppress，保存源文件差异、还原及复读；假诊断 defer 不能关闭此项。
5. **UNKNOWN**：WASM 替代。锁资源来源和许可证、实测 Android WebAssembly、内存/体积；如试图代替 ast-grep，还需完整 pattern/rewrite 语义和错误对照。只跑 parser 不够。
6. **UNKNOWN**：物理设备。按 C3→C2→C4 协调，W6-A 完成恢复验证后分别在手机/平板执行核心能力、资源和稳定性验收，记录前台/截图/配置恢复；正式交付另由 W6-A 负责。

**INFERENCE（可复用经验）**：保留 schema 真实参数、启动后台构建后的重试、诊断覆盖信息和运行环境，可避免把工具注册、空诊断、供应链清单误写为设备能力。现有 AGENTS 规则已覆盖证据与隔离，未发现必须升级为新永久规则的独立根因。
