# C2-R2 leader 复核（2026-11-05）

**INFERENCE｜接收阶段性材料，C2 仍未通过。** 交付没有 Android 可执行产物、实际语言服务器或产品补丁；下一步应进入可用环境构建与实跑。依据是 C2-R2/REPORT.md 的交付范围和本轮原始材料核对；只有完成实际 Android 能力验证才能改变此结论。本轮不更新 C3 状态。

## 已核对的证据

- **FACT**：修订前 C2-R2 的 100 项文件、C2 的 115 项文件逐一校验长度和 SHA256，无不匹配；见 input-check.json。哈希匹配证明材料一致，不证明每个结论成立。
- **FACT**：C2-R2/baseline/logs/stable.json 记录资产 13/1.5.0 和 W3 pi.tgz 哈希；verification/npm-comparison.json 记录 13,579 项依赖输入比较无差异。这里是回源核对保存记录，没有本轮重建完整基线。
- **FACT**：prerequisites-2/typescript-compiler.stdout 确有 TS2322 和 alpha 定义偏移 16；ts-offline-probe.cjs 使用内存样本和 TypeScript compiler/language-service API。此结果不经过 LSP 传输，不证明 Android 服务发现、进程启动或文件诊断已可用。
- **FACT**：C2-R2/device-check/adb-commands.json 记录 version 0、devices 1；prerequisites-2/commands.json 记录 npm 1、curl 6。保留这些原始失败，没有以 leader 的成功改写历史。
- **FACT**：C2-R2/build_ast_android.py 的唯一保存执行证据是缺参预检，verification/build-preflight.stderr 明确缺少七个输入。脚本尚未证明实际构建成功。

## 当前 leader 环境复测

**FACT**：environment-check.json 与 native-preflight/commands.json 记录本轮查询。ADB 文件 SHA256 与 C2-R2 相同，为 b4a6b455702684652cccf7b46258b29e653538904359a58fd4931cf3ef286b3f。原生 adb version/devices、git ls-remote、curl 官方下载地址、独立 npm 配置的 npm view 全部退出 0。

| 查询 | 实际输出及边界 |
|---|---|
| ADB devices | **FACT**：手机 3B1647011PA00000 和平板 02888C1205441540 均为 device；仅查询连接，没有安装、点按或设备验收。见 native-preflight/adb-devices.stdout。 |
| 官方 ast-grep tag | **FACT**：refs/tags/0.51.0 返回对象 48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a；后续仍须检出并验证 commit、Cargo.lock、依赖与许可证。见 native-preflight/ast-tag.stdout。 |
| 官方 Rust 安装器地址 | **FACT**：HTTP 200；只查询响应头，未下载、安装或确认工具链兼容性。见 native-preflight/rust-source.stdout。 |
| 官方 npm | **FACT**：typescript-language-server 5.3.0 元数据返回版本与 dist.integrity；未下载其依赖闭包或启动服务。见 native-preflight/lsp-source.stdout。 |

**UNKNOWN**：C2 原会话与 leader 环境出现不同结果的具体原因。仍缺同时点的进程/权限/网络配置对照；不能归因于模型能力，也不能声称原会话环境已修好。当前成功只证明此时此执行环境具备已测入口访问能力。

## 直接处理与下一轮要求

**FACT**：已增加 preflight.py，使用相同原生 ADB/Git/curl/npm 先检查环境，输出目录必须新建；npm 采用独立空配置与临时缓存，不改全局配置、不杀 ADB 服务、不安装设备。已实际运行并逐项读回输出。它不替代下载校验、构建或设备测试。

**FACT**：已修 C2-R2/README.md 的复跑边界：明确 adb 证据路径，标注历史归档脚本依赖已删除临时副本、不能直接当作复跑入口，指向新检查脚本和续做提示词。原 README/清单保存在 before/，修订后刷新清单；原始失败和 build_ast_android.py 未改。

**FACT**：候选构建脚本创建新的 CARGO_HOME 并要求 --offline；README 已说明缺 vendor/config 时不能离线构建。下一轮必须实际准备依赖后再验证脚本，不能把“有构建脚本”当“离线闭包齐全”。Rust 编译器版本、Cargo、Android target、NDK、宿主构建工具及许可证均应绑定到实际产物。

**INFERENCE（派发建议）**：C2-R3 用 ChatGPT gpt-6.1-terra，xhigh，先在实际允许访问的本机环境跑 preflight。保持模型建议不变，重点改变执行条件；DeepSeek v4.1 flash 1017 可做独立依赖/许可证表复核，深度思考开启（若提供）。这是按任务性质分工，未做模型能力基准。

**UNKNOWN**：Android arm64 构建与许可证闭包、LSP 实际启动、13 工具、诊断 defer/suppress、尺寸与内存仍缺证据。完整关闭条件及逐步任务见 C2-CONTINUE.md；C3→C2→C4 实体设备交接和 W6-A 正式包职责保持不变。

**FACT（复盘）**：环境故障应绑定执行工具、时间和原始输出；仅更换模型不足以验证访问能力。本项目现有证据分类及回源规则已覆盖，无需增加永久规则。本轮检查未产生产品修改，临时 npm 配置/缓存清理见 native-preflight/cleanup.json。
