# DS2 报告：完成 Android lens 安装、路由和依赖闭包（固定 pi-lens 4.4.8）

> **Worker**：DS2 ｜ **日期**：2026-11-05 ｜ **交付目录**：`docs/pi-1.5-handoff/deepseek-workers/DS2/`
> **输入计划**：`docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/README.md` + `DS2-lens.md`（11 步全做）
> **基线源码**：C3-R4 `candidate-source.zip`（600 文件 / 432,766,305 B 解包 / sha256 `9cba3213…5da2c`）
> **未完候选**：`C2-INCOMPLETE-OVERLAY.zip`（12 成员 / sha256 `0b77e0e4…cfc5301`）

## 0. 结论（一句话）

固定 pi-lens 4.4.8 的 Android 托管安装/启动接线/真实链接事务/引擎局部路由/许可闭包**能在宿主与 Linux 上复现并全部通过**；
产品补丁相对 C3-R4 基线的 apply/后像一致性已逐文件核验；**13 工具真机与平板实测仍归 DS6**（脚本与夹具已交，DS2 零设备操作）。

**FACT｜交付判定**：本 worker 的代码、测试、脚本、许可清单与证据已齐；设备侧与最终 asset15 重打归 DS5/DS6，DS2 **不声称**已关闭设备验收。

## 1. 输入、归属与基线（步骤 1）

**FACT**：`verify-dispatch.py` 默认只读复核 **PASS**（49 主输入、overlay 12 成员、8 提示词、16 交付文件双读哈希；`checks/verify-dispatch.log`）。

**FACT**：把 `candidate-source.zip` 解包到自有临时根，按 `C3-R4/final-v2-checks/source-before.json` **600/600 文件**逐字节哈希一致，无多余/缺失
（`checks/01-baseline.json`：`sourceMismatches=0`、`filesOnDisk=600`）。

**FACT**：`C2-INCOMPLETE-OVERLAY.zip` zip 完整性通过、**12/12 成员哈希**与 `C2-INCOMPLETE-OVERLAY.json` 一致；
其中 5 个"修改类"成员的 `baseSha256` 与 C3-R4 新鲜副本逐一对上，7 个新增成员在 C3-R4 中不存在（`checks/01-baseline.json` 的 `overlayDeltas`）。
⇒ 候选 = C3-R4 源码 + 12 个 overlay 文件，已在新副本重建（git baseline `1c0fae4`），未污染共享源码。

**FACT**：开工双仓状态已记录（`checks/start-state.txt`）：根仓库 HEAD `69ec4837…`（master，14 个既有已跟踪改动为历史遗留，DS2 未动）；
`pipocket/` HEAD `7182ed94…`（main）。收尾复核见 §10。

**ASSUMPTION**：overlay 的 `engine/pi-apk/dist/core/package-manager.js` 是"解包前像"，DS5 必须用 route 补丁把它真实重打进 pi.tgz；
DS2 不替 DS5 重打 asset（`INTERFACE-DS5.json` 已写清）。

## 2. 产品实现审查（步骤 2、6、11）

### 2.1 启动门：校验失败零 spawn（FACT）

代码路径（后像）：
- `EngineService._startInternal`（RPC 通道）：`ensureLibs` 之后、`_ensureShellPath` 之前插入
  `final lens = await _prepare(attempt, startupIo.ensureLens(nativeDir));`；`LaunchSpec.env` 内再合并 `lens.environment` 与
  `PATH=lens.bin:nodeShimDir:<用户/确定性 PATH>`（`product/app/lib/engine_service.dart`）。
- `EngineService._cliContext`（一次性 CLI 通道）：support/cli 走 `startupIo`（可注入），同样 `await startupIo.ensureLens(nativeDir)` 后注入 env。
- `EngineSetup.ensureLens`：`rootBundle` 读 `assets/engine/lens-assets.tgz` + manifest，`LensAssets(_installer).ensure(...)`；并发共享同一 Future。
- `EngineStartupIo.ensureLens`：非 Android 返回 null（桌面构建不触碰）。

