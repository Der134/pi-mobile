# DS2-after-lead16-R6 报告（DS2 R6 返工；§2 起为 R4/R5 历史内容，已标注）

**R6 一句话（2026-11-06 19:xx，FACT）**：本轮按 Leader 返工指示 D1–D8 执行；主机侧交付自洽与重封已完成（D4/D8 DONE），自有模拟器已停止（D7 设备部分完成，任务根清理待 Leader 最终确认）。设备项 D1（成功事件持久化）、D2（13/13 最后一行）、D3（P9 原夹具）、D5（P6 测量）、D6（LSP 测量）未能在本轮稳定取得新成功样本：本 worker 自有模拟器在 18:3x–19:4x 多次进入 App 生命周期卡死（`尚未确认引擎已结束` / `保活不可用：清理未完成`，引擎 turn 停在 0 步），按“不硬凑”原则保持UNKNOWN/UNMEASURED/OPEN，未降低 expected、未改冻结资产。历史 R4/R5 结论见 §2 起。

- 任务根：`D:\PiAndroidTemp\workspaces\DS2-20261106-1247k3m9`（本 worker 唯一 nonce）
- 输出：`F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R6\`（R6 返工目录；父交付 R5 在 `DS2-after-lead16-R4`）
- 模型：runtime 声明 `deepseek-flash`；思考开关/档位未在本入口暴露 ⇒ **UNKNOWN**（不虚构 high）
- 实体手机/平板：**未使用**（DS2 合同禁止）；全部设备证据来自自有独占模拟器 `emulator-5608`
- 共享仓/封存：未改、未提交、未发布；只读输入未覆盖

## 0. R6 返工结果（D1–D8，2026-11-06 19:xx）

| 项 | 状态 | 证据/说明 |
|---|---|---|
| D1 成功 mark-late 原始事件持久化 | **UNKNOWN（证据缺口未消除）** | 原成功事件 47,965 B（`ae2f2125…`）在任务根已被后续尝试覆盖，不可找回；本轮干净重跑受 App 生命周期卡死阻断，仅取得 1,105 B 未完成事件（`raw/device/events-20261106T184742.jsonl`，sha 见 `checks/P10-R6-send-20261106T184742.json`）。按指示保留 UNMEASURED，不以派生 check 冒充原始证据。 |
| D2 13 工具矩阵最后一行 `lens_diagnostic_mark` | **UNMEASURED（OPEN）** | 封存 tsconfig/sample 已在设备就位（R5 末次 sha 回读 `d68fa688…`/`1228ecc4…`）；本轮触发链未取得 identity：一次 turn 停在 0 步（App 卡死），另一次消息发送后无 tool_result。保持原 expected 13 行不变。 |
| D3 P9 原未预激活夹具 | **NOT RUN（OPEN）** | 原夹具 sha 已回源复核 = `ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725`（与 Leader 指示一致）；因设备生命周期卡死未执行；不以 adapted 夹具冒充。P9-WORKSPACE-ENTRY 按 Leader 维持 PARTIAL。 |
| D4 新目录 + 全量清单 + 无陈旧 check | **DONE** | R6 目录由 R5 字节复制（780/780 校验通过，`checks/R6-copy-verify.json`）；修复 REPORT 首段与 P11-final-verify（本轮重算 N/N）；删除未声明 `ASSEMBLY-SUMMARY.json`；新增 `DELTA-R6.json` / `DELIVERY-R6.json`。 |
| D5 P6 设备测量（六包/RSS/OOM 终态） | **NOT DONE（OPEN）** | 设备在测量前进入不可用卡死态；未伪造采样。R5 已有 `NODE_OPTIONS=980`、引擎 `VmHWM=214,704 kB` 单点证据沿用。 |
| D6 LSP 稳定性测量（不改冻结资产） | **PARTIAL** | 本轮未取得新 tsserver 时序测量；冻结资产字节未变（见下）；R5 观测到 `LSP Active: typescript, ast-grep` 与 `LSP Failed` 交替，结论“仍 OPEN”。 |
| D7 TEMP 清理 | **PARTIAL** | 自有 `emulator-5608` 已停止并复读消失（实体机 `02888C1205441540` 未触碰）；任务根 `D:\PiAndroidTemp\workspaces\DS2-20261106-1247k3m9` 暂未删除（不可逆操作，待 Leader 确认 R6 交付后执行）。 |
| D8 报告质量 | **DONE** | 本报告与 `checks/R6-STATUS-D1-D8.json` 逐条标注 FACT/INFERENCE/UNKNOWN；OPEN-ITEMS 保留原 id/owner/closeWhen。 |

**冻结资产未变（FACT）**：`artifacts/lens-assets.tgz=6e8572ae…`、`lens-assets-manifest.json=7ed6719d…`、`pipocket-ds2r4-debug.apk=d3c4d212…` 与 Leader 冻结值逐一复核一致（见 `checks/R6-STATUS-D1-D8.json.frozenAssetCheck`）。

**设备卡死证据（FACT，按原样记录，不归因产品）**：19:15 引擎启动后 App 卡片显示 `引擎运行中` 但附 `保活不可用：清理未完成：等待超时`；19:30 手动发送消息后 UI 出现 `matrix`/`停止生成`/`未确认停止 · 查看恢复选项`、`1 轮 · 0 步`，事件流无 `tool_result`。属 App/仿真器生命周期环境问题；不作为产品红绿例。

## 1. 输入与基线（FACT）

- `FINAL16/candidate-source.zip`：实测 SHA256=`7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`、427,334,154 B、622 成员、`testzip` 干净、无绝对/越界/链接成员；解包 622 文件、546,271,380 B、tree SHA256=`2f58742b6243b44933636d6fe47981ed12b6da52b62f0da66da858090d6b2642`（`checks/P0-final16-verify.json`、`checks/P0-extract.json`）。
- 固定资产全部匹配派发常量：`pi.tgz=0b38ddf1…`、`npm.tgz=cb7359b4…`、`engine_manifest.json=31dfc95e…`（解析 assetVersion=16 / piVersion=1.5.0）；源 `lens-assets.tgz=de3ce946…`（`checks/P0-keys.json`）。
- leader 替换候选 `DS2-0001/0002`：预像与 DART-CORRECTIONS 一致，`git apply --check`/`apply` 均 exit 0，后像 `66d9416f…`/`ebf94ce6…` 与清单一致；**未叠加 R3 0001/0002**（`checks/P2-leader-patches.json`）。
- 环境：`Run-DS2.cmd`→官方 `Use-ProjectTemp.cmd`；TEMP/TMP/TMPDIR=`D:\PiAndroidTemp\temp`；真实程序全部经 `run-op.py` 记录 argv/cwd/env/exit/原始日志（`OPERATIONS.jsonl`）。Flutter 3.47.5 / Dart 3.13.4 / JDK22 / SDK build-tools 36.0.0 / Node v24.21.0（`checks/P0-toolchain.json`）。
- 双只读仓：root HEAD=`69ec483749f2139a548b6e2de4df968ca04e81b9`，pipocket HEAD=`7182ed947b97aba909dd39858d0ac0455b53262f`（本报告交付物中只记录，不改）。

## 2. 派发步骤逐项状态

### P1 上轮原始日志耐久归档 —— DONE
- R3 运行根 evidence 19 文件 + scripts 16 文件 + 审计用候选 APK，逐字节复制到 `raw/prior-round/R3-run/`（36 文件、186,367,032 B，复制后哈希逐个匹配）；R3 三个 APK + idsig 的 SHA256 单列记录；R2 运行根 logs/evidence/scripts 均为 0 文件、8 GB work 树不复制（`checks/P1-archive.json`、`raw/prior-round/MANIFEST.json`）。
- R2 封存清单 41/41、R3 封存清单 11/11 哈希全部匹配（`checks/P1-archive.json`）。
- 元数据错误以**追加勘误**形式写入 `raw/prior-round/ERRATA.json`（12 条 NOTICE 仍 MISSING；R3 APK 未耐久入清单；kernel 与 baseline 同字节；tgz 顶层不统一；0003 信任绕过；0002 截断声明；R3 无引擎/无工具结果保留；R3 无 REPORT），旧 raw 未改。
- 未删除任何归属不明目录；未接管他人设备；旧被拒删项未重试。

### P2 FINAL16 干净副本 + leader 候选 + 真实 analyze —— DONE
- `checks/P2-baseline-git.json`：src 建 git baseline，HEAD=`ed2b8b5d…`（打包 `.gitignore` 只跟踪 100 文件；因此变更检测改用与 FINAL16 zip 的逐字节比较，见 P11）。
- `checks/P2-analyze.json`：真实 `dart analyze` exit 0、`No issues found!`。

### P3 受管 tools 目录 + JS 0003 回源最小修正 —— 源码/主机 DONE，设备发现绿例 PARTIAL
- 回源事实：pi-lens 4.4.8 `dist/index.js` 既有 `TOOLS_DIR = android && PIPOCKET_LENS_TOOLS_DIR ? env : pi-lens/tools`（:37511）、`discoverManagedTool`（:52020）、`getToolPath` 检查 `<TOOLS_DIR>/node_modules/.bin/<binary>` 并跑 `--version`（:35520/:35543）、`SgRunner.doEnsureAvailable` 只探测 PATH/npx/global/platform（:52937-52960）。R3 0003 在信任过滤前探测且未校验绝对路径/归属，已弃用。
- 产品修正（`patches/product/app__lib__lens_assets.dart.patch` 的后像）：受管链接固定到**唯一** `<dest>/tools/node_modules/.bin/{ast-grep,sg}`（=导出的 `PIPOCKET_LENS_TOOLS_DIR`），目标为 nativeLibraryDir 的绝对 `libast_grep.so`；`_matches` 仅接受这两个受管相对路径且必须指向精确目标，未知 Link/普通文件/目录逃逸仍拒绝；wrong-target 链接不删除、硬失败交恢复/重置；`_ensureOnce`/事务暂存分别用带/不带受管链接的判据。主机测试 `ds2r4_lens_install_test.dart` 验证：平铺顶层被真实解包器拒绝（红）、统一 `package/` 被接受（绿）、损坏修复、**连续两次 ensure 不重复安装（marker installedAt 不变）**、reset/再装、canary 保留；Windows 链接权限 errno1314 单列 UNKNOWN。
- JS 修正（`checks/P3-js-patch.json`）：在 SgRunner 中复用既有 `discoverManagedTool("ast-grep")`，仅接受**绝对路径且 realpath 不在项目 cwd 内**的受管路径，再走既有 `probeCommand`（要求 ast-grep `--version`）验证；PATH/npx/global 各层与项目信任门未放松。before=`49a69d87…`、after=`8aadb707…`、插入 1543 B、`node --check` exit 0。
- 设备实测（`checks/P8-engine.json`、`checks/P9P10-final-state.json`）：App 在 Android 上真实安装 v3/v4 lens 资产后，`files/pipocket-lens-assets/tools/node_modules/.bin/` 实际出现指向 `nativeLibraryDir/lib/arm64/libast_grep.so` 的 `ast-grep`/`sg` 绝对链接；`PIPOCKET_LENS_TOOLS_DIR` 指向该目录。**FACT（设备红→绿）**：P10 矩阵中 ast-grep 三个工具均 `isError:false` 且有真实载荷（`ast_grep_search` 命中 `sample.ts:4:21 alpha(41)`、`ast_grep_replace` DRY-RUN/APPLIED、`ast_grep_outline` 结构），且 pi-lens 状态行出现 `LSP Active: ast-grep`，即 P3 受管发现修复在设备层闭环。

### P4 资产 tgz 真实解包合同 —— DONE（主机字节级 + 设备真实安装）
- 源 tgz 顶层统一 `package/`（npm 1537、tools 139、notices 2）；R3 生成器曾把成员拍平为 notices/npm/tools 顶层，真实 `EngineAssetTransaction._extract` 会以“资产顶层目录不一致”拒绝——主机测试已把该红例复现（`checks/P4-lens-install-real.stdout`）。
- 候选资产（`artifacts/lens-assets.tgz`，**当前 v4**）：1,691 成员、全部在单一 `package/` 下、mode 0o644、无目录/链接成员、确定性构建（mtime/uid/gid=0）；manifest **v4**、files=1691、`archiveSha256=6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7`、`manifestSha256=7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d`（`checks/P3-candidate-lens.json`；上一轮 v3=`293c31cd…` 已由 v4 取代，v4 仅新增 Android LSP 校验超时下限这一处最小改动）。
- 真实 Dart 安装入口接受同一 tgz（主机 `dart run test/asset/ds2r4_lens_install_test.dart` 全 PASS）；设备端 App 对 v3 与 v4 均真实安装并写 marker（v4：`.installed`=`{"assetVersion":4,"files":1691,"installedAt":"2026-11-06T07:22:32Z"}`），即升级路径（v3→v4、旧 nativeLibraryDir 链接重建）由产品自身完成（`checks/P9-install-rebuild.json`、`checks/P10-lsp-test.json`）。共享 FINAL16 资产字节未覆盖；冻结由 DS5 决定（OPEN-ITEMS `DS5-FREEZE`）。

### P5 13 项 grammar NOTICE + 18 分发路径 —— DONE（资产级）
- 按 R2 已解出的逐 wasm hash→上游版本/提交→许可文本映射，新增 13 份 notice（10 core + c/cpp + cue），保留原 bash/yaml notice；共 18/18 分发路径有覆盖（5 份原有 + 13 新增），TSX/TypeScript 共用来源但逐路径各一成员。每一行的 wasm sha、上游版本/提交、许可文本 sha、最终 notice 成员见 `artifacts/GRAMMAR-NOTICE-MAP.json`；最终 tgz 成员内容实际齐全（`checks/P3-candidate-lens.json` 逐成员哈希校验，非 tar 列表/写 marker 冒充）。

### P6 堆策略（仅引擎子进程、双通道）—— 主机 DONE，设备测量 PARTIAL
- 移除 leader 候选里的任意整数环境开关 `PIPOCKET_ENGINE_HEAP_MB`；新增 `EnginePlatform.deviceTotalMemoryMb()` 与 `EngineService.engineHeapNodeOptions()`：读设备总内存 25%、clamp 512–1536 MB；RPC 通道注入在 `engine_args.json` env 之前（显式配置优先覆盖），一次性 CLI 通道在 `piVersion/runCli` 实际 spawn 处注入；不修改全局环境；继承 `NODE_OPTIONS` 已含 `--max-old-space-size` 时原样保留、不重复追加。
- 主机 5/5 运行时测试通过（`checks/P6-*.stdout`，`ds2r4_engine_heap_test.dart`）：4096→1024、2048→512、16384→1536、未知内存保留继承值、显式 `engine_args` 值优先、真实 host Node 观测到 CLI 通道同一值。
- 设备实测：引擎子进程真实环境 `NODE_OPTIONS=--max-old-space-size=980`（设备 MemTotal=4,013,816 kB → 25%≈980）、`PIPOCKET_LENS_PACKAGE_ROOT/TOOLS_DIR` 正确（`checks/P8-engine.json` children）。P10 运行期间测得引擎 node 进程 `VmHWM/VmRSS=214,704 kB`，App 进程内存多为 835–936 MB（含 Flutter 与资产缓存，非引擎堆）；**UNKNOWN**：六包加载、峰值 RSS 序列、资源不足终态未测（设备生命周期/算力限制，见 OPEN-ITEMS）。

### P7 真实源码前台 Flutter debug 构建 —— DONE
- 隔离构建镜像 + 唯一 debug 身份 `com.pipocket.pipoc.ds2r4.debug`（仅镜像内 `applicationIdSuffix` 覆盖 + 合成未用 release 占位 + 机器本地 `local.properties`；产品源码未改）。
- `flutter build apk --debug --target-platform android-arm64 --no-pub` exit 0 且输出含 `Built build`（`checks/P7-build.json`）。
- 最终 APK（重建后含 P9 修复 + 资产 v4）：`artifacts/pipocket-ds2r4-debug.apk`，192,888,609 B，SHA256=`d3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81`，包名/ABI/versionCode 253/versionName 1.4.4-debug、apksigner exit 0；APK 内 `pi.tgz/npm.tgz/engine_manifest.json` 与固定常量一致、候选 lens tgz/manifest（v4）与构建源逐字节一致、`lib/arm64-v8a/libast_grep.so=ea4964fa…`、libnode=jniLibs 同字节；`kernel_blob.bin` 与 FINAL16 baseline 不同且含新代码标记 `engineHeapNodeOptions`×5、无被移除的 `PIPOCKET_ENGINE_HEAP_MB`（`checks/P7-build.json`、`checks/P7-apk.json`）。
- 静态检查 `No issues found`；原逻辑 runner **64/64 通过**（1282.0 s，`raw/logs/P7-logic-suite-powershell.stdout.txt`）；受影响 runtime 全套 **20 文件/163 成功、0 失败、0 错误、0 跳过**（131.4 s，`checks/P7-runtime.json`、`raw/logs/P7-runtime-suite-env-flutter-bat.stdout.txt`）。runtime 需要的 C3_ABORT_TRACE/DEBUG_STATE_PROOF/LOCK_BOOTSTRAP_*/R1_STACK_SUPPORT/C4_* 外部夹具由耐久 F: 归档重建（`checks/P7-runtime-fixtures.json`），不是新造通过条件。
- 签名成功不等于包含新 Dart：本轮用 kernel 与 baseline 不同 + 新标记串 + 资产逐字节对应三重对应关系证明，不依赖签名本身。

### P8 自有模拟器引擎页/启动/进程日志 —— DONE（引擎/资产/LSP 证据齐；工具结果见 P10）
- 自有 AVD `ds2r4`（API36 google_apis x86_64、4 GB guest、ndk_translation 运行 arm64 ELF、独占端口 5608、自有 AVD/ANDROID_USER_HOME）；会话中断后以不擦数据方式恢复，包/资产/pihome 均在（`checks/P8-boot.json`、`checks/P8-resume-boot.json`）。
- 每次点击前新 `uiautomator dump`；截图实际目视核对（引擎页显示 `引擎未就绪（先安装资产）`、pi 1.5.0/assetVersion 16/Node 26.4.0/arm64-v8a；安装后显示 `引擎运行中`）。期间出现系统 UI ANR（宿主被后台逻辑套件占满 CPU 导致），按 dump 点 Wait 并关闭系统错误弹窗后恢复；**该 ANR 记为环境事件，不归因产品**。
- 通过真实 UI 安装引擎资产 → marker `assetVersion=16, piVersion=1.5.0, npmVersion=11.19.0`；启动引擎 → `engine_active` 更新、lens 资产真实安装（v3，后续升级到 v4）、RPC 主入口 cmdline 实测为 `libnode.so …/pi-apk/dist/bundle/cli.js --approve --mode rpc`（不是 npx/npm 包装），子进程 env 含 `NODE_OPTIONS=980` 与受管 lens 路径（`checks/P8-engine.json`）。
- 后续复测（同一自有模拟器，数据保留）：引擎在 `cwd=/storage/.../project-ds2r4` 下实际启动多次，pi-lens 扩展真实加载；修复后引擎日志出现 **`LSP Active: typescript, ast-grep`** 并伴随真实 `typescript-language-server --stdio`、`tsserver.js`、`typingsInstaller.js` 子进程；README 中的受管 ast-grep 亦以 `LSP Active: ast-grep` 出现。RPC 主入口 cmdline 与 `NODE_OPTIONS=980` 不变。
- 设备观察（环境层，单列）：pi-lens 报 `Slow filesystem detected (median 1295µs/stat)` 并跳过部分后台扫描；随后某次 warm 会话出现 `LSP Failed: typescript, deno` —— 说明 tsserver 冷启动在 ndk_translation 下仍不稳定，已记入 OPEN-ITEMS，不作为产品红绿例。
- 失败终态实测（FACT，判定产品行为）：扩展加载失败时引擎 stderr 报 `Failed to load extension ... ParseError` 并 `退出：异常退出 code=1`，App 连续自愈 3 次后给出准确终态 `引擎异常（已自愈 3 次）…错误：pi 连续崩溃，已自动重试 3 次仍未恢复。请手动启动。`，`engine_active` 被清除；该终态与错误文案相符，未出现静默假运行。
- **UNKNOWN**：引擎 stderr 只落错误行，未取得 pi-lens 调试日志（尽管 engine_args 已设 `PI_LENS_DEBUG=1`）；工具层结果见 P10（部分）。

### P9 真实项目工作区链路 —— DONE（/cd 修复后设备实测通过；运行中激活夹具仍 OPEN）
- **FACT（设备实测）**：修复后的 APK 上，真实聊天输入框执行 `/cd /storage/emulated/0/Android/data/<pkg>/files/project-ds2r4` 成功：UI 回显 `正在进入工作区：…/project-ds2r4` 且无失败提示；`WorkspaceManager.seedSession` 真实写入项目会话目录并创建种子会话文件；`enterWorkspace` 走 RPC `switch_session` 成功后再持久化工作区。
- **FACT（证据）**：`files/pihome/sessions/--storage-emulated-0-Android-data-…-project-ds2r4--/` 存在 3 个会话文件（335 B 种子 + 33,472 B + 28,613 B，含 pi 真实 message/toolCall/toolResult 记录）；引擎日志出现 **6 次** `引擎启动（cwd=/storage/emulated/0/Android/data/<pkg>/files/project-ds2r4）`，即 `WorkspaceManager → EngineService.cwdOverride → 引擎 spawn` 链路真实生效；聊天页横幅显示 `…/files/project-ds2r4`。证据：`checks/P9-cd-result.json`、`checks/P9P10-final-state.json`、`checks/P10-session-tools.json`。
- **根因与最小修复（保留）**：`safe_paths.canonicalNoLinks` 把 App 进程命名空间的系统别名 `/data/user/0` 当作用户可控符号链接拒绝，导致 `WorkspaceManager.sessionsRoot()` 抛错、`/cd` 永远失败。修复仅对 App 自有目录引入 `canonicalizeOwnedPath` 先解析系统别名（`sessionsRoot` 与 session_manager 的会话导入路径），用户提供路径仍严格 `canonicalNoLinks + requireWithin`；逻辑测试 `safe_owned_paths_test` 全 PASS、analyze 零问题，修复已编译进 APK `a8c0a678…`（`patches/product/app__lib__workspace_paths.dart.patch` 等）。
- **仍 OPEN（未冒充关闭）**：原**未预激活**夹具（`DS2-R2/ds6/fixture/matrix-faux.ts`）本轮未运行，故「运行中激活后 loop 恢复 / settled / restored / fixture_final / 异常 finally 恢复」的完整旧缺口仍未关闭。**但恢复路径已取到真实样本（PARTIAL，FACT）**：在项目工作区会话里，夹具执行 11 个工具调用后做了 restore，`restored` 与 `fixture_final` 的 sha 相等（`8c5894…`），说明「恢复文件→哈希一致→终态记录」链路在真实引擎/工作区下可运行（`checks/P10-mark-late.json`）。该样本来自适配版夹具，明确不作为原缺口关闭证据。

### P10 13 工具矩阵 —— 12/13 GREEN（真实主入口/真实工作区；1 行前置条件阻塞，expected 未降）
- **FACT（设备，权威 pi session 记录）**：13 调用矩阵在真实项目工作区、真实 pi 主入口执行，phase0 的 13 个调用全部发出；**12 个工具拿到 GREEN（isError:false 且真实载荷）**：`ast_grep_search`（命中 `sample.ts:4:21 alpha(41)`）、`ast_grep_replace`×2（DRY-RUN 与 APPLIED 各 1 replacement）、`ast_grep_outline`（结构大纲）、`lsp_navigation`（definition，`resultCount=1` 真实位置，见下）、`lens_diagnostics`、`symbol_search`、`project_report`（phase0 先 isError 提示冷索引，phase1 重试 isError:false 返回 100% 覆盖率报告）、`module_report`、`read_symbol`、`read_enclosing`、`effective_config`、`pi_lens_activate_tools`。
- **FACT（LSP 根因+最小修复，设备验证）**：pi-lens `sessionstart.log` 记录 `auto-install verify: failed for .../.bin/tsc (kind=timeout)`（恰好 10 s），随后 `auto-install ensure typescript: start` 未完成 → LSP 永远 Inactive、`lsp_navigation` 无结果。根因是 `getToolVerificationTimeout` 对全平台硬用 `10 s`；**v4 资产**改为 `Android 下 Math.max(base, 120 s)`，其余平台/信任逻辑不变。修复后设备日志 `LSP Active: typescript, ast-grep`，真实 `typescript-language-server --stdio`/`tsserver.js` 子进程存在，lsp-only 探针返回 `ok:true,status:success,resultCount=1`（`checks/P10-lsp-fix.json`、`checks/P10-lsp-test.json`）。
- **FACT（1 行 UNMEASURED，不冒充绿；本轮已把阻塞原因查到底）**：`lens_diagnostic_mark` 需要 `lens_diagnostics` 返回真实 TS6133 identity。本轮先构建 mark 夹具（defer→refresh→suppress→refresh→restore→final），随后发现 identity 不出现的真正原因是**测试工作区文件版本错误**：设备上的 `tsconfig.json` 缺少 `noUnusedLocals`、`sample.initial.ts` 也不是封存 R2 夹具版本；已把封存版 `sample.initial.ts`（sha `d68fa688…`）与 `tsconfig.json`（sha `1228ecc4…`）推入项目工作区并 sha 回读一致（`checks/P10-project-fixtures.json`）。在此之前的一次干净触发（真实 composer 发消息）已跑到 11 个 tool_result / 10 次 diagnostics 重试、执行了 restore，并写出 `restored` 与 `fixture_final` 且二者 sha 相等（`checks/P10-mark-late.json`、`work/device/mark-late2-events.jsonl`）。修正文件后的触发尝试受 App 启动/dump 抖动与一次输入框文本损坏（“Rrun DS”）影响，未取得新成功样本；该行保持 UNMEASURED，expected 不变（`checks/P10-composer-glitch.json`）。
- 证据链：`checks/P10-matrix.json`（13 行逐行状态+运行说明）、`checks/P10-session-tools.json`（从设备拉取的 5 个 pi session JSONL 与真实 toolResult）、`checks/P10-lsp-fix.json`、`checks/P10-adapted.json`（fixture 事件流，fixture_final 已达成）、`raw/logs/`（完整操作日志）。

### P11 交付与封存 —— DONE（本目录）
- 本目录含：`REPORT.md`、`INPUTS.json`、`CHANGED_FILES.json`、`OPERATIONS.jsonl`（完整 argv/cwd/env/时间/退出码/日志路径）、`checks/`（全部机器检查 JSON）、`raw/`（上轮 archive、设备原始 dump/截图、原始日志、可复跑脚本）、`patches/`（product/test 窄补丁 + 资产后像 + after-images）、`artifacts/`（最终 APK、候选 lens 资产/manifest/mapping、源 v2 资产）、`OPEN-ITEMS.json`、`PLAN.md/LEDGER.tsv/FINDINGS.md`、`SHA256.json`（不自包含；对全部文件双读哈希）。
- 耐久归档完成后才考虑清 TEMP；本轮保留任务根供复核，清理项见 OPEN-ITEMS。

## 3. 失败与归因分开（FACT）

| 失败现象 | 直接错误 | 归因 |
|---|---|---|
| `/cd` 曾永远 `不允许符号链接：/data/user/0` | `ArgumentError` 来自 `canonicalNoLinks` | **产品缺陷（已修并设备实测通过）**：App 自有路径未先解析系统别名；修复后 `/cd` 成功、项目会话与 6 次 cwdOverride 引擎启动均有证据 |
| 夹具首次写入被截断 | 引擎 stderr `Failed to load extension ... ParseError`（char 15676） | **测试工具/写入方法**：分块 `printf` 方式损坏内容；改为单次 base64 后 sha 匹配，非产品缺陷 |
| `lsp_navigation` 曾 5 分钟以上无响应 | pi-lens `auto-install verify: failed for .../.bin/tsc (kind=timeout)`（10 s 预算）→ 未完成的 reinstall → `LSP Inactive` | **资产环境/平台性能缺陷（v4 资产最小修复并设备验证）**：`getToolVerificationTimeout` 在 Android 抬到 120 s 后 `LSP Active: typescript, ast-grep`、definition 返回真实位置；tsserver 冷启动在 ndk_translation 下仍可能失败（warm 会话出现 `LSP Failed: typescript, deno`），已单列 OPEN，不归因产品红绿 |
| 引擎启动/状态卡死 | UI `清理未完成：等待超时`，无 rpc 进程 | **环境/仿真器资源**（ndk 翻译 + 宿主 CPU 抢占）；未改判据 |
| 引擎连续异常退出 | 扩展解析失败时 `code=1`，自愈 3 次后终态文案准确 | **产品终态行为正确**（准确报错并停止自愈）；诱因是上述夹具写入错误 |
| 系统 UI ANR | `System UI isn't responding` | **环境/宿主负载**；按 dump 恢复 |
| Windows `Link.createSync` 失败 | OS errno 1314 | **平台权限**：主机无符号链接特权；Android 上同一代码实测创建成功（P8），主机该步 UNKNOWN |

