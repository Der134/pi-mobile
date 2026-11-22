# C2-R5 工作记录（未关闭）

**FACT**：本目录是进行中的隔离诊断，不是 C2 或一期验收。项目要求的部署、完整工具矩阵、设备、资源和许可闭包尚未完成。

## 输入及环境

**FACT**：本轮 PowerShell 入口调用 SDK 的 ADB 与 emulator；设备枚举列出 `3B1647011PA00000` 和 `02888C1205441540`，WHPX 检查退出 0。执行程序路径、哈希、原始输出和退出码见 `preflight.json` 及其命名输出。此时点不证明任何设备交接完成。

**FACT**：此前阶段 C3-R4 仍在手机验证；平板曾临时交给 C2，C2 只读核对正式包、前台、截图尺寸和输入法后交给 C4，没有在平板执行输入或安装，见 `tablet-handoff.json`。C3-R3 final-ui 的 599 个文件与其清单一致，C1-R2 已包含，startup 是独立实验，不在该主包；见 `prepared-inputs.json` 和 `../C3-R3/DEPENDENCIES.md`。最新交接状态见本报告末节。

**FACT**：C3-R4 既有冻结候选的产品和测试补丁均检查、应用成功；其中五个文件因行尾产生逐字节差异，核对归一内容相同后按冻结归档字节回填，600 文件全部匹配，见 `c3-combination.json`、`c3-reconciled.json`。C3 后续发现重复终态累计耗时缺陷，正在修复并重新冻结；该 600 项只代表阶段候选，不能冒充最终组合。依据为 C3-R4 进度及 `../C3-R4/duplicate-duration-red.log`。

**FACT**：C3-R4 v2 也在独立副本检查、应用和逐字节对账，600/600 文件匹配，见 `c3-v2-combination.json`；最新 C3 报告指向该 v2 冻结组合，但 C3 仍有未关闭项，见 `../C3-R4/REPORT.md`。

**FACT**：旧 resume 和 continue 清单分别 1,633/1,633、55/55 匹配；来源为本轮 `resume-manifest.stdout`、`continue-manifest.stdout`。两个旧 CLI 哈希相同，旧 APK 实际 native 条目与剥离产物一致，旧 LSP 补丁在隔离副本 check/apply/语法检查成功；见 `input-check.json`。这里是复用和核对旧产物，不是重新构建 217 个包。

**FACT**：固定 pi 1.5.0/asset 13、lens 4.4.8、web-tree-sitter 0.25.10、TypeScript 5.9.3 和 typescript-language-server 5.3.0 的相关文件、归档和完整性记录见 `prepared-inputs.json`、`fixed-assets.json`。历史 source tag/commit 与两条构建链见 `../C2-R4/resume-20261105/source-commands.json`、`source-info.json`、`build-driver-results.json` 及原始构建日志。

**FACT**：已从锁图中无平台限制且实际存在的 15 个包及两份固定语言服务归档，生成包含 1,674 个文件的 `lens-assets-candidate.tgz`；三个候选产品补丁依次 check/apply，逐文件验证与完整归档 SHA 见 `lens-assets-candidate.json`、`lens-assets-verification.json`。Android CLI ELF 单独保存于旧交付；候选归档未接入 App，不能作为部署或完整依赖闭包证明。

## Android tree-sitter 定位

**FACT**：专用 API 36 x86_64 AVD 中运行旧隔离 debug APK，Node 报 Android/arm64，使用 ARM 转译；详见 `avd-run.json`、`before-tree-engine-events.jsonl` 和 `before-faux-events.jsonl`。`run-as` 直接运行 Node 因找不到 `libz.so.1` 失败，不能代表 App EngineService，见 `tree-resume-probe.stdout`。

**FACT**：真实 EngineService 会话里，同一固定模块和 WASM、TypeScript grammar 在探针中可定位、校验、初始化和解析 `program`；但真实 lens `read_symbol`、`module_report` 均返回初始化失败。lens 诊断堆栈显示，以扩展链接 `pihome/extensions/c2r5-lens.js` 为解析基准时，`web-tree-sitter` 模块找不到。各阶段路径、权限、SHA 和完整原始堆栈分别见 `before-tree-engine-events.jsonl`、`before-faux-events.jsonl`、`before-lens-tree-trace.jsonl`。

**FACT**：新进程应用真实路径候选后，真实 lens `read_symbol` 返回 alpha，`module_report` 为 fresh、一个导出符号；跟踪记录了模块、运行时和 grammar 的解析及初始化。输入及完整输出见 `after-faux-events.jsonl`、`after-lens-tree-trace.jsonl`、`after-tree-engine-events.jsonl`。该结果限本次专用模拟器手工夹具，不等于部署或真机通过。