**FACT｜零 spawn 红绿**：`app/test/runtime/lens_startup_test.dart` 4/4 通过（`checks/startup-test-post-fix.log`）：
① 托管包/工具 env + 保留用户 `PI_LENS_HOME`/自定义 env/PATH 前缀且不注入 `--extension`；
② **lens 校验失败时 launcher.processes 为空、currentLaunchSpec 为 null**（零引擎进程）；
③ stop 期间未完成的资产准备不晚到拉起旧代（stop 返回"准备未完成"，后续需显式 `forceReset`）；
④ 一次性 CLI 通道用真实宿主 Node 执行并观察到同一托管 env。

### 2.2 停止/代际语义（FACT/INFERENCE）

**FACT**：`_prepare` 把底层准备 Future 记入 `_preparations`，停止后 `_stopInternal` 先等 `_spawns/` orphan，再检查 `_preparations` 非空 ⇒ 抛"准备未完成"，状态保持 stopping + cleanupError，必须 `forceReset`（仅清理超时后允许）。
**INFERENCE**：因此"停止后准备晚到"不会拉起进程——`_startInternal` 在 `await _prepare` 之后连续调用 `attempt.check(_stopIntent)`，不满足即抛"启动已取消"。
**UNKNOWN**：真机上来不及走完 `_preparations` 的极端时刻（App 被系统杀死）只能靠下次启动的资产校验兜底；本轮未做杀进程级中断测试。

### 2.3 资产事务审查与一处修复（FACT，红→绿）

审查 `EngineAssetTransaction.install()`（单资产：暂存→校验→备份换入→提交→清理）与 `LensAssets.ensure()` 后，发现**可复现缺陷**：
崩溃（电源/杀进程）发生在"提交成功、备份尚未删除"之后时，`.pipocket-lens-assets-old-*`（以及半截 `-staging-`）会永久残留：
每次成功 ensure 都不会回收；残留累计 ≥2 个且托管目录缺失时，下一次安装会命中既有规则"旧资产恢复状态不明，请重试安装"而**永久无法自愈**（重试仍抛同一错误）。

**FACT｜红例**（Linux，`checks/recovery-red.log`）：第 4 项检查失败——
`Bad state: CHECK FAILED: stale committed backup dir is reclaimed on ensure`，退出码 255。

**FACT｜最小修复**：`app/lib/lens_assets.dart` 新增 `_removeStale(support)`，仅在**托管树整体校验通过后**回收本资产名下的 `-old-`/`-staging-` 目录；
校验失败时保留现场交给恢复/重置流程，不猜测删除；删除失败不阻断启动（下次再试）。16 行、无公共接口变化。

**FACT｜绿例**（`checks/recovery-green.log`，退出 0，18 项断言全 PASS）：陈旧备份/暂存被回收；崩溃窗口（1 个备份 + 目录缺失）恢复并重建 marker；
损坏文件/缺失 LSP 入口按 manifest 恢复；**歧义双备份仍拒绝**（KNOWN-LIMITATION，见 OPEN-ITEMS DS2-O4）；托管目录被替换成符号链接被拒；
工具链接被劫持后重建为已验证 native 路径；native 缺失时拒绝且不动已装树；用户 canary 不变。

**FACT｜性能测量**：warm ensure（sha256 52MB native + 13.6MB tgz + 1678 文件）在 WSL x86_64 上 **≈1.94 s/次**（`checks/recovery-green.log` 的 `MEASURE` 行）。
这发生在**每次引擎启动与每次一次性 CLI** 前；未做缓存（避免削弱完整性校验），作为风险项 DS2-O3 交 leader 决策。

### 2.4 引擎局部路由边界（步骤 6，FACT）

**FACT**：`package-manager.js` 的 route 只在同时满足以下条件时把 pi-lens 解析到托管包根：
① `process.platform === "android"` ② `parsed.name === "pi-lens"` ③ 环境存在 `PIPOCKET_LENS_PACKAGE_ROOT`
④ 用户条目**显式固定/已装 4.4.8**（`parsed.version==="4.4.8"` 或已装 4.4.8 且 semver 兼容）⑤ 用户未通过自定义扩展路径或绝对路径过滤"重定向"该包。
**FACT**：托管包 `package.json` 不是 pi-lens 4.4.8 时**明确抛错**（`Invalid bundled pi-lens 4.4.8`），不静默联网重下；
`managedLens` 时跳过 npm 更新检查。**FACT**：未选择/未固定/其他版本/桌面平台时行为不变（15 场景见 §3）。
**FACT**：App 侧不把 bundle 写成第 7 个默认扩展——启动测试断言 `engineArgs` 中无 `--extension`（步骤 2 测试①）。