## 4. 可复用教训（INFERENCE）

1. **判据与路径域必须同层**：安全校验函数不能把 OS 命名空间别名当成用户可控符号链接，否则 App 自有目录也被自己的安全门拒死；修复要“只对自有域解析别名”，用户域保持严格。
2. **“构建成功”≠“新代码进包”**：必须在构建前确认镜像已同步，并用 kernel/字符串标记+资产逐字节三元对应证明；本轮第一次重建就因为未重同步镜像而复用了旧 APK 哈希，已发现并纠正。
3. **ADB 长文本输入需回读校验**：`input text` 后必须 dump 出实际输入文本，再决定发送；不能假设整段路径一定完整。
4. **仿真器资源与产物证据分层**：宿主 CPU 抢占会制造系统 ANR 与 App 生命周期卡死；这些要作为环境层证据单列，不能写进产品红绿例。
5. **“无工具结果”不能靠事件文件凑**：本轮 P8 只以进程 cmdline/env/marker/真实链接为证据，明确不把短事件文件当工具结论。
6. **给设备写测试夹具要选对传输原语**：分块 `printf` 拼接 base64 会静默损坏大文本（本轮 parse error 即由此），单次 base64 `printf ... | base64 -d` 后必须 `sha256sum` 回读；此坑与 ADB stdin 二进制截断同源，优先小文件单命令 + 哈希校验。
7. **“启动按钮消失”先判断生命周期状态**：App 在 starting/stopping/异常自愈态会换成 `停止引擎/重置引擎资产` 等按钮；先用 dump 读卡片文案再决定动作，重启 App 进程可恢复干净状态，不应猜坐标点击。
8. **“校验超时”可能伪装成功能缺陷**：pi-lens 用固定 10 s 校验 `tsc --version`，在 ndk_translation 下超时即被判定“损坏”并触发未完成的 reinstall，最终表现为 LSP 工具永久挂起。排查必须区分配置/逻辑缺陷与**平台慢导致的超时误判**，修 timeout 而不是改功能语义，并保留“未测”而不硬凑绿。
9. **矩阵类验证要按前置条件分层**：LSP/identity 门控的工具需要“引擎已 warm + 诊断 identity 已产出”才可测；条件不满足时记录 UNMEASURED 与原因，比放宽 expected 或换夹具冒充更有价值。

## 5. 边界声明

- 未改共享 `F:/workspace/pi-mobile/pipocket`、未提交、未发布、未写共享 App；未派 worker；未使用真实供应商/付费/OAuth/用户凭证；未碰实体手机/平板；未重启共享 ADB；未覆盖封存输入；未删除归属不明目录/设备。
- 设备层结论只来自自有模拟器；实体平板归 DS6，正式包/恢复归 DS5/DS6。
- **FACT（边界，round 3）**：最后清理时共享 ADB 上出现一台实体手机 `02888C1205441540`（product=violin, model=25053RP5CC）。本轮所有设备命令均显式 `-s emulator-5608`，未对该实体机执行任何命令/输入/截图；仅按归属停止自有模拟器。
