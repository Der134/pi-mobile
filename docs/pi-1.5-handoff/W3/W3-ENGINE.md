# W3-ENGINE — pi 1.5.0 候选资产交接

日期：2026-11-04，Asia/Singapore。交接对象：W4、W6-A。

> **FACT（lead 直接补正）**：复跑脚本 inspect 的旧 smoke2 路径已改为实际 smoke4；版本、analyze、logic、模块入口及补丁检查现在遇非零退出即终止。历史结果不变，完整安装流程未因该修正重跑；独立复核见 [W3-review.md](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/W3-review.md)。原脚本与报告保留于 lead/W3-review-evidence。

## 结论与范围

**FACT**：已生成 pi **1.5.0 / assetVersion 13** 候选资产，完成 Windows 隔离运行、真实归档安装/故障恢复及项目检查。交付在本目录 `candidate/`；共享 `pipocket` 未修改、未提交。这里只交候选资产，不是 Android 或正式发布验收。

**FACT**：`candidate/app/assets/engine/pi.tgz` 为 **15,340,586 B**，SHA256 **`65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`**。收尾重新读取压缩包、逐文件比对 6,418 项 SHA256，全部匹配装配树；双次读取包哈希一致。依据：`evidence/archive-members.json`、`ASSET-SHA256.json`、`run.py finalize` 输出。

**UNKNOWN**：手机/平板 pi 1.5.0、内嵌 ARM64 Node 实际版本、真实供应商请求、六包主功能、原路径旧用户会话恢复、签名恢复 APK 均未验证。`evidence/adb-devices.stdout` 为空设备列表。需要 W4/W6-A 在实际设备补验，不能把本轮桌面结果转换成设备 PASS。

## 输入与现场

| FACT：输入 | 绑定值 / 证据 |
|---|---|
| 根 HEAD | `69ec483749f2139a548b6e2de4df968ca04e81b9`，开始/结束相同 |
| pipocket HEAD | `7182ed947b97aba909dd39858d0ac0455b53262f`，开始/结束相同 |
| 唯一审计输入 | `../W0-F/pi-1.3-to-1.5-audit-2026-11-04.md`，`3f8c932cdf45a7a78f8fd15e2372a26e03ad89a50dfcfead911251e8d56205ee`，收尾不变 |
| 审计说明 | 读 W0-F.md、矩阵及 W3 最小清单；新 schema/formats、compat、宿主 typebox、jiti、WASM 入口均纳入检查 |
| 规则/项目/任务/架构 | 根 AGENTS、PROJECT、TODO、派发 v3、MEMORY 架构约定；读取字节哈希见 `evidence/inputs.json` |
| 原资产 | pi 1.3.0 / assetVersion 12；`pi.tgz` 14,712,812 B / `8962943cd3e52349be64543e0e5c5a4cadc503c94a1b93b605f11df36a282b17` |
| 安装架构 | `EngineSetup` 读真实 `engine_manifest.json`；`EngineAssetTransaction.installBundle` 统一安装 pi/npm，以 active marker、包版本、CLI hash 和 required paths 判定。未改架构 |
| 独立副本 | 系统临时目录，`work.json` 留路径标识；复制 pipocket 的 265 个 app/tools 已跟踪路径及当前 package_config，未复制未跟踪工作 |

**FACT**：两个仓库开工时均已有未跟踪资料，根还有已跟踪修改。完整状态与命令退出码在 `evidence/start-*-status.*`、`end-*-status.*`、`commands.jsonl`。收尾 pipocket 状态新增/丢失均为 0；根排除 W3 后无状态条目丢失，新增为其他任务的 lead/W1 复核资料，见 `status-recheck.json`。不称工作树干净。

**FACT**：执行期间 TODO、派发 v3、W1 报告由外部工作更新；前后哈希在 `input-recheck.json`。已读 lead/W1-review.md 的补正说明：W1 旧稿保存在 lead/W1-corrections；本轮使用的六包固定版本未变。W0-F 审计哈希仍匹配，不覆盖上述并发修改。

## 来源、固定版本与闭包

**FACT**：官方标签查询 `git ls-remote https://github.com/earendil-works/pi.git refs/tags/v1.5.0 refs/tags/v1.5.0^{}` 返回 `f9a26365568127461c47a07a37dcb42c140a3ac5`，退出 0，见 `upstream-tag.stdout`。未追 latest。官方来源为 https://github.com/earendil-works/pi/tree/f9a26365568127461c47a07a37dcb42c140a3ac5 和 https://registry.npmjs.org/ 。

**FACT**：隔离 package.json 只声明 `@earendil-works/pi-coding-agent: 1.5.0`；执行 `npm.cmd install --ignore-scripts --no-audit --no-fund --registry=https://registry.npmjs.org --cache=<隔离目录>/cache`，退出 0，123 包。保留 npm 的 deprecated 警告和更新提示，未执行更新。精确传递版本固定在 `evidence/package-lock.json`。

**FACT**：按锁重新下载全部 **123** 个 tarball，逐包重算 sha512 与 lock integrity 一致；六个审计固定包的 integrity 同时与 W0-F 表核对。每包 URL、版本、license、integrity、tarball SHA256、字节数在 `npm-integrity.json`。这是本轮下载校验，不是转引审计的包内容验证。