## 3. 包、入口与 resolver 复跑（步骤 3、4、5）

**FACT｜1678 文件真实清单**：`lens-assets.tgz` = 13,596,385 B / sha256 `de3ce946…a563`，解包顶目录 `package/` 被剥离后 **1678 文件 / 68,185,168 B / 0 符号链接**；
manifest（240,481 B / sha256 `7ce8cf6a…d485c`，`version=2`、`piLensVersion=4.4.8`）的 1678 条路径+哈希与解包文件一一对应
（`checks/bundle-inventory.json`：`filesTotal=1678`、`packages=25`、`wasms=18`）。

**FACT｜两 JS 入口**：① 扩展入口 `npm/node_modules/pi-lens/dist/index.js`（package.json `pi.extensions: ["./dist/index.js"]`）；
② LSP 入口 `tools/node_modules/.bin/typescript-language-server`（54 B 纯 JS：`import('../typescript-language-server/lib/cli.mjs')`）。
两入口**用 host Node 实际执行成功**：`node .bin/tsc --version` ⇒ `5.9.3`；`node .bin/typescript-language-server --version` ⇒ `5.3.0`；
`node tools/node_modules/typescript/lib/tsc.js --version`、`node .../lib/cli.mjs --version` 同结果（`checks/entry-exec.log`）。
**FACT**：两 .bin 是**纯 JS 无 shebang/无执行位依赖**；pi-lens 4.4.8 的 Android 分支对 `TOOLS_DIR/.../.bin/{typescript-language-server,tsc}` 用 `process.execPath` 执行
（bundle `dist/index.js` 内 `Android app data JS shims are not directly executable; use embedded Node` 分支与 `launchLSP(process.execPath,[lspPath,'--stdio'])`），
⇒ Android 上"OS spawn 可执行"由内嵌 Node 承担，而不是靠 .import 包装。

**FACT｜原生 CLI**：`libast_grep.so` = 51,954,736 B / sha256 `ea4964fa…5def`（ELF64 AArch64；`sg-build1-readelf.stdout` 记录 Class/Type/Machine）。
**FACT（复用输入证据）**：C2-R4 在专用 x86_64 模拟器（ARM 转译）上直接从 `nativeLibraryDir` 执行该 CLI 得到 `ast-grep 0.51.0`，
并用**符号链接**执行同一二进制同样得到 `ast-grep 0.51.0`、实际搜索返回两处（`C2-R4/resume-20261105/app-emu-symlink-version.stdout`、`app-emu-symlink-search.stdout`）。
**UNKNOWN**：该证据属历史夹具、非最终候选/arm64 真机——由 DS6 重跑（DS2-O2）。

**FACT｜15 个真实 resolver 场景复跑**：用 **schema14 pi-apk 解包树 + route 补丁**（不是只在 overlay 目录里）跑 `resolver-test.mjs`，
**15/15 通过**、settings 字节未变（`checks/resolver-result-v2.json`、`checks/resolver-run.log`，13.9 s）。覆盖：
已装固定版、显式 4.4.8、未固定未装、未选择、其他版本、其他 pin、桌面、自定义路径、相对过滤禁用、autoload=false、旧绝对路径选择、
绝对包过滤、项目其他版本优先、未信任项目忽略、项目内固定去重 + 真实 loader（13 工具注册）。

**FACT**：route 补丁基线是 **schema14 pi.tgz 内的 `package-manager.js`（sha256 `09d95257…2d`）**，与 W3 pi 1.5.0 内同文件**逐字节相同**；
打补丁后 `1e3f5dd4…976`（= overlay 记录值）。⇒ DS5 用 schema14 重打 asset15 时可直接套用（`INTERFACE-DS5.json`）。

