# DS2-after-lead16-R1 报告：lens 身份、公开 reset、Android 真实引擎/13工具与许可闭包

Worker: DS2（本会话实际执行者）。输出目录：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R1/
运行环境：Windows 宿主 + D 盘任务根（Run-DS2 入口、TEMP=D:/PiAndroidTemp/temp）；模型 deepseek-v4.1-flash（运行时声明，未独立验证），思考开启，档位 UNKNOWN；工具 pwsh/read/write/edit/glob/grep/run_code、python 3.14.7、node 24、adb、自有 Android 模拟器 ds2r1（emulator-5594，API36 x86_64，arm64 转译）。
未触碰实体平板/手机；未用真实供应商、未读用户凭证；未提交、未发布、未改共享 App。

## 0. 结论摘要（先红后绿，红例保留）

**FACT（本轮绿）**：
- 固定输入全部哈希复核：candidate-source.zip 7deca59b…（427,334,154 B、622 成员、ZIP CRC/路径安全通过、解出 622/622），源码内 pi.tgz/npm.tgz/engine_manifest.json/lens-assets.tgz/libast_grep.so 与任务书哈希逐字节一致。
- D 盘派发清单 21/21、上轮 DS2-after-lead16 清单自身 17540e3a…、DS2-R2 封存清单 c7fcc502… 均复核一致。
- REPLAY 重建：sealed DS2-R2 63 成员双读一致；`git -c core.autocrlf=false apply --check/apply` 均 exit 0；8 个后像 bytes+sha256 与 PATCH-VERIFICATION 全部一致；`run-ds2r2-cases` 21/21 + 9/9、`test_safety_closeout` exit 0。
- 自有模拟器上真实 App：固定 APK 安装（arm64 转译）、引擎资产安装 marker assetVersion16/pi1.5.0/npm11.19.0；实际 pi 主入口以 libnode 子进程运行（cmdline、uid=u0_a216、ppid=App、node v26.4.0）；pi-lens 4.4.8 实际加载（sessionstart.log: loaded 15074ms）；真实 RPC 会话（fixture session_start trusted=true、model_selected ok=true）。
- 13/13 工具在 Android 真实引擎会话中被实际调用（checks/MATRIX-SUMMARY.json、DEVICE-EVENTS-RUN7.jsonl、PI-SESSION-RUN7.jsonl、TOOL-SCHEMAS.json 为设备声明 schema）。真实 typescript language server 确认：lspFilesConfirmed=1，blocking rule typescript:2322，advisory typescript:6133。defer 后文件字节不变；suppress 写入 inline pi-lens-ignore 注释（sha d68fa688…→50c1709…），抑制后刷新仅剩 TS2322、6133 消失。
- 12+2+3+1 共 18 个实际分发的 grammar wasm：全部与 pi-lens scripts/grammars.lock.json 及官方 npm tarball 成员逐字节一致；vendored cue 的 pinned commit 经 GitHub API 200 验证。
- 许可闭包复核：15 个缺 LICENSE 文件 crate 15/15 重核（归档 sha、cargo_vcs_info commit、Cargo.toml license、上游文本 15/15 重新拉取匹配）；254/254 带文本 crate 行重核；编译集 217（两次构建日志逐一相同）、metadata 290、shipped .so 中 67 个 linked crate 全部映射（inquire 走 15 crate 上游文本集）；workspace 7 crate → ast-grep 根 LICENSE，且 CRLF 源文本与 LF 官方文本归一后逐字节相等。