| FACT：关键包 | 归档版本 | 声明许可 |
|---|---|---|
| pi-coding-agent / pi-agent-core / pi-ai / pi-codemode / pi-mcp / pi-schema / pi-tui / pi-telemetry | 全部 1.5.0 | MIT |
| jiti | 2.7.0 | MIT |
| typebox（保留宿主依赖） | 1.3.27 | MIT |
| quickjs-wasi | 3.6.2 | MIT |
| @silvia-odwyer/photon-node | 0.3.4 | Apache-2.0 |

**FACT**：旧 `closure.mjs` 在隔离副本只替换根路径后运行：339 个 dist JS 文件、21 个静态根包、116 个传递包、该算法未报告缺失项。旧算法按名称取最浅目录、跳过未安装 import，不能单独证明动态依赖完整；本轮另将锁中每个安装路径与归档实际 package.json 逐项核对。123 个锁条目中 121 个打入归档；仅省略 `@types/node@26.6.6` 与 `@types/retry@0.12.0`（沿用旧脚本的类型裁剪）。依据：`closure.*`、`package-reconciliation.json`。

**FACT**：保留嵌套目录，沿用原 `assemble.mjs` 的测试/示例/类型/map 裁剪；未改包运行源码。121 个实际包 manifest 均有 license 字段，依赖/optionalDependencies 与 manifest 哈希在 `archive-packages.json`，114 个许可/声明文件的路径及哈希在 `license-files.json`。归档全部 6,418 个普通文件的路径、大小及哈希在 `archive-members.json`，无符号或硬链接；旧归档成员在 `old-archive-members.json`。

**FACT**：候选解包后的模块入口检查退出 0：agent、ai、ai/compat、schema、schema/formats、codemode、mcp、jiti、jiti/static、typebox、quickjs-wasi、photon；检查 QuickJS 的主 wasm、url.so、crypto.so 为 WASM 魔数。Photon 使用随包的 `photon_rs_bg.wasm`（1,881,634 B）。见 `module-entries.stdout`。这证明桌面入口可导入，不是所有动态路径执行成功。

**FACT**：归档另含 pi-tui 的 6 个 darwin/linux/win32 `.node` 文件，沿用原打包范围保留；`native-platform.js` 的 helper 只处理 darwin/win32，linux 剪贴板另需 DISPLAY，Android 未进入这些平台分支。原始源码及原生清单见 `native-inspection.json` 和 `native-platform.js`。

**UNKNOWN**：上述源码分支和 WASM 文件检查不能证明 Android 可执行。W4/W6 须验证 ARM64 Node、图像处理、QuickJS/codemode 与扩展原生路径；pi-lens 的 Android 原生供应缺口仍按 W1/lead 复核处理，不随本轮资产关闭。

## 实际检查与限制

| FACT：操作 | 实测结果 / 证据 |
|---|---|
| 桌面 Node | v24.21.0；`--version` 返回 1.5.0，退出 0；`smoke4/version.json` |
| 无扩展引擎 | `get_state`、`get_commands` success=true；关闭 stdin 后退出码 0，无强杀；`smoke4/rpc-clean.*` |
| 旧会话副本 | 原 F3 导入/分支探针 JSONL，SHA256 `923d2f4fe4c472f537141b89fed407070e01fc3c10b76ce74b5eb5bf0e61fa41`；只改副本头行 cwd 为隔离 Windows 工作区。`switch_session`、state/commands/messages/stats 成功、sessionId 保留、当前分支返回原 f3a/f3c 两条消息；`old-session-verification.json` |
| 旧会话写入观察 | 引擎在副本追加 thinking_level_change=off；原消息条目保持，副本前后哈希实际不同，原始文件不变。完整副本收尾状态保存在 `old-session-after.jsonl`，全部哈希见 `smoke4/old-session.json` |
| W1 输入加载 | 复制 W1 自己的隔离 npm 树，未复制用户 auth/models；同六包精确版本。目标归档引擎复用 W1 probe 得到 pi-ai/pi-coding-agent 1.5.0、34 工具（含 24 扩展工具）、56 命令；含 ask_user_question、todo 等；正常 EOF 退出 0。`w1-target-probe.json`、`w1-target.stdout.jsonl`、`w1-target-exit.json` |
| Dart 检查 | SDK 3.13.4；`dart analyze` 退出 0，No issues found；`dart-analyze.*` |
| 项目逻辑测试 | 隔离候选 app 运行 `tools/run-logic-tests.ps1`，退出 0，**58/58 文件通过**；`logic-tests.*`。计数来自实际输出，非历史文档 |
| 真实资产迁移 | 12/1.3.0 安装 → 新 13/1.5.0 第二次交换注入失败 → 旧包仍 active → 成功升 13/1.5.0 → 用原旧包安装为 14/1.3.0；会话/设置真实文件副本字节不变，退出 0；`real-asset-migration.*` |