## 4. 真实链接事务（步骤 7，Linux 独占环境，FACT）

环境：Windows 侧的 **WSL2 Ubuntu-26.04**（开工 `wsl -l -v` 为 Stopped，DS2 本轮独占；未触碰共享 ADB/Java/Gradle）；
Dart SDK 3.13.7 官方 zip 下载后**按官方 `.sha256sum` 校验通过**（`eb99aed2…7229`）再解包；ext4 上创建工作目录，符号链接语义与 Android 一致（真链接）。

**FACT｜主资产测试（`test/asset/lens_assets_test.dart`，真实 v1→v2）**：修复后重跑 **exit 0**，8 条 FACT 全绿（`checks/asset-test-linux.log`）：
初始真实 v1 / 重复 ensure 字节不变；v2 提交失败保留 v1；v1→v2 升级源与 LSP 入口变化；损坏 grammar/缺失 LSP 入口按 manifest 修复；
归档摘要/native ABI/native 摘要三种坏输入均被拒且活动资产不变；**native 符号链接目标 == `nativeLibraryDir/libast_grep.so` 路径、链接资产被修复为普通文件**；
可执行入口被普通文件占用时拒绝；用户 canary 全部保留。首跑 97.42 s（含多次全量哈希）。

**FACT**：**Windows 侧同一测试仅 `errno=1314（无创建符号链接特权）` 项 UNKNOWN**，其余 7 条 FACT 通过（`checks/asset-test-windows.log`）——
与本轮修复前 C2 记录的边界一致；未用 mock 符号链接冒充通过。

## 5. 许可闭包（步骤 8，FACT）

产物在 `licenses/`：`NOTICE.md`（人读）+ `NOTICE.json`（机器索引）+ 5 份分项 JSON + 全部许可原文 + `pi-lens-android.patch`。

- **npm 17 包全部与官方 tarball 逐字节一致**：每个包记录官方 tarball URL/Bytes/SHA256 与 **integrity 校验通过**，并做**逐文件比对**；
  仅两处预期差异：① `pi-lens/dist/index.js` 为 Android 补丁（官方 `59e40189…` → 分发 `49a69d87…`，差异补丁 7 hunk / 22 行，见 `licenses/pi-lens-android.patch`）；
  ② `web-tree-sitter` 包 66 个官方文件外**多 2 个 grammar wasm**，二者与 `tree-sitter-wasms@0.1.13` 的 `out/` 字节完全一致（已在 `licenses/npm.json` 标注 `onlyInBundle`）。
  `@ast-grep/cli` 官方包不含许可文件，按同一上游 ast-grep MIT 文本归属（`ast-grep-0.51.0-LICENSE`，sha256 `9929990d…`）。
- **18 个 WASM**：12 个 pi-lens grammar 的来源由 **pi-lens 自带 `scripts/grammars.lock.json`** 锁定（hash 记录在 `licenses/grammars.json`）；
  bash 0.25.1 / yaml 0.7.1 用 bundle 内 `notices/` 原文；其余 10 个来自 `tree-sitter-wasms@0.1.13`，
  **其 pnpm-lock 按 gitHead `3e88dc9e…` 下载后 sha256 = `8c99adcd…`，与 GRAMMAR-MAP 记录的 baseLockSha256 一致**，
  由此取到 9 个底层语法源码包的**确切版本**（css0.20.0/go0.20.0/html0.20.4/java0.20.2/js0.20.4/json0.20.2/python0.21.0/rust0.20.4/ts0.20.5），
  逐个从 **npm 官方包**下载（integrity 记录）并保存其 LICENSE 原文（`licenses/grammar-licenses/`）；
  c/cpp 两个额外 wasm 同法补 `tree-sitter-c@0.20.8`/`tree-sitter-cpp@0.20.5`；cue 按 pi-lens lock 的 vendored 提交 `dd7b90e0` 取 MIT 原文。