**FACT（本轮红例/未达，未掩盖）**：
- 默认 Node 堆下引擎在加载 pi-lens 4.4.8 时真实崩溃：stderr 原文 "FATAL ERROR: Ineffective mark-compacts near heap limit Allocation failed - JavaScript heap out of memory"（606MB heap，checks/ANDROID-MATRIX-RUN1-OOM.json）。这是“引擎出现后消失”的直接原始日志。
- 修复路径：`engine_args.json` env NODE_OPTIONS=--max-old-space-size=1536 + 模拟器 guest 4GB 后引擎稳定运行（另一次 guest 2.5GB 时设备内存耗尽、SystemUI/uiautomator 卡死，属于模拟器资源条件，非 App 归因）。
- 工具矩阵终态未全绿：`ast_grep_search/replace/outline` 返回 "ast-grep CLI not found"（但 files/pipocket-lens-bin/ast-grep 为可执行 symlink，直接执行输出 ast-grep 0.51.0 — pi-lens CLI 发现层问题，OPEN）；`symbol_search` 因 cwd 处于 home（/data/data/<pkg>/files）被安全门拒绝；`project_report` 无 review graph（"build kicked off; retry shortly"）。
- fixture 在 phase 5（抑制后刷新）之后未在观察窗内产生 restored/fixture_final；13/13 工具已实际调用，但“最终样例恢复回初始 sha”这一条未观测到（OPEN，精确补证见 OPEN-ITEMS/DS6-HANDOFF）。
- 公开 reset：Windows errno 1314 原样保留（未提权、未改全局策略、未把 Link 改假成功）。Android 侧：安装完成且引擎停止状态下，固定 APK 引擎页实际渲染的按钮为 连通性自检/启动引擎/强制重启，未出现“重置引擎资产”控件；本轮 staged 残留/canary 已写入并复核，但公开 reset 入口不可达 → 上轮“hidden old/staging 保留”与“installedAt 更新”两项证据不足的结论更正为 UNKNOWN（docs/CORRECTIONS.md），不拿 Linux 或文件修复结果推断 Android。

## 1. lens tgz 与 native libast_grep.so（任务项1）

**FACT**：lens-assets.tgz=de3ce946…（13,596,385 B、1678 成员）与 manifest 7ce8cf6a…（version2/piLensVersion4.4.8）在固定 APK/源码内一致；libast_grep.so=ea4964fa…（51,954,736 B，ELF64 AArch64 ET_DYN）。上轮已把构建来源逐字节追到 ast-grep 0.51.0 官方 tag/commit 48b54b31…、Rust 1.90.0 + NDK 28.2 两次构建 0343c679…、strip 到 ea4964fa…；本轮复核这些输入哈希（C2-R4/resume 原件）并在模拟器上直接执行安装后的 bin/ast-grep 得到 "ast-grep 0.51.0"（run-as 实测）。成员/版本/ABI/构建/许可来源可逐字节追到；不把配置声明当运行。

## 2. 公开 reset（任务项2）

**FACT**：FINAL16 Windows reset-RESULT（sha ff5069e8…）：0 成功/1 错误，Link.createSync errno1314；本轮未改该证据、未提权、未改 Windows 全局策略。**FACT**：上轮 Linux 宿主公开入口绿与 Android 真实 App 进程内 reset/ensureLens/canary 保留证据仍按原日志范围有效；DS2 R1 在自有模拟器重新 staged 残留+canary（sha 列表见 CORRECTIONS）验证写入链路，但公开 reset 按钮在该 APK 停止态不可达（引擎页只渲染 连通性自检/启动引擎/强制重启），**capability condition**：需要找到该版本实际公开 reset 入口或由 leader 提供可运行 Linux 宿主复跑；Android hidden old/staging 与 installedAt 更新证据维持 UNKNOWN。未把 Link 换成假成功。

## 3. DS2-R2+direct 重放（任务项3）

**FACT**：按 REPLAY 语义（files/ 不是可运行全树）：验证 sealed DS2-R2 63 成员 → 复制自有 D 工作区 → check/apply patch b3aff3ed… → 8 后像逐字节一致 → 运行原套件（含原安全负例/真实卡语义/nonce/owner/前台/尺寸门）全绿。原始 stdout/stderr 与证据：checks/DS2-REPLAY.json、logs/replay/。

## 4. 专用模拟器实际 pi 主入口与 App 托管路径（任务项4）

**FACT**：真实引擎进程 cmdline `/system/bin/ndk_translation_program_runner_binfmt_misc_arm64 .../lib/arm64/libnode.so pi`，ppid=App、uid=10216；pi-lens 由 settings `packages: ["npm:pi-lens@4.4.8"]` 从 PIPOCKET_LENS_PACKAGE_ROOT 加载（不是 PATH 碰巧找到别的版本；裸 `"pi-lens"` 会被 pi 当作 local path 而加载 0 个扩展，本轮实测）。**FACT**：冷装/资产 marker/引擎页扩展状态均有设备回读。**UNKNOWN/OPEN**：公开 reset/缺文件修复的 marker installedAt 前后回读本轮未完成（见 CORRECTIONS/OPEN-ITEMS）。

## 5. 13 工具矩阵（任务项5）

