# C2-R2：部分推进，未通过、未关闭

**FACT**：本轮重新验证设备、隔离基线和输入，确认 TypeScript 5.9.3 在宿主机离线返回真实定义和诊断；没有 Android CLI 产物、语言服务产物、产品补丁或 Android 13 工具结果。不得将 C2 标为通过。原 C2 报告和日志未覆盖。依据 `device-check/`、`baseline/`、`prerequisites-2/`。

## 输入与隔离

**FACT**：根 HEAD `69ec483749f2139a548b6e2de4df968ca04e81b9`，App HEAD `7182ed947b97aba909dd39858d0ac0455b53262f`；两仓状态完整原文在 `baseline/logs/*status*` 和 `verification/*status*`。App 状态有原有未跟踪文件，不能称整仓干净。

**FACT**：C2 修订清单 115 项逐项匹配；C2 本次 npm 输入与原 C2 的 13,579 项逐路径、字节数和完整 SHA256 相同，差异 0。W4-followup 清单逐项核验；W3 → W4 v2 → stable 各 check/apply 退出 0；最后 manifest 13/1.5.0，pi.tgz SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`。未叠 dialog-route 或 startup。依据 `verification/c2-checks.json`、`verification/npm-comparison.json`、`baseline/logs/commands.json`、`baseline/logs/stable.json`。

**FACT**：C3 现有 `REPORT.md` 称 C2/C4 环境接口尚未提供；其 `status-tests.patch` 对本次 stable 副本 `git apply --check` 退出 0，但未应用，也未证明其与未来 C2 产品实现无冲突。依据 `verification/inputs.json`、`verification/commands.json`。

## 设备及权限边界

**FACT**：当前调用 `functions.exec` → `tools.exec_command` → Python `subprocess.run`；工作目录 `F:\workspace\pi-mobile`。脚本使用 `D:\Android\sdk\platform-tools\adb.exe`，SHA256 `b4a6b455702684652cccf7b46258b29e653538904359a58fd4931cf3ef286b3f`，版本 37.0.1-15733141：version=0，devices -l=1，stderr 为 `daemon not running`、`could not read ok from ADB Server`、`failed to start daemon`、`cannot connect to daemon`。完整原始输出和命令见 `device-check/`。

**FACT**：leader 留存的同一路径成功记录查询到两台设备；本会话执行上下文为受限制文件系统和网络访问，其允许范围由会话权限配置提供。两次结果不同，但是否因隔离环境差异造成，当前没有足够进程/网络同环境证据。未运行 nodaemon server、未重置网络或停止其他 ADB 服务。依据 `lead/C2-review/device-check-20261105-015929-227461/` 和本轮日志。

**UNKNOWN**：本会话是否可连接任何模拟器或物理设备，以及 C3→C2→C4 设备交接是否完成；缺当前可用连接及明确交接记录。因此 Android 实跑、设备 ABI/权限/依赖/PATH、前台和截图、实体设备恢复、内存测量均为 UNVERIFIED。需要在允许使用 ADB 的执行环境、使用专用模拟器重新运行并协调交接；本轮没有设备写入，不能以此代替测试环境清理验收。

## CLI 与资产接口

**FACT**：NDK `28.2.13676358` 中 `aarch64-linux-android24-clang.cmd --version` 成功，clang 19.0.1、target `aarch64-unknown-linux-android24`；当前 PATH 下 cargo、rustc、rustup 启动均报 WinError 2。`git ls-remote` 查询官方 tag 因 github.com DNS 解析失败，官方 rustup 下载因 static.rust-lang.org DNS 解析失败。命令、返回码及原始错误见 `environment/`、`prerequisites-2/`。没有全局安装或升级。

**UNKNOWN**：ast-grep 0.51.0 官方 tag 的完整 commit、Cargo.lock 字节及哈希、最终 Rust 版本、Rust Android 标准库、crate 依赖闭包与完整许可证、Android ELF、构建可复现性均未取得。当前只有包 `@ast-grep/cli@0.51.0` 的 package.json 声明 MIT（`environment/packages.json`）；这不等于完整分发许可审计。不能用 Linux glibc 二进制代替 Android。

**FACT**：`build_ast_android.py` 是离线候选构建脚本：要求外部先独立核验完整 commit 和 Cargo.lock SHA256、提供固定 Rust 和依赖，验证干净的官方 tag、NDK 链接器和 `cargo metadata/build --locked --offline`；执行缺参预检退出 1，尚未运行实际构建。输出 CARGO_HOME 和 target 均在独立输出目录。实际构建、ELF 和依赖测试需要完成上述前置，不能将脚本本身作为构建成功证据。依据 `verification/build-preflight.stderr`。

**FACT**：当前 `pipocket/app/lib/engine_service.dart:570` 创建 `node`/`nodejs` 符号链接到 `nativeLibraryDir/libnode.so`；`:676`–`:693` 由 EngineService 创建进程、设置 PATH 与 LD_LIBRARY_PATH；`MainActivity.kt:456` 获取 nativeLibraryDir。项目内源文件已有说明私有目录 exec 受限；这次没有 Android 执行验证，不能将注释直接当作本轮新设备结果。

**INFERENCE**：候选方案是在 APK 的 ABI 对应 native 库区域提供经验证的 Android CLI，再由现有 EngineService 的受控 PATH/符号链接机制提供可发现名称，配合 C3 的资产事务；不能断言该方案会在当前设备上成功。需要验证 ELF interpreter/DT_NEEDED、APK 打包提取、文件权限、SELinux、PATH 与 trusted/untrusted 行为，及与 C3 接口交接；若测试失败则调整方案。未添加产品补丁、安装脚本或修改公共 pi.tgz，因为还没有可验证的 CLI 及安装前提。

## TypeScript 候选及现有发现机制

**FACT**：固定 lens `dist/index.js:37611`–`:37635` 列出 `typescript-language-server@5.3.0` 和 `typescript@5.9.3`；`:43634`–`:43662` 查找或准备服务器和 tsserver，并以 `--stdio`、`TSSERVER_PATH` 启动。`:14862`–`:14890` 对非 trusted 状态过滤项目路径；`:39213`–`:39227` 有项目提供 tsserver 的信任检查。固定文件哈希见 `asset-inventory.json`。

**FACT**：在 `D:\Programs\Trae\resources\app\extensions\node_modules\typescript` 找到 TypeScript 5.9.3，package.json 声明 Apache-2.0；该目录 121 文件、16,769,131 B，`lib/typescript.js` SHA256 `3ae902c92cc44dace175c0e69e13a4b0899f6983c6121d76b9ab8dd5795e7675`。该目录没有 LICENSE.txt；声明不是完整许可证交付。宿主机 Node 24.21.0 调用该编译器 API 得到 TS2322 和 alpha 定义位置；命令、样本、原始结果、退出 0 在 `prerequisites-2/`。首次路径标准化失误及原脚本保存在 `prerequisites/`。

**UNKNOWN**：`typescript-language-server@5.3.0` 的本地资产、完整依赖闭包、许可证文本、最终 Android 尺寸、运行内存和离线 LSP 启动均未获得。独立 npm 配置请求官方 registry 报 ENOTFOUND，见 `prerequisites-2/npm-registry.stderr`。需取得并校验该服务器及依赖，验证 Node 路径、脱机服务发现和启动，再通过真实 lens 检查定义、引用、已知错误、真实诊断 mark。编译器 API 探针不是 LSP，也不是 13 工具成功。

## 13 工具对账

**FACT**：下表列出固定目标；本轮 Android 没有产生输入或输出，所有行的 Android 栏均为 UNVERIFIED。原 C2 Windows 的调用只能作历史参考（C2/REPORT.md），不作为 Android 成功或新一轮结果。缺 CLI、错误 ABI/权限、缺语言服务、正常条件的设备矩阵本轮均未执行。

| 工具 | 依赖/后端 | Android 输入 → 实际输出；修复、证据、剩余限制 |
|---|---|---|
| pi_lens_activate_tools | 真实 pi + lens | 未执行 → 无结果；需真引擎和正确工具名单 |
| ast_grep_outline | ast-grep CLI | 未执行 → 无结果；需 Android ELF 与发现验证 |
| ast_grep_search | ast-grep CLI | 未执行 → 无结果；需真实搜索样本 |
| ast_grep_replace | CLI、受控写权限 | 未执行 → 无结果；需预览、隔离写入与差异 |
| lsp_navigation | TypeScript LSP + tsserver | 未执行 → 无结果；缺服务器和定义/引用验证 |
| lens_diagnostics | LSP/linter 和覆盖确认 | 未执行 → 无结果；缺已知错误与确认文件证据 |
| lens_diagnostic_mark | 真实诊断；suppress 需写权限 | 未执行 → 无结果；需分别测 defer/suppress、保存差异并还原 |
| symbol_search | 工程索引/可用解析后端 | 未执行 → 无结果；需保留冷索引未就绪与有界重试 |
| module_report | 工程索引/解析 | 未执行 → 无结果；需真实样本与后端证据 |
| project_report | 工程索引/解析 | 未执行 → 无结果；需覆盖范围及冷索引证据 |
| read_symbol | 索引/解析 | 未执行 → 无结果；需真实源码样本 |
| read_enclosing | 索引/解析 | 未执行 → 无结果；需真实源码位置 |
| effective_config | lens 配置 | 未执行 → 无结果；需真实配置和输出 |

**UNKNOWN**：真实 Android 独立测试包、13 工具全链路、冷索引时延、资源峰值、安装后的实际体积、真实 suppress 恢复仍缺。下一轮先在获许可执行环境拉取并锁定上游源码与闭包，取得目标二进制和 LSP，再用专用模拟器跑 13 工具；最后按 C3→C2→C4 交接实体设备。W6-A 负责正式覆盖安装与备份恢复闸门。

**FACT（复盘）**：首次 TypeScript 夹具把 Windows 路径与 TS 内部规范路径比较错误；第一次 npm 查询因 user/global 配置文件相同而提前失败，均保留原始日志并修正后重跑。现有证据与隔离规则足以覆盖，无需把这两项提升为永久规则。