**FACT**：只发送读取/切换会话协议命令和注册探针，未发 prompt、未调用模型或扩展工具。运行使用隔离 PI_CODING_AGENT_DIR、HOME/USERPROFILE，移除名字匹配 API_KEY/TOKEN/SECRET/CREDENTIAL 的环境变量。`--offline` 和无 prompt 不能证明整个扩展进程树没有任何联网；未做网络观测，不作该绝对断言。未修改桌面 pi 配置。

**UNKNOWN**：六包这里只验证目标归档的加载/注册；主功能、交互、授权、后台 spawn、原生组件仍交 W4，手机/平板交 W6-A。W1 的 Windows 主功能记录也不能替代目标设备验证。

## 实际错误与复盘

**FACT**：初次系统临时子目录创建被沙盒拒绝（WinError 5），后续 install 因目录未建立得到 WinError 267；获准以系统临时目录重跑后完成。原终端错误摘录见 `initial-errors.txt`，不是成功日志。构建入口未复制任何旧产物来冒充新包。

**FACT**：第一轮 smoke 使用不存在的 get_all_tools，退出 1；同时 `--no-session` 遮盖显式旧会话。第二轮去除遮盖后 CLI 因 Android cwd 不存在拒绝；第三轮实际 switch_session 同样拒绝，均退出 1。原始 stderr 保留在 `smoke.stderr`、`smoke2.stderr`、`smoke3.stderr`，首两轮原始帧在对应目录。第四轮仅调整副本 cwd 后通过，必须保留该条件，不称原路径兼容通过。

**FACT**：首轮文本补丁用换行归一化读取，git apply --check 退出 1；保留 `patch-check-attempt1.stderr`。改为沿用源文件原始 CRLF 字节生成候选与补丁后检查退出 0。最终候选和已测试隔离文件只存在行尾差异，内容归一化逐字节一致（`final-delivery.json`）。

**INFERENCE**：本轮可复用教训是：旧会话读取必须核验身份与实际消息；跨平台 cwd 不可被误归为会话格式不兼容；补丁须保留原文件字节约定。现有 AGENTS 的证据、路径及哈希纪律覆盖这些问题，无需由 worker 修改永久规则；若后续相同平台原路径也失败，应按新证据重新排查。

## W6 合并与恢复方案

操作顺序：

1. 核对 pipocket HEAD、既有状态及 `evidence/inputs.json` 的三项原文件哈希：pi.tgz、engine_manifest.json、asset_bundle_test.dart。若变化，比较差异再合并。
2. 在 pipocket 根运行 `git apply --check <W3>/W3-text.patch`，再由 W6 应用；复制 `candidate/app/assets/engine/pi.tgz` 到真实资产路径，复核 `ASSET-SHA256.json`。仅三项文件变化，不改 App 版本、运行源码或 npm.tgz。候选夹具 piVersion=1.5.0，基线 13、故障尝试 14。
3. W4 以该资产做协议/六包功能验证；W6 合并后再执行 analyze/logic，构建 APK、准备经验证的恢复包，再操作设备。根十文档当前值回扫与发布记录由 W6 在实际集成时更新；本轮共享当前值仍为旧资产。

**FACT**：`recovery/` 保存原 pi.tgz、npm.tgz、manifest 和默认设置，哈希见 `ASSET-SHA256.json`。真实旧/新归档之间的失败恢复与旧资产重新安装已在 Dart 临时目录验证；保留会话/设置副本字节。没有清空设备数据、没有安装 APK。

**UNKNOWN**：正式恢复方案尚未完成设备验证。W6 应以原 v1.4.4 宿主与原资产制作同签名、versionCode 高于一期候选的恢复 APK，并使用与该包 manifest 一致、较候选更高的 assetVersion（本轮仅在资产层验证了 14/1.3.0）。须先备份并校验原会话/设置/凭证文件，再测试候选→恢复包覆盖、旧资产加载及会话/配置恢复；不应假定降版 APK 覆盖可行，也不能仅凭本轮资产测试宣称可回滚。凭证恢复与任意真实用户数据迁移本轮未验。

**FACT**：所有操作入口在 `run.py`；具体命令/cwd/退出码与原始 stdout/stderr 在 `evidence/commands.jsonl` 及同名文件。初始化、装配和探针的前置及错误见上文；复跑需要重新建系统临时目录，按 init→install→build→isolate→checks/smoke/inspect/extensions/migration 执行，首次安装后的传递闭包已冻结；复跑 install 会复用交付 lock 并执行 npm ci，须使用上述基线 checkout。扩展复跑还需 W1 固定 npm 树；其目录若已清理，交 W4 按 W1 锁重建。源流程仍为 `_scratch/pi130-2026-10-20/tools/{assemble,closure,smoke130}.mjs`。`smoke130.mjs` 只保留路径调整副本用于追溯；本轮实际验证使用 `smoke.mjs`，补充 get_commands、真实 EOF、旧会话与 W1 注册检查。

**FACT**：清理本轮临时目录及交付最终复核见 `evidence/cleanup.json`、`final-delivery.json`；W1 的目录归 W1 管理，本轮不删除。交接文件总哈希见 `SHA256.json`。