设备声明 schema 13/13：checks/TOOL-SCHEMAS.json。逐工具行（参数/请求响应/文件前后 sha/确认数/终态）在 checks/MATRIX-SUMMARY.json；关键行：
- pi_lens_activate_tools: ok，返回 Activated 列表；
- lens_diagnostics: 4 次调用，每次 lspFilesConfirmed=1，blocking=["typescript:2322"]、advisory=["typescript:6133"]，原始报告含 `L7 Type string not assignable to number [typescript:2322]` 与 `L3 unused [typescript:6133]`；
- lens_diagnostic_mark defer: ok，shaBefore=shaAfter，commentInserted=false；suppress: ok，sha 改变且 commentInserted=true；抑制后 lens_diagnostics 仅剩 2322、无 6133；
- lsp_navigation definition: ok，resultCount 1；module_report/read_symbol/read_enclosing/effective_config: ok；
- ast_grep_search/replace/outline: isError "ast-grep CLI not found"（OPEN）；symbol_search: isError home 安全门（OPEN）；project_report: isError 无 review graph（OPEN）。
**FACT（AST 原生能力）**：安装后的 `pipocket-lens-bin/ast-grep` 在 App UID 下实际执行并输出 0.51.0；**UNKNOWN**：本轮的“13 工具经 pi-lens 调用 AST/WASM”未成立，因为 CLI 发现层报错（不是 ABI/执行失败）。

## 6. 15 crate 与分发闭包（任务项6）

见 docs/LICENSE-CLOSURE-R1.md 与 checks/LICENSE-NATIVE-REVERIFY.json：15/15 上游文本重取匹配；254/254 crate 文本重核；217 编译集；67 linked 全映射；7 workspace crate 映射根 LICENSE；lens 1678 成员 manifest 全匹配；18 wasm 来源/版本/hash 全映射（docs/GRAMMAR-MAPPING.md）。**UNKNOWN**：13 个 wasm 缺 per-grammar notice 文本、tree-sitter-wasms 上游 per-grammar 版本；全 APK 非 lens 成员归 DS5。

## 7. 交接（任务项7）

- DS6：docs/DS6-HANDOFF.md（workspace 必须选项目目录、settings 用 npm:pi-lens@4.4.8、pre-activation fixture 限制、NODE_OPTIONS 建议、reset/installedAt 精确补证步骤）。
- DS5：docs/DS5-NOTE.md — 本轮无引擎模块/产品/测试补丁，无需真实 bundle 重建；独立 lens 资产三哈希不变；schema9 未触碰。
- 本轮无产品补丁、无测试补丁；共享仓未改未提交。

## 8. 失败与归因分离

- Node heap OOM：**FACT** 原始 stderr；归因 = 默认堆不足（产品侧可考虑显式 heap 参数/降载），非“逻辑退出”。
- 模拟器 2.5GB 内存耗尽导致 SystemUI/uiautomator/screencap 卡死：归因 = 模拟器资源条件；重开 4GB 后恢复，未据此推断 App 缺陷。
- pi_lens_activate_tools 后 agent loop 未继续（run5）：**FACT** 原始 events/session/UI；原因 UNKNOWN（pi-lens 延迟激活与 pi 1.5 动态工具约定交互），测试侧以 public extension API 预激活规避，原 activate 工具仍作为工具 1 执行。
- 公开 reset 控件缺失：**FACT** UI dump 三按钮；归因/替代入口 UNKNOWN，给精确能力条件。

## 9. 收尾与清理

自有模拟器/自有 debug 包/转发/AVD 的收尾结果见 checks/CLEANUP.json（卸载自有包、关闭自有 emulator、核对其余设备未触碰；不重启共享 ADB、不改 IME/无障碍）。交付后对 SHA256.json 做双读并记录。未改长期记忆/AGENTS/feature-book/_scratch。

## 10. 给 leader 的建议（INFERENCE）

1. 将默认堆 OOM 的原始日志并入最终发布说明，并评估产品侧是否显式设置 Android Node heap（当前 App 未设置，pi-lens 4.4.8 装载即可能 OOM）。
2. 13 工具矩阵：先解决 ast-grep CLI 发现层与 workspace 选择，再让 DS6 在同一冻结包补完 fixture_final/restore 与实体平板视觉证据；不要把本轮“13/13 已调用”当“13/13 全绿”。
3. 公开 reset：需 leader 指定该版本实际公开入口（本包引擎页停止态无重置控件），再补 hidden residue/marker 原始回读；Windows 1314 保留为平台权限限制。
4. 语法 wasm 许可 notice 缺口交 leader/DS5 定范围；本轮只做来源/hash 映射与 UNKNOWN 登记。