- **native 217 crate 闭包**：`crates.json` 290 条（crate-integrity 279 份归档哈希匹配；各履约 license 文本 287 条）；
  15 个"无常见 LICENSE 文件"的 crate 复用 leader 已回源的上游许可文本（sha 逐一复算一致）；7 个 ast-grep workspace 包映射到同仓库根 MIT；
  其余从 crates.io `.crate`/固定上游仓库补齐。**3 个平台排除项**（r-efi、winapi-*-gnu，UEFI/windows-gnu）不进 Android 二进制，已如实记录（DS2-O5）。
- **TLS 内嵌依赖 25 项**：`typescript-language-server@5.3.0` 的 cli.mjs 内嵌包按 C2 已审计的 yarn.lock 清单 25/25 有官方许可原文（`licenses/tls-bundled/`）。

**FACT**：`NOTICE.json` 记录全套归档哈希（lens tgz / manifest / native / 17 npm tarball / 18 wasm / 290 crate 归档 / 25 tls 包），无空白条目；
仅 3 个平台排除项无原文（原因+声明许可已写清）。**INFERENCE**：许可结论可支持分发审核，但**不构成法律意见**。

## 6. DS6 交接（步骤 9）

见 `ds6/README.md` + 4 个脚本 + 夹具 + `EXPECTED.template.json`：13 工具真实矩阵（复用 C2 契约：先 activate、真实 RPC、诊断身份从真实输出生成、
replace 预览/写入/恢复三段）、fresh-session **7 项**（13 工具再注册、defer 不跨进程、suppress 持久、身份稳定、冷索引不吞、写入中断无半文件、超时无孤儿）、
资产 inspect/损坏修复/链接身份/超时清理、前台+尺寸+包身份安全门。**任一期望哈希为空脚本 fail-closed**（防止旧 APK 证据挪用）。
**FACT**：DS6 脚本只做 `py_compile` 与 JSON 校验（`checks/ds6-syntax.log`），**未在设备执行**。

## 7. 质量门（步骤 10，FACT）

| 检查 | 结果 | 证据 |
|---|---|---|
| `dart analyze`（v2 全量，修复前后各一次） | **No issues found**（文本命中，非只看退出码） | `checks/analyze.log`、`checks/analyze-post-fix.log` |
| `flutter test test/runtime/lens_startup_test.dart` | **4/4 通过**（修复前后各一次） | `checks/startup-test.log`、`checks/startup-test-post-fix.log` |
| `dart run test/asset/lens_assets_test.dart`（Linux ext4） | **exit 0，8 FACT 全绿** | `checks/asset-test-linux.log` |
| 同上（Windows） | exit 0；**仅符号链接项 UNKNOWN（errno 1314）** | `checks/asset-test-windows.log` |
| Linux recovery probe（红→绿） | 红 exit 255 → 绿 exit 0（18 PASS） | `checks/recovery-red.log`、`checks/recovery-green.log` |
| `node resolver-test.mjs`（15 场景） | **15/15** | `checks/resolver-result-v2.json` |
| `tools/run-logic-tests.ps1`（完整逻辑套件，Windows 单次） | **61/63 通过**；2 个重资产文件超时，同文件在 Linux 均 PASS（见 §7.1） | `checks/logic-tests-full.log`、`checks/logic-asset_*-linux.log` |
| 补丁 apply check/apply + 后像逐字节 | **全 PASS**（7 产品 + 3 测试后像、route 结果 = 1e3f5dd4…） | `checks/patch-verify.json` |

### 7.1 逻辑套件说明（FACT/UNKNOWN）