**INFERENCE**：当前夹具的模块解析基准导致该失败；依据是同进程原堆栈和更改解析基准后的真实 lens 输出。其他环境或资产布局的反例仍可能推翻推广。`lens-android-realpath.patch` 是仅 Android 的候选，`tree-diagnostic-only.patch` 只供记录，二者不能混作产品补丁。补丁检查、应用和语法结果见 `realpath-check.json`。

**FACT**：首次采集误把 `adb exec-out` 中 `cat` 错误文本当成功，`actual-*.jsonl` 保存原输出；后续改用 `adb shell` 并按远端退出码采集。首次设备阶段遇通知权限弹窗而停止；在卸载并确认包不存在后，重新安装隔离 debug 包并预授予权限。入口和结果见 `tree-commands.json`、`retry-commands.json`、`ui-start.xml`。

**FACT**：一次停止后原进程消失，同一调试包路径的 PID 6592 变成孤儿；普通终止信号后五秒仍存在，强制终止后不再列出，见 `process-after-stop.txt`、`process-signal-wait.txt`、`process-after-kill.txt`。这不是优雅退出证明。

## LSP 文件确认

**FACT**：修复 tree-sitter 后，隔离工作区 trusted，固定语言服务收到匹配文件 URI 的 didOpen，随后发布 TS2322；导航返回一处定义，但冷、热两次 `lens_diagnostics` 均为 0 确认、1 未确认。动态标记没有执行，样本按原 SHA 恢复。原始调用和跟踪见 `lsp-before-recovery-events.jsonl`、`lsp-before-recovery-trace.jsonl`。辅助扫描未运行，不能称作零问题。

**FACT**：`lsp-latency.log` 记录冷预热失败后缓存冷状态，热扫描命中该缓存并跳过；相同文件的 TS2322 发布距 didOpen 约 31 秒，随后进入稳定窗口。`lens-android-lsp-cold-cache.patch` 在 Android 收到诊断发布时清除对应冷缓存，使下次调用重新检查，不直接标记已确认；check/apply/语法结果见 `lsp-recovery-check.json`。

**FACT**：候选新进程的冷调用仍未确认；后续服务发布后，真实 lens 热调用确认一文件并返回 TS2322，导航返回一处定义。按真实输出动态提取身份，defer 后文件未变化，suppress 插入规则注释，最终文件 SHA 与初始一致；原始事件、跟踪及 11 项回算见 `lsp-recovery-events.jsonl`、`lsp-recovery-trace.jsonl`、`lsp-event-checks.json`。该轮辅助 ast-grep 和 typos 未回答，其他扫描未运行，覆盖不完整。

**FACT**：defer 后刷新仍显示阻塞 TS2322；suppress 后刷新仍显示该错误并标 pending。源码 `applyDispositions` 对阻塞诊断保留显示，因此不能只凭显示判标记失败。`lsp-disposition-after.json` 回读到相同 anchor 的持久 suppress；**UNKNOWN**：defer 的进程内集合和恢复后刷新需独立采集，不能以持久 suppress 反证此前 defer。

**FACT**：另一个与 npm 树分离的隔离项目中，语言服务初始化达到 15 秒上限，导航返回 no_server，冷、热诊断均未确认，标记未执行；这与前述已发布后冷缓存不刷新的情况分开记录。见 `mark-sessionstart.log`、`mark-device-events.jsonl`。停止后该语言服务成为孤儿，普通信号后仍存在，强制结束后不再列出，见 `process-after-mark-stop.txt`、`process-mark-term.txt`、`process-mark-kill.txt`。**UNKNOWN**：初始化超时的实际原因和稳定恢复需要协议及进程证据；不统一延长预算。

**FACT**：13 工具首轮在激活后，首个 symbol_search 在有限观察期间未返回；该样本没有被识别为项目根，见 `matrix-first-events.jsonl`、`matrix-session-tail.log`、`matrix-wait-observation.log`。后续工具没有执行。下一轮改变样本条件、补充项目标志并调整调用顺序，不能把两轮冷索引耗时当成同一条件。

**FACT**：第二、第三轮补充 package.json 并分别把 outline、read_symbol 排在激活后，有限观察内仅收到激活；见 `matrix-run3-capture-prior.stdout`、`matrix-device-events.jsonl`。先后两轮发生等待不能据此断言哪个函数内部卡住。隔离 APK 的 nativeLibraryDir 中 CLI 哈希为 `ea4964fa…`，直接执行版本为 0.51.0，搜索样本返回两处，见 `native-cli-commands.json`、`native-cli-identity.stdout`、`native-cli-search.stdout`；直接 CLI 结果不是 lens 结果。

**FACT**：`tree-sitter-wasms@0.1.13` 发布包与候选 12 个 grammar 比较，有 10 个相同，bash 和 yaml 的哈希不同；归档及逐个比对见 `grammar-upstream-evidence.json`，发布包根许可原文见 `tree-sitter-wasms-LICENSE`。**UNKNOWN**：确切 grammar 源版本、这两个不同文件来源及许可证适用性，需锁定构建输入与原始源码证据。

