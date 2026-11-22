# C2-R4：先验证环境，复用离线LSP，完成Android产物

**INFERENCE（模型建议）**：ChatGPT gpt-6.1-terra，xhigh，档位不再上调。执行会话必须可运行所需本机工具，换模型本身不证明权限恢复。DeepSeek v4.1 flash 1017可核对依赖/许可证，深度思考开启（若提供）。这是任务分配建议，没有模型基准实测。

以下整段复制：

```text
继续 PiPocket C2，交付 C2-R4；C2-R2 仅被接收为阶段性材料，C2 未通过。工作根 F:/workspace/pi-mobile，交付目录 docs/pi-1.5-handoff/C2-R4/。本次目标是产生可核验的 Android 产物并完成实际工具调用，不重复完成一轮 Windows compiler API 研究。

以下是C2-R3回报后的最新要求，优先于后文历史步骤的准备方式。

A. 先读docs/pi-1.5-handoff/lead/C2-R3-review/REVIEW.md、README.md及SHA256.json，核验修正后的C2-R3/lsp_probe.cjs与离线材料。原C2-R3报告是历史，不覆盖。leader已真实运行typescript-language-server5.3.0 + TypeScript5.9.3，得到定义、三处引用、TS2322；已修URI比较、诊断能力声明及完整成功条件。不要退回旧探针或再只交语法检查。

B. 第一项执行工作是验证当前执行环境，而非复制App并重建基线。用现有preflight.py写新目录，读实际设备列表和官方响应。只使用当前明确允许的本机工具，不能通过提示词自称获得权限或绕过拒绝；不改全局网络设置或共享ADB。原会话反复失败的根因未知，须环境实际改变且检查成功后再继续依赖工作。ADB失败不阻止可用环境中的构建；网络失败不阻止归档LSP复跑。若官方输入仍不可取得，不再把同一基线重建作为新进展，报告明确的执行环境缺口。

C. 优先使用leader的offline-lsp归档；PACKAGES.json及锁文件绑定官方包与sha512，replay-lsp.py无需npm下载即可安全解包、运行真实stdio LSP。在本会话新系统临时目录复跑一次，随后推进lens服务发现及Android。包自带许可证及TypeScript通知已附，但服务器bundle的第三方许可闭包仍需审核，不能因为npm仅两包就称全部完成。

D. App基线再重建前，应先取得具体新结果：实际ast-grep源码/工具链准备并构建，或真实lens-LSP发现调用；核验、复制、语法检查不代替这些结果。后文原生构建与13工具要求不降低。转交时提供离线包、缺失组件和原始失败命令，不仅换模型名称。

E. C2-R3首次默认临时目录报权限错误，缺清理回读；这与C1/C3自动审批拒绝不同。先从原记录确认确切路径，仅在当前权限允许且确定属于任务时按范围规则清理复读；不猜目录、不删其他worker材料、不绕过明确拒绝。

1. 读取并冻结输入。
先读根 AGENTS.md、PROJECT.md、TODO.md、MEMORY.md 架构约定，docs/pi-1.5-handoff/lead/C2-R2-review/REVIEW.md、C2-R2/REPORT.md、C2-R2/README.md、C2-R2/SHA256.json、lead/C2-review/C2-CONTINUE.md、lead/W4-prompts-2026-11-05/C2.md，以及 W1/W3/W4 的权威交接。本续做要求修正旧派发的环境假设，用户最新授权优先。
记录两仓 HEAD/status，验证输入全长 SHA256。C2-R2 修订前清单100项、C2清单115项曾被leader核对；你仍须验证当前版本，不复制旧“通过”。不覆盖原始失败材料。
验证：每项匹配或明确解释变化来源，不能仅复述工作汇报。

2. 先确认当前执行环境，避免再次整轮受阻。
运行 python docs/pi-1.5-handoff/lead/C2-R2-review/preflight.py docs/pi-1.5-handoff/C2-R4/preflight-001 （输出目录必须不存在）。读实际输出，不仅看退出码。leader 在同一 SDK ADB 哈希下查到双设备，原生 git/curl/npm 官方请求也成功；证据在 lead/C2-R2-review/native-preflight/，不代表你的会话也成功。
ADB 固定 D:/Android/sdk/platform-tools/adb.exe。不得修改全局代理/DNS/防火墙/Winsock、停共享ADB或开独占 nodaemon server。按当前会话权限使用已允许的本机执行工具，不绕过拒绝，不靠换模型推断权限变化。若当前会话的执行配置不允许所需访问，说明哪一项失败、调用工具、错误及所需环境；设备实跑可等待，但可用的构建/下载工作继续。不要把设备错误泛化为全机无法访问。
验证：官方源码、Rust分发、npm入口分别可访问；ADB可看到目标模拟器/设备。只有下载入口成功不算工具链或依赖就绪。

3. 在系统临时独立副本重建基线。
共享 App 跟踪基线→W3 文本及 candidate/app/assets/engine/pi.tgz→W4 v2→lead/W4-followup/stable-fixes.patch。每步 check/apply，复读资产13/1.5.0。W4 v2 SHA256=ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282，W3 pi.tgz=65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c。
不叠重复dialog-route，不擅自纳入C3 startup候选；C3状态补丁及更新后的环境接口单独对比并写清使用组合。不要将W4-followup/files全量覆盖稳定基线。共享pipocket、桌面.pi、只读feature-book不改。
验证：所有差异可追溯，源代码/依赖锁与每次测试绑定，保留基线及最终状态。

4. 取得固定 ast-grep 和工具链，完成 Android arm64 CLI。
官方仓库 https://github.com/ast-grep/ast-grep 的 refs/tags/0.51.0 在leader查询中返回48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a。独立检出并解析提交对象，记录完整commit、Cargo.lock哈希、构建清单及来源，不能只把这个字符串塞进脚本当已核验。
从源码要求确定固定Rust/Cargo，取得Android target标准库及必要宿主构建工具；NDK候选28.2.13676358，实际版本要核对。工具链与下载缓存只落隔离任务目录，不全局安装/升级。保留下载来源、完整性校验和许可证原文；crate树、native库、解析器等分发依赖也进入闭包，顶层MIT声明不替代全部许可证。
先实际准备vendor/config或隔离依赖缓存，再断网/离线执行 --locked --offline。C2-R2/build_ast_android.py 创建全新CARGO_HOME；不能依赖不存在的全局缓存。审读并最小修正候选脚本，使已校验依赖确实被使用，记录环境而不泄露敏感变量。先做真实构建，不把缺参预检或clang --version当构建通过。
对产物检查ELF ABI、interpreter、DT_NEEDED、Android API要求与宿主库混入；两次独立构建记录哈希和差异，解释不可复现因素。不要用Linux glibc产物替代Android，也不采用未知来源二进制。
验证：实际 Android arm64 可执行产物、构建日志与退出码、锁定版本、依赖许可证清单齐全；尚未装机时只标“构建完成”。

5. 取得并验证真实语言服务器。
按固定lens接口使用 typescript-language-server@5.3.0 和 typescript@5.9.3，官方 npm 请求独立空 user/global 配置、任务缓存。校验registry元数据、tarball integrity、完整依赖锁与许可证文本；不要把其他编辑器内缺LICENSE的目录作为最终分发包。
先离线启动真实LSP进程，完成initialize、打开真实隔离样本、定义/引用请求及已知错误诊断。编译器API调用、语言服务API调用和LSP协议分开报告；C2-R2的TS2322仅是前两者证据。将服务器启动路径、Node、TSSERVER_PATH、stdio及workspace信任条件与固定lens源码对应。
验证：原始LSP请求/响应、已知定义/引用和确实覆盖目标文件的诊断，不用no_server或空数组证明零问题。

6. 最小产品适配与 C3 接口。
复用现有lens CLI/LSP发现机制，沿用App的nativeLibraryDir/libnode和EngineService进程管理。Android CLI候选安装位置、APK ABI目录、解包权限、PATH及符号链接必须实测；不能预设files/cache可exec。设置写入仍走SettingsManager，不增平行进程管理通道。
向C3交付确切接口：运行用户、cwd、CLI/Node/LSP路径、PATH前缀、临时目录与清理生命周期，哪些环境变量由EngineService统一设置。双方未完成的接口明确待集成，独立构建不因此停下。不改公共pi.tgz或共享资产，提供独立资产清单和可应用的安装/适配补丁。
只有任务必需的依赖和最小适配；无需修改的功能不造补丁。若方案遇到平台限制，依据实测定位后选最小替代方案，不擅自降低13工具目标，也不为试验增加第二套架构。
验证：真实Android进程能找到并执行固定CLI与语言服务器，trusted/untrusted行为与预期一致。

7. 在专用模拟器运行真实工具矩阵。
固定pi1.5.0、lens4.4.8和真实包；用本地faux只驱动模型响应，不替换工具实现。沿用C2修订schema，逐项记录这13个工具：pi_lens_activate_tools、ast_grep_outline、ast_grep_search、ast_grep_replace、lsp_navigation、lens_diagnostics、lens_diagnostic_mark、symbol_search、module_report、project_report、read_symbol、read_enclosing、effective_config。
使用可重复的真实隔离源码工程；替换分别验证预览与实际改动，保留前后差异。导航验证定义与引用；诊断要确认服务器实际处理目标文件。mark使用真实诊断ID，defer与suppress分列，suppress核对文件写入并还原。冷索引首轮未就绪原样保留，有界等待后重试，不能把无输出当成功。
正常条件及缺CLI、错误ABI/执行权限、缺语言服务分别记录。故障注入只改独立测试资产，禁止破坏用户正式App。每行列工具→后端→输入→原始输出/错误→修复→证据→限制；注册成功、进程退出0和有业务结果不是同一判据。
验证：13行不遗漏，预期与实际逐项核对；未支持/未验证如实列缺口，不能合成数据冒充真实设备行为。

8. 两设备与资源验证。
先与C3交接设备，再C2、再C4，不能并发操作同一设备/构建镜像。手机历史序列号3B1647011PA00000、平板02888C1205441540，实时查。用户已授权主动切到所需App；切换后断言前台包和截图尺寸，每次点击前重新dump，禁系统返回键。用独立调试包验证，正式覆盖安装、签名、备份恢复仍由W6-A负责。
绑定源码、依赖锁、资产、扩展与实际安装APK哈希。先手机后平板分别验证，模拟器结果单独列。平板安装如仍被拒绝，保留当前安装界面和错误，不能擅自认定手动取消或关闭安全保护来绕过。可继续模拟器/手机及构建工作。
测独立资产与APK增量、安装后体积、冷加载/冷索引耗时、进程内存和释放；避免只报压缩包大小。缺设备测量就保留UNKNOWN和具体判据。
验证：每一设备各有版本对应和实际结果，不相互替代。

9. 最终交付与清理。
交REPORT.md、README.md、产品/资产补丁（确需修改时）、CHANGED_FILES.md、可复跑构建/安装脚本、完整版本/依赖/许可证清单、13工具矩阵、原始证据、尺寸/内存数据、输入和产物SHA256。不要直接重跑C2-R2的历史check_evidence.py、final_checks.py、cleanup.py等归档脚本：它们绑定旧路径或已清理副本；新脚本写新输出目录，绝不覆盖旧日志或删别的worker目录。
改App后按项目要求运行analyze、相关逻辑测试和实际Android回归；最后冻结代码再检查，不引用旧62/62证明新代码。清理自己的测试配置、调试包和临时目录，复读用户可见配置及设备原状态。只删除已确定属于本任务的测试物；不要清空用户历史。
禁止读/复制真实用户auth.json或输出秘密；隔离合成测试可使用假凭证，不因文件名跳过保护语义测试。不发未经授权的计费请求。不提交git。
结论按FACT/INFERENCE/ASSUMPTION/UNKNOWN，附来源；任何UNKNOWN附缺什么证据。复盘失败原因，现有规则足够则不新增永久规则。产品未闭环不能标C2通过；也不能因部分设备待交接而放弃独立可完成的构建、语言服务和测试工作。
```