**FACT｜官方脚本单次全跑（Windows）**：`tools/run-logic-tests.ps1` 的干净单次运行为 **61/63 通过、2 个文件失败**
（`checks/logic-tests-full.log` 末尾计数行"逻辑测试：61/63 通过，2 个文件失败"）。失败的 2 个文件是 `asset_bundle_test.dart`
与 `asset_transaction_test.dart`（两者都是对 15 MB `pi.tgz`/`npm.tgz` 做多次整套解包的重资产用例）。
**FACT｜这两个文件的用例在同一源码、同一断言、同一资产上于 Linux（WSL ext4）直接运行通过**：
`asset_bundle_test` exit 0 / 40 s（含 13 项断言与嵌套 kill 子进程），`asset_transaction_test` exit 0 / 16 s
（`checks/logic-asset_bundle_test-linux.log`、`checks/logic-asset_transaction_test-linux.log`）。
**FACT**：两文件只 import `dart:io` 与 `engine_asset_transaction.dart`，**不 import DS2 修改的 `lens_assets.dart`** ⇒ 与 DS2 产品改动无关。
**INFERENCE**：Windows 侧失败表现为"重资产文件在本机超时/极慢"（本轮另用 900 s/文件也仅完成首项后仍无进展，被显式终止），
不是逻辑断言失败；根因指向 Windows 文件系统 + Dart build-hooks 在该用例量级下的耗时/竞争，但**未单独定位到具体系统调用**。
**UNKNOWN**：Windows 上两文件的准确耗时与卡点（缺 Windows 侧 perf/IO 证据）；**不把 Linux 通过改写成 Windows 63/63**。
**FACT｜纠错**：本轮早期把管道末命令的退出码（`n | Select-Object`）当成脚本退出码，曾误记"逻辑套件 exit 0"；此处以干净单次结果为准。

## 8. 开放项（与 `OPEN-ITEMS.json` 同源）

| id | 状态 | 摘要 |
|---|---|---|
| DS2-O1 | UNKNOWN | 真机/平板 13 工具与 fresh-session 未执行（DS6） |
| DS2-O2 | UNKNOWN | 最终候选的 Android symlink + native CLI 执行（历史模拟器证据不能替代） |
| DS2-O3 | OPEN-RISK | 每次启动全量资产校验 ≈1.94 s（WSL x86_64），未做缓存 |
| DS2-O4 | KNOWN-LIMITATION | dest 缺失 + ≥2 个 old 备份 → 明确拒绝（不猜测），需显式重置 |
| DS2-O5 | FACT | 3 个平台排除 crate 无许可原文（不进 Android 二进制） |
| DS2-O6 | UNKNOWN | `TSSERVER_PATH` 无读取方（保留兼容字段） |
| DS2-O7 | UNKNOWN | native "217 Compiling" 链接子集未重算（crates.json 为 290 编译输入清单） |

## 9. 越界与清理（FACT）

- **零设备操作**：全程只在开工时被动执行过一次 `adb devices`（列出一台平板，未 `-s` 任何命令、未安装/未切前台/未 reverse/未 run-as）；手机/平板/模拟器均未操作。
- **共享源码只读**：`pipocket/` 无改动（收尾 git status 与开工一致）；根仓库未触碰既有 14 个已跟踪改动；本任务只新增 `docs/pi-1.5-handoff/deepseek-workers/DS2/`。
- **临时目录**：Windows 唯一临时根 `C:\Users\12648\AppData\Local\Temp\ds2-lens-20261105-150834`；WSL 侧 `/root/ds2linux`。归档验收后按原生方式删除并复读不存在（详见 `checks/cleanup.json`）。
- **未读取用户凭证/未跑计费调用**：测试只用合成 fixture 与官方包元数据。

## 10. 复盘建议（交 leader，不自行改长期记忆）

1. **资产事务的"成功即提交"必须有配套回收**：本轮缺陷（陈旧 `-old-`/`-staging-` 永不再清理，最终把恢复路径毒化成"请重试"死循环）
   适合升级为规则：凡是"备份换入"式安装，都要在**校验通过后**回收本名残留，并在测试里造一次"提交后崩溃"红例。
2. **完整性校验的成本要显式化**：52MB+13.6MB+1678 文件的逐次哈希是正确性选择，不是性能中立；至少要在报告里量化（本轮 1.94 s/次），由 leader 决定是否缓存。
3. **平台排除依赖的许可证**：不要为"补全清单"给 UEFI/windows 目标 crate 编造文本；记录"不进最终二进制+声明许可"是更诚实且可审的闭环。
4. **本机 flutter/dart 并发跑测试易卡 build hooks**：同一 workspace 同时跑 `flutter test` 与多次 `dart run` 逻辑套件时出现过停滞；后续串行跑并保留完整日志尾部。