## 尚未关闭

**UNKNOWN**：修后已在隔离模拟器夹具观察到文件确认、TS2322 与动态 defer/suppress，但仍缺完整原始 RPC 帧、defer 内存状态、恢复后刷新、13 项矩阵、可信边界和故障恢复的证据；见上节与 `TOOL_MATRIX.md`。

**UNKNOWN**：生产部署、升级与损坏恢复需要在最终 C3/C1 组合中实现并验证；本轮夹具不能代替部署。需完整 analyze、逻辑测试、设备截图与 APK 三处哈希。

**UNKNOWN**：实际分发闭包、Node/WASM/grammar 与额外 notice 的适用性需对照最终 APK 和源码审核；`npm-inventory.json` 是固定包的顶层文件清单，不是法律结论。leader 已补的 15 个精确提交许可文本候选和 7 个工作区映射见 `../lead/C2-R4-review/upstream-notices.json` 与 `workspace-license-mapping.json`。

**UNKNOWN**：手机和平板上的真实 C2 候选能力、资源测量尚需对应设备与冻结候选证据；不将模拟器或历史 APK 74 字节差值代替。

## 收尾与复盘

**FACT**：本轮专用模拟器的调试包卸载并复读为空；模拟器不再出现在 ADB 列表，匹配本轮记录的临时根已删除，见 `cleanup-commands.json`、`cleanup-result.json`。模拟器日志先被占用，进程退出后才完成无损压缩并比对原始哈希；见 `avd.stdout.gz` 和清理结果。本轮没有取得优雅退出或子进程全部自行退出的证据。

**FACT**：本轮未完成 App 内生产资产部署、候选 APK 构建、最终组合的 analyze 与完整逻辑测试。历史检查不可当作本轮完成；相应关闭材料为最终代码、安装/恢复证据、构建成功日志及实际候选测试输出。

**INFERENCE**：模块解析路径、冷缓存恢复和 grammar 字节比对是可复用的具体排查依据；适用范围受上述夹具、缓存状态和上游来源限制，其他运行条件的原始证据可能推翻推广。现有规则已要求追踪真实阶段、验证实际资产与恢复，无新增永久规则。

## C3 交接后的隔离续做

**FACT**：C3 报告指向 v2 最新冻结组合且 C3 本轮设备操作结束，C3 自身仍有未关闭项；依据 `../C3-R4/REPORT.md` 和交接消息。该 v2 归档本轮重新解包，600/600 文件哈希匹配，见 `handoff-20261105/candidate-input.json`。

**FACT**：当前入口的 ADB 设备列表、原始前台输出、退出码和执行文件哈希见 `handoff-20261105/preflight.json`。手机前台为 Instagram，C2 零输入；平板前台为正式 PiPocket、截图尺寸 3200×2136，C2 未输入、安装或更改配置。设备已先交 C4，C4 回复正在用户授权范围内使用平板；后续 C2 必须重新请求交接并重过安全门。

**FACT**：在独立 C3 v2 源副本里，资产安装草稿复用现有暂存替换机制，检查固定归档 SHA 及 1,674 个清单文件的 SHA，并在提交前验证暂存文件。草稿未接入 App 启动；其补丁 check/apply、行尾差异及内容比对见 `handoff-20261105/draft-patch-check.json` 和 `handoff-20261105/lens-assets-draft.patch`。

**FACT**：使用真实固定归档的本机测试记录首次安装、再次调用、缺失和损坏 TypeScript grammar 的恢复、版本标记不匹配时重装及损坏归档被拒绝；用户数据测试文件保持原内容，见 `handoff-20261105/asset-tests.stdout`。局部分析见 `handoff-20261105/asset-analyze.stdout`。**UNKNOWN**：这里的版本测试只更改了旧标记，没有构造两份不同版本资产的升级；不能替代真实升级、Android 安装、进程环境或完整测试。

**FACT**：`replay_asset_draft.py` 从固定 C3 v2 归档重新展开，在新系统临时目录独立应用草稿、离线解析依赖并复跑局部分析与资产测试；五条命令退出 0，测试临时目录已删除，见 `handoff-20261105/replay-result.json`。该复跑不包含引擎启动或 Android。

**FACT**：本轮新建候选临时根已删除并复读不存在，见 `handoff-20261105/candidate-cleanup.json`；此前被拒绝的临时目录未触碰。

**UNKNOWN**：需将草稿与固定 lens、native CLI、Node、LSP 的实际启动和隔离路径接通，处理与现有用户扩展及工具的共存，完成 Android 缺失/损坏恢复与生命周期测试，随后在真实最终候选上执行完整矩阵和设备测量。草稿尚未证明崩溃中断恢复、Android 文件执行权限、全部符号链接边界或生产安全性，不得作为可发布安装器。
