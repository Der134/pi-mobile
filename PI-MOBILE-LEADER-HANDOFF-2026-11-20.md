# Pi Mobile — Agent Leader 完整接管报告

> **FACT（生成时间）**：2026-11-20 14:19 +0800。
>
> **FACT（用途）**：本报告按用户要求写入根目录的新文件，供下一位 Agent Leader 在零上下文会话中接手 Pi Mobile。
>
> **FACT（写入边界）**：本次只新增本报告，没有修改 `HANDOFF.md`、十文档、业务源码、既有补丁或验证证据。
>
> **FACT（阶段）**：已完成 Phase 1 只读接管简报；Phase 2 的业务代码修改尚未获得用户确认，当前 Gate 仍然有效。
>
> **FACT（格式）**：按根 `AGENTS.md` §5.7，实质陈述使用 FACT / INFERENCE / ASSUMPTION / UNKNOWN 分类；UNKNOWN 均附判定所需证据。

---

## 0. 下一位 Leader 首先要知道的事

- **FACT**：工作区根是 `F:\workspace\pi-mobile`，它本身是一个 git 仓库；实际 Flutter 代码位于 `F:\workspace\pi-mobile\pipocket`，后者是另一个独立 git 仓库。根仓库排除 `pipocket/`，不要把代码目录加入根仓库（`PROJECT.md:133-159`）。
- **FACT**：用户指定 `HANDOFF.md` 为优先阅读文档，但该文件当前是未跟踪的空白模板，不包含真实项目状态（`HANDOFF.md:1-52`）。本报告才是 2026-11-20 本次接管的实际快照。
- **FACT**：当前代码基线为 `pipocket/main@7182ed947b97aba909dd39858d0ac0455b53262f`，应用版本 `1.4.4+253`，内嵌 `pi 1.3.0 / assetVersion 12`（`pipocket/app/pubspec.yaml:19`；`pipocket/app/assets/engine/engine_manifest.json:1`）。
- **FACT**：当前 `main` 没有包含 DS2 交接中的 R9、R10、R12 三项产品修复；本轮已回源确认对应修复前代码结构仍存在，详见第 7 节。
- **FACT**：本轮实测 `dart analyze` 零问题，纯 Dart 逻辑测试 58/58 通过；完整 APK 构建、App 启动、runtime 测试和真实模型调用未在本轮执行。
- **INFERENCE（建议）**：下一位 Leader 先阅读本报告、根 `AGENTS.md`、`PROJECT.md`、`HANDOFF-2026-11-10-DS2.md`，再刷新两个仓库的 git 状态；不要先清理工作区或直接套用旧补丁。
- **FACT（Gate）**：用户最近一次要求只是“把完整报告写在新文件”，不是修复代码或创建分支的批准；开始 Phase 2 前仍需明确确认首个 Bug、排期和分支策略。

---

## 1. 团队角色与调度约定

**FACT**：用户要求团队角色名直接对应 `explorer`、`debugger`、`builder`、`reviewer`，Leader 使用这些精确名称调度，避免与 Agent YAML 的 `name` 不一致。

| 角色 `name` | 标记 | 职责 | 本轮状态 |
|---|---|---|---|
| `explorer` | FACT | 只读扫描架构、入口、依赖、git 历史、issue 和技术债，不写文件 | 已通过 `Explore` 类型完成一次只读调研，关键结论已经 Leader 回源复核 |
| `debugger` | INFERENCE | 每次负责一个 Bug：复现、根因、最小修复、红绿证据；可映射到通用 Agent 或全栈工程师类型 | 尚未派发 |
| `builder` | INFERENCE | 仅按批准方案实现新功能，不顺手重构；可映射到全栈工程师类型 | 尚未派发 |
| `reviewer` | INFERENCE | 独立审查 Diff、运行 analyze/测试/构建并核对真实证据；可映射到代码审查员类型，必要时配合测试工程师 | 尚未派发 |

**INFERENCE（写入边界建议）**：R10 与 R9 都修改 `engine_service.dart`，必须串行；R12 修改另一文件，但为避免共享测试夹具和发布证据交叉，首轮接管仍建议按 R10 → R9 → R12 串行，每项完成后立即由 `reviewer` 独立验收。

---

## 2. 文档地图与可信度

| 标记 | 路径 | 用途与当前状态 |
|---|---|---|
| FACT | `PI-MOBILE-LEADER-HANDOFF-2026-11-20.md` | 本报告；2026-11-20 接管快照 |
| FACT | `AGENTS.md` | 永久硬规则；每次任务必读，已有未提交修改，不得覆盖 |
| FACT | `PROJECT.md` | 项目定位、组件边界、技术栈和设备信息；部分“当前值”可能是历史口径，需与代码及本报告交叉核对 |
| FACT | `HANDOFF.md` | 用户指定优先阅读，但当前是未跟踪空白模板 |
| FACT | `HANDOFF-2026-11-10-DS2.md` | DS2 R8–R13 的实际交接，包含引擎停止、扩展弹窗、构建环境和设备证据；不是当前 `main` 已合入证明 |
| FACT | `TODO.md` | 开放项很多且含多层历史派发记录；不能把全部条目视为一个线性立即可执行队列 |
| FACT | `CHANGELOG.md` | 历史交付和复审记录；最新提交截止到 2026-11-07 的 DS2-R7 复审，后续 DS2 状态需看独立交接 |
| FACT | `MEMORY.md` / `DECISIONS.md` | 修改架构前按需阅读，尤其引擎、配置、工作区和 MCP 决策 |
| FACT | `TROUBLESHOOTING.md` / `LESSONS.md` / `FAILURES.md` | 构建、真机自动化和既往事故；遇到问题按需回源 |
| FACT | `pipocket/verification/release-gate-2026-11-04/README.md` | v1.4.4 正式签名 APK 的历史发布闸门证据 |
| FACT | `docs/pi-1.5-handoff/deepseek-workers/DS2-R9 … DS2-R13` | DS2 隔离修复、APK 和真机证据；均不能自动视为当前源码状态 |
| FACT | `docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd` | Pi Android 工具进程的项目临时目录入口 |

**INFERENCE（文档债）**：进入 Phase 2 后，应把真实进度持续写入 `HANDOFF.md`；但本次用户明确要求“不动原有文件”，所以本轮没有执行该更新。

---

## 3. Git 与工作区基线

### 3.1 根仓库

- **FACT**：当前分支为 `master`，HEAD 为 `69ec483749f2139a548b6e2de4df968ca04e81b9`，提交时间 `2026-11-04 14:19:43 +0800`，标题为 `docs: close reviewed v1.4.4 release gate with accepted risks`。
- **FACT**：本报告写入前，`git status --porcelain=v1` 共 2279 条：15 条 tracked-modified、2264 条 untracked；大量条目位于 `_scratch/`，另有 `docs/`、工具目录和交接文件。
- **FACT**：关键已有状态包括 `AGENTS.md`、`CHANGELOG.md`、`TODO.md` 为 tracked modified，`HANDOFF.md` 与 `HANDOFF-2026-11-10-DS2.md` 为 untracked。
- **FACT**：根仓库最近 15 条提交主要是 v1.3.x–v1.4.4 的文档、真机证据和发布闸门记录，并非 Flutter 业务源码提交。
- **INFERENCE**：这些改动可能包含用户或其他 worker 的未完成工作；任何 `git clean`、`git reset --hard`、批量恢复或按前缀删除都可能造成不可逆损失。

### 3.2 `pipocket/` 代码仓库

- **FACT**：当前分支为 `main`，HEAD 为 `7182ed947b97aba909dd39858d0ac0455b53262f`，提交时间 `2026-11-04 14:20:40 +0800`，标题为 `test: preserve final release emulator shutdown log`。
- **FACT**：本报告写入前及逻辑测试完成后，代码仓库共有 53 条 untracked，全部位于既有 `verification/`；tracked-modified 为 0，非 `verification/` 的状态条目为 0。
- **FACT**：本地分支还包括 `codex/ds2-acceptance` 和 `codex/linux-experiment`；`codex/ds2-acceptance` 在分支列表中显示为其他 worktree 使用状态。
- **FACT**：最近功能基线包括 `defc583`（冻结 runtime/import/Android release）、`94c8dcc`（v1.4.4 前缀尾空格修复）和 `48a59e8`（会话批量多选）；后续提交主要是 release 构建约束和证据。
- **INFERENCE（建议分支）**：获得用户批准后，可在 `pipocket/main` 新建 `fix/takeover-stabilization`，按 Bug 分别提交；本轮没有创建该分支，也没有创建任何提交。

---

## 4. 技术栈与版本

| 标记 | 项目 | 当前值与来源 |
|---|---|---|
| FACT | UI | Flutter 3.47.5 / Dart 3.13.4，本轮 `flutter --version` 实测 |
| FACT | Java | Java 22.0.2，本轮通过项目环境入口实测 |
| FACT | App | `1.4.4+253`（`pipocket/app/pubspec.yaml:19`） |
| FACT | 包名 | `com.pipocket.pipoc`（`pipocket/app/android/app/build.gradle.kts:28-41`） |
| FACT | Android | minSdk 24 / targetSdk 36；release 仅 ARM64（`pipocket/verification/release-gate-2026-11-04/README.md:20-24`） |
| FACT | Android 构建 | AGP 9.1.0、Kotlin 2.4.0、Gradle 9.3.1（`app/android/settings.gradle.kts:20-24`；`gradle-wrapper.properties:5`） |
| FACT | 引擎 | 内嵌 ARM64 Node + pi，通过本地子进程 JSONL RPC；当前资产为 assetVersion 12 / pi 1.3.0 |
| FACT | 状态管理 | StatefulWidget、ValueNotifier、GlobalKey、广播 Stream；未使用第三方状态框架（`app/lib/main.dart:48-161`） |
| FACT | 主题 | 22 套运行时主题，官方默认主题为 21 PiPoC；规格入口为 `app/lib/ui/theme_specs.dart`（`PROJECT.md:14-16,61,169-177`） |
| FACT | 真机目标 | Xiaomi Pad 7S Pro `25053RP5CC` 与 OPPO `PMA110`；当前仅平板在线，见第 6.5 节 |

---

## 5. 架构与核心数据流

### 5.1 启动和页面

- **FACT**：`main()` 初始化 Flutter、帧率统计和主题，然后恢复/校验工作区；旧工作区不可用时回退 App 专属目录并记录迁移提示（`pipocket/app/lib/main.dart:25-45`）。
- **FACT**：MaterialApp 使用 `rootNavigatorKey`，外层挂载 `ExtensionUiHost`，首页为 `Shell`（同文件 `:63-79`）。
- **FACT**：Shell 的四个主页面为 Engine、Sessions、Chat、Settings，使用 `IndexedStack` 保留页面状态；宽屏聊天和普通聊天共享 `GlobalKey`，避免旋转时丢失草稿和流式状态（同文件 `:92-100,148-161`）。

### 5.2 引擎和聊天

**FACT**：实际链路为：

```text
ChatPage / 其他 UI
  → EngineService
  → EngineProcessLauncher / Process.start
  → libnode.so + pi cli.js --mode rpc
  → stdin 写入 JSON 命令
  → stdout 逐行 JSONL 事件
  → events / sessionChanged
  → ChatReducer / ChatPage
```

- **FACT**：引擎启动参数、cwd、`PI_CODING_AGENT_DIR`、RPC 和进程归属集中在 `app/lib/engine_service.dart:630-737,787-797,1026-1030,1157-1189`；真实进程边界在 `app/lib/engine_runtime_deps.dart:51-57`。
- **FACT**：引擎资产落盘由 `app/lib/engine_setup.dart:46-84` 负责。
- **FACT**：Chat 订阅引擎事件和 `sessionChanged`，通过 `get_state/get_entries` 重建历史（`app/lib/chat_page.dart:265-281,451-503,616-640`）；纯状态归约在 `app/lib/chat_reducer.dart:229-276`。
- **FACT**：常驻 `--mode rpc` 与一次性 CLI 是两条刻意分开的执行通道，混用会污染帧解析（`PROJECT.md:82-110`）。

### 5.3 会话、设置和工作区

| 标记 | 组件 | 职责与约束 |
|---|---|---|
| FACT | `EngineService` | 唯一引擎进程管理者，负责生命周期、JSONL、RPC 关联、cwdOverride；不得绕过它自行 `Process.start` |
| FACT | `SessionManager` | 会话列表、切换、新建、重命名、删除、导出、分叉、克隆；mutation 串行化，切换后同步工作区（`session_manager.dart:49-145,442-483`） |
| FACT | `SettingsManager` / ConfigStore | 统一写 settings/auth/models/engine_args/mcp 配置（`settings_manager.dart:22-74,239-375`） |
| FACT | `WorkspaceManager` | SharedPreferences、SAF MethodChannel、App 专属目录和工作区路径（`workspace_manager.dart:47-60,82-120,229-282`） |
| FACT | `providers.dart` / `provider_card.dart` | 新增供应商只改前者，凭证 UI 在后者 |
| FACT | `local_commands.dart` | 本地 `/` 命令处理；普通本地命令不得发给模型，命中 pi 扩展/提示/技能命令时按现有例外处理 |
| FACT | `resource_catalog.dart` / `ui/resources_page.dart` | 资源清单与只读资源页 |

- **FACT**：工作区链路必须保持 `WorkspaceManager → EngineService.cwdOverride → SessionManager.enterWorkspace()`；GUI 与 `/cd` 共用 `enter(path)`，不得把 cwd 写死为 support path（`PROJECT.md:113-131`）。
- **FACT**：MCP exposure/toolExposure 是配置写入例外，不能走会整体替换条目的 `pi mcp` CLI；必须遵守根 `AGENTS.md` §5.1 的 D23 校验和读写规则。
- **FACT**：API Key 不得进入对话、日志或报告；诊断材料必须脱敏，禁止读取或导出 `auth.json` 的 secret 值。

---

## 6. 环境、构建与验证

### 6.1 工具路径与临时目录

**FACT**：根 `AGENTS.md` §5.8 要求 Pi Android 新工作通过以下入口设置进程级 `TEMP/TMP/TMPDIR=D:\PiAndroidTemp\temp` 和 `PI_ANDROID_WORKSPACE_ROOT=D:\PiAndroidTemp\workspaces`：

```text
F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd
```

| 标记 | 工具 | 路径 |
|---|---|---|
| FACT | Flutter | `F:\flutter-sdk\bin\flutter.bat` |
| FACT | Dart | `F:\flutter-sdk\bin\dart.bat`；统一测试脚本使用 `F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe` |
| FACT | Java | `C:\Program Files\Java\jdk-22`；本轮用无空格短路径 `C:\Progra~1\Java\jdk-22\bin\java.exe` 完成版本检查 |
| FACT | Android SDK / adb | `D:\Android\sdk`；`D:\Android\sdk\platform-tools\adb.exe` |
| FACT | Python | 旧 DS2 交接记录为 `F:\Program Files\Python314\python.exe` |
| FACT | Gradle 缓存 | 旧 DS2 交接记录为 `F:\Gradle` |
| FACT | release keystore | `F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`，禁删 |

**FACT（Git Bash 调用细节）**：本轮使用 `cmd.exe //d //c "…Use-ProjectTemp.cmd <实际命令>"`；双斜杠避免 MSYS 把 `/d`、`/c` 转换为路径。首轮单斜杠只打印 cmd 横幅，没有执行目标命令。

### 6.2 常用命令

在 `pipocket/app`：

```powershell
F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe analyze
F:\flutter-sdk\bin\flutter.bat run -d <serial>
$env:JAVA_HOME="C:\Program Files\Java\jdk-22"
F:\flutter-sdk\bin\flutter.bat build apk --release --target-platform=android-arm64
```

在 `pipocket`：

```powershell
powershell -File tools\run-logic-tests.ps1
python tools\run-runtime-tests.py
F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe run tools\check-engine-libs.dart
python tools\verify-release.py
```

**FACT**：最新历史发布闸门记录显示，Flutter 启动器因 Android Studio `.home` 路径失效退出后，正式包改用以下等价 Gradle 路线并成功构建（`release-gate-2026-11-04/README.md:7-11`）：

```powershell
gradlew.bat :app:assembleRelease -Ptarget-platform=android-arm64 --no-daemon
```

### 6.3 本轮实际验证结果

| 标记 | 检查 | 结果 |
|---|---|---|
| FACT | 根/代码仓库状态、分支和最近提交 | 已只读检查，结果见第 3 节 |
| FACT | `dart analyze` | `Analyzing app... No issues found!` |
| FACT | 纯 Dart 逻辑测试 | 58/58 通过，0 失败 |
| FACT | 测试后代码仓库状态复核 | 仍为 53 条既有 verification untracked；无 tracked 源码改动 |
| FACT | `flutter doctor -v` | 退出 1，原因是缺失 Android Studio `.home`，见第 6.4 节 |
| UNKNOWN | 完整 runtime 测试 | 本轮未运行；需要 `python tools/run-runtime-tests.py` 的实际退出码和逐项结果 |
| UNKNOWN | 当前 APK 构建 | 本轮未构建；需要成功构建日志、APK 哈希、ZIP/签名/ABI 校验 |
| UNKNOWN | 当前 App 启动 | 本轮未启动；需要实际 AVD/真机页面和进程证据 |
| UNKNOWN | 真实模型、计费和供应商错误 | 本轮未调用；需要用户另行授权及脱敏证据 |
| UNKNOWN | 当前源码的 R9/R10/R12 运行时复现 | 本轮只确认修复前代码结构；需要各项受控红例，不能把结构存在直接写成运行时故障已复现 |

### 6.4 逻辑测试入口的实际情况

- **FACT**：统一脚本 `tools/run-logic-tests.ps1:18-34` 的逻辑是排序遍历 `app/test/logic/*_test.dart`，逐个调用 `dart run`，最后按失败文件数退出。
- **FACT**：本轮直接运行该 ps1 时，PowerShell 以“文件未签名/执行策略”拒绝加载，测试尚未开始；没有修改系统或进程执行策略。
- **FACT**：随后由外层 Git Bash 循环逐文件调用同一个 Dart 可执行文件，每个子进程均经过 `Use-ProjectTemp.cmd`，最终输出 `LOGIC_RESULT passed=58 total=58 failed=0`。
- **INFERENCE**：该结果等价于脚本所定义的逐文件测试集合，但不能写成“PowerShell 统一脚本本身执行成功”。

本轮成功的命令骨架如下，实际执行时工作目录为 `F:\workspace\pi-mobile\pipocket`：

```bash
total=0; failed=0
for f in app/test/logic/*_test.dart; do
  total=$((total+1))
  output=$(cmd.exe //d //c "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe run $f" 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    failed=$((failed+1))
    printf 'FAIL %s\n%s\n' "$f" "$output"
  else
    printf 'PASS %s\n' "$f"
  fi
done
printf 'LOGIC_RESULT passed=%s total=%s failed=%s\n' "$((total-failed))" "$total" "$failed"
test "$failed" -eq 0
```

### 6.5 Flutter doctor 和设备

- **FACT**：`flutter doctor -v` 当前退出 1，缺失路径为 `C:\Users\12648\AppData\Local\Google\AndroidStudio2026.1.1\.home`。
- **FACT**：历史发布闸门记录过同一 `.home` 问题，并通过 Gradle 路线完成正式构建；本轮没有按 doctor 提示运行 `flutter clean`。
- **INFERENCE**：`.home` 问题不一定阻断显式设置 `JAVA_HOME` 的 Gradle 构建，但当前源码是否仍能成功构建必须由一次实际构建判定。
- **FACT**：本轮 `adb devices -l` 只返回平板 `02888C1205441540`，product/model 为 `violin/25053RP5CC`；手机 `3B1647011PA00000` 当时不在线。
- **FACT**：本轮仅查询设备列表，没有启动 App、发送按键、点按、安装、卸载或修改设备配置。

### 6.6 历史正式发布证据，不是本轮实跑

- **FACT**：2026-11-04 的 v1.4.4 发布闸门结论为 PASS，功能冻结 `defc583`、APK 构建 `721544d`、最终证据提交 `7182ed9`；冻结后 `app/lib`、`app/test` 无功能变化（`release-gate-2026-11-04/README.md:3-11`）。
- **FACT**：该正式 APK 为 `pipocket-v1.4.4-reviewed-arm64-release.apk`，78,463,858 B，SHA256 `ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7`，包/版本为 `com.pipocket.pipoc / 1.4.4 / 253`，非 debug、仅 arm64-v8a（同文件 `:13-26`）。
- **FACT**：历史验证覆盖 API 36 AVD 首装、资产安装、引擎进程、FGS、通知、停止、主要页面和 1.5 倍字体；沿用 analyze 零问题、logic 58/58、runtime 134/134（同文件 `:28-44`）。
- **FACT**：历史发布没有调用模型，没有覆盖真实平板正式包用户数据，也不证明全部真实 ARM64 OEM、数据迁移/回滚、实际 SAF 恶意输入、完整 TalkBack 或所有 OEM 后台行为（同文件 `:42-48`）。

### 6.7 构建交付硬规则

- **FACT**：构建必须前台运行；正式构建使用既定镜像目录，robocopy 与 flutter build 分开执行，构建前确认 release keystore 存在（根 `AGENTS.md` §5.2）。
- **FACT**：构建失败时旧 APK 可能仍在输出目录；必须看到明确成功输出，并在复制前比较 sha256，禁止生成“名字新、内容旧”的误标包。
- **FACT**：交付收尾必须复核 releases 产物 sha256、ZIP 完整性，以及构建镜像、归档和设备回拉 APK 的三方哈希。
- **FACT**：禁止在高度无界父级中使用 `CrossAxisAlignment.stretch`；UI 改动需要真机截图验页，不得仅凭 analyze 通过交付。

---

## 7. Bug、候选补丁与未闭环风险

### 7.1 P0 候选：R10 启动准备中停止

- **FACT（当前源码）**：`_stopInternal` 在 `_preparations.isNotEmpty` 时直接抛出“准备未完成”，异常分支保留 `EngineStatus.stopping`；没有等待 preparations settle（`pipocket/app/lib/engine_service.dart:1377-1399`）。
- **FACT（既有测试口径）**：当前 `app/test/runtime/engine_lifecycle_test.dart:253-264` 仍要求随后 `forceReset()`，不是 R10 修复后的自动收敛口径。
- **FACT（隔离交付）**：DS2-R10 的候选方案是在剩余预算内等待 `_preparations` settle，超预算仍如实报错；旧交接记录其隔离验证为 analyze 干净、runtime 71/71、平板原失败档位 9/9 干净（`HANDOFF-2026-11-10-DS2.md:78-79,91-93`）。
- **UNKNOWN**：当前 `main` 上本轮尚未重新复现“启动准备中停止卡死”；需要可控延迟 preparation 的红例和最终状态证据。
- **INFERENCE（优先级）**：该路径直接影响引擎生命周期且已有独立历史红绿证据，建议作为第一个 Phase 2 Bug。
- **INFERENCE（最小方向）**：先写当前 main 的红例，再参考 R10 语义做局部修改，不直接套用整个隔离树；验收至少包括 settle 后 stopped、超预算仍报错、进程/FGS/marker 全清理，并由 reviewer 独立重跑。

### 7.2 P0 候选：R9 停止/清理预算在排队中耗尽

- **FACT（当前源码）**：`stop()`、`restart()`、`forceReset()` 都在入队前创建 3 秒 deadline（`engine_service.dart:1254-1270,1287-1298,1312-1327`）。
- **FACT（当前源码）**：marker 和 FGS 停止仍调用 `_minBudget(deadline)`，该值是剩余预算与 1 秒的较小者，不是 R9 所述固定 marker 1 秒 / FGS 3 秒（同文件 `:1367-1378,1403-1405`）。
- **FACT（隔离交付）**：DS2-R9 把 deadline 移到 lane 内，并为 marker/FGS 设置独立固定预算；旧交接记录平板矩阵和真实 LSP 下 6 轮启停停止约 0.763–0.915 秒、后代和 FGS 全消失（`HANDOFF-2026-11-10-DS2.md:75-77,87-91`）。
- **UNKNOWN**：当前 main 的本轮 lane 排队红例、慢 marker/FGS 回执矩阵尚未运行；旧隔离结果不能证明当前 main 已修或当前故障已复现。
- **INFERENCE（最小方向）**：在 R10 完成后串行处理，分别验证“排队时间不计入实际清理预算”和“marker/FGS 不被剩余预算压缩”；必须保留超时与未知进程归属语义，不能通过吞错制造假 stopped。

### 7.3 P1 候选：R12 输入/编辑器弹窗 controller 生命周期

- **FACT（当前源码）**：`_input` 在 `showDialog` 外创建 `TextEditingController`，await 返回后立即 `dispose()`；没有 R12 所述 `_InputDialog` StatefulWidget 持有和释放 controller（`pipocket/app/lib/extension_ui_host.dart:116-143`）。
- **FACT（隔离交付）**：DS2-R12 将 controller 移交 StatefulWidget 的 `dispose()`，旧交接记录其修复了退场动画期间 “TextEditingController was used after being disposed” 红屏（`HANDOFF-2026-11-10-DS2.md:80-82`）。
- **FACT（历史边界）**：R13 用 debug 签名的 releaseprobe 验证过 release Dart 语义，但正式 release 签名包没有验证；debug-only 断言推断不能替代正式包证据（同文件 `:112-120`）。
- **UNKNOWN**：当前 main 的 debug 红例、四类弹窗、multiSelect/custom、timeout 取消和 editor 实际改写文本尚未在本轮复跑。
- **INFERENCE（最小方向）**：先复现 controller 生命周期，再局部调整所有权；验收包含 input/select/confirm/editor、multiSelect 混合输入、timeout 取消、debug 与 release 语义。

### 7.4 其他直接相关开放项

| 标记 | 项目 | 当前结论与判定所需证据 |
|---|---|---|
| UNKNOWN | 原始两次“清理超时” | DS2 旧交接明确说直接根因仍未复现；R9/R10 只关闭已证实的时序缺陷，需要原始 UI 文案对应的真实交错和设备日志 |
| UNKNOWN | 正式 release 与覆盖升级/回滚 | 合并补丁后的正式签名 APK、双机覆盖升级/回滚、数据迁移未验证；需要同一 APK、前后设置/会话/凭证/资产和三方哈希 |
| UNKNOWN | 手机端 | DS2 的六扩展、弹窗、引擎停止证据主要来自平板；本轮手机不在线，需要手机实际连接和对应测试矩阵 |
| UNKNOWN | 弹窗 timeout/custom | `_arm(timeoutMs)` / route 取消、multiSelect `; custom answer`、editor 实际改写仍缺证据 |
| UNKNOWN | AVD 停止异常 | 旧交接记录 AVD 曾出现 stop 60 秒未收敛但平板未复现；需要可重复 AVD 图像、进程树和 cleanupError/LEADTRACE |
| UNKNOWN | compact stall | 多轮未复现，原始触发条件未定位；需要带诊断帧的大上下文会话、请求/生命周期/最终 response 和上下文变化，真实计费实验另需批准 |
| FACT | ISSUE-091 文档漂移 | issue 文档仍写“未修”，但当前代码已有 prompt 失败响应、`message_end` error 和 error 帧落盘及契约测试（`engine_service.dart:934-947,1091-1114,1182-1189`；`diag_failure_frames_test.dart:49-90`）；真实 provider 失败的设备导出证据仍 UNKNOWN |
| FACT | Pi 1.5 集成状态 | 当前 main 仍是 pi 1.3.0 / assetVersion 12；`docs/pi-1.5-handoff/` 中的资产、补丁、复审和开放门不能自动视为 main 状态 |
| UNKNOWN | 新功能优先级 | 用户原始模板未填具体功能 1/2；是否以 pi 1.5、六扩展/schema 消费链或二期文档导入预览为 Phase 3 目标，需要用户拍板 |

---

## 8. 推荐的 Phase 2 / Phase 3 执行队列

### Phase 2：止血与修复

1. **INFERENCE（R10，P0）**：获得批准后创建修复分支；debugger 写当前 main 红例并最小修复，reviewer 审查 Diff、analyze、runtime 和受控清理证据。
2. **INFERENCE（R9，P0）**：在 R10 后串行处理同一文件；重点验证 lane 延迟、真实 LSP 后代、慢 marker/FGS 和停止失败真实性。
3. **INFERENCE（R12，P1）**：处理弹窗 controller 所有权，完成 debug 红绿与完整弹窗矩阵，再验证 release 语义。
4. **INFERENCE（集成发布门，P1）**：三项修复独立接收后，构建同一正式签名 APK，执行发布校验器和平板/手机覆盖升级、回滚与数据保持验证。
5. **INFERENCE（文档持久化）**：Phase 2 开始后持续更新 `HANDOFF.md`，记录实际修复、验证证据、剩余 UNKNOWN 和下一步；本次因用户要求不碰原文件而未更新。

### Phase 3：持续开发

- **INFERENCE**：先与用户确认功能目标，再按“简短方案对齐 → 小步实现 → reviewer 回归 → 更新文档”执行。
- **INFERENCE**：pi 1.5 应作为独立集成方案评审，不应把 DS1–DS6、资产14/16、schema 和六扩展的旧补丁一次性叠加到稳定 main。
- **INFERENCE**：compact stall 不属于确定功能开发项；没有新证据前保持 UNKNOWN，真实付费实验必须先报预算并获得批准。

**INFERENCE（建议分支与提交边界）**：可使用 `fix/takeover-stabilization`，R10/R9/R12 分别形成可审查的小提交；是否提交、何时提交和是否推送均需用户明确授权，当前未创建分支或提交。

---

## 9. 真机、数据与安全硬规则

- **FACT**：共享设备脚本第一步必须断言 `mCurrentFocus` 含目标包名；前台不是目标 App 时立即零输入退出，不抢屏、不唤醒、不点按。
- **FACT**：禁止用系统返回键 `input keyevent 4` 做页间导航；设置页/子页可能直接退出 App，使用应用内导航或 force-stop 后重新拉起。
- **FACT**：每次点击前重新 dump UI，坐标从最新语义树获取；每个阶段断言前台包名和截图尺寸。
- **FACT**：聊天 composer 是 `android.widget.EditText`，按 text/content-desc 找不到时按 class/hint 定位；`input text` 空格写 `%s`，绝不用 `%2F` 代替 `/`。
- **FACT**：主题开关先读 clickable/selected，再操作并复读；截图后使用已知画布像素验证主题。
- **FACT**：测试新增用户可见配置必须使用 `probe-` 前缀，并在同一轮删除、复读空态；测试残留造成用户可见告警按 P0 处理。
- **FACT**：多设备时所有 adb/flutter 命令必须显式 `-s <serial>` / `-d <serial>`。
- **FACT**：禁止打印、导出或复制 `auth.json`、API Key、Bearer token；真实模型调用可能计费，必须另行授权。
- **FACT**：覆盖安装可能遗留 `engine_active`；正确收尾是先停止引擎，再 force-stop/重启，并复读无 pi、无 FGS、无 marker。
- **FACT**：测试包与正式包签名不可混淆；debug 签名的 releaseprobe 只能验证部分 release Dart 语义，不能冒充正式发布包。
- **FACT**：禁删 release keystore、既有 Gradle/SDK 目录和其他 worker 的隔离工作区；D 盘临时目录只能按已确认归属的绝对路径清理，不按前缀批删。

---

## 10. 下一位 Leader 的建议执行清单

1. **INFERENCE**：阅读本报告、根 `AGENTS.md`、`PROJECT.md`、`HANDOFF-2026-11-10-DS2.md`；需要改引擎时再读 `MEMORY.md` 架构约定和相关 DECISIONS。
2. **INFERENCE**：重新运行 `git status --short --branch`、`git branch --list`、`git log -n 15 --oneline`，并对 `pipocket/` 重复；不要把本报告的计数当成下一时刻仍然不变的实况。
3. **INFERENCE**：向用户确认首个 Bug、建议分支和是否允许构建/设备操作；未确认前保持只读。
4. **INFERENCE**：R10/R9/R12 均先要求 debugger 提供“当前 main 根因 + 复现 + 最小方案”，不要直接 `git apply` 旧补丁。
5. **INFERENCE**：每项修复后立即派 reviewer 独立检查 Diff 和实际命令输出；没有结果不写“已修复”或 PASS。
6. **INFERENCE**：所有 Android/Flutter 新工具进程使用 `Use-ProjectTemp.cmd`，构建保持前台；新任务在 D 盘创建唯一隔离目录。
7. **INFERENCE**：设备操作前重新检查连接、前台包名和用户授权；当前报告中的“仅平板在线”只是 2026-11-20 本轮检查时的快照。
8. **INFERENCE**：Phase 2 开始后更新 `HANDOFF.md`，但保留其他 worker 的文档与证据，不覆盖未提交改动。

---

## 11. 仍需用户拍板的问题

- **UNKNOWN**：是否按 R10 → R9 → R12 的顺序进入 Phase 2；需要用户明确回复确认或指定其他首个 Bug。
- **UNKNOWN**：是否在 `pipocket/main` 新建 `fix/takeover-stabilization`；需要用户批准分支策略。
- **UNKNOWN**：首轮交付目标是 v1.4.x 稳定热修，还是直接进入 pi 1.5 集成候选；两条路线的资产、回归范围和发布风险不同，需要用户选择。
- **UNKNOWN**：是否允许在平板安装测试包，以及手机何时可用于双机矩阵；需要设备可用性和安装授权。
- **UNKNOWN**：Phase 3 的具体功能需求；用户原始模板未填写，需要功能名称、验收标准和优先级。
- **UNKNOWN**：是否允许任何真实模型/付费压缩实验；需要单独预算与授权，不能从本接管任务自动推导。

---

## 12. 本轮复盘与可复用经验

- **FACT**：根工作区和代码工作区是两层 git 仓库，只检查根仓库会漏掉真正的代码基线；本轮分别检查并确认代码 tracked clean。
- **FACT**：文档中的“当前值”可能滞后，例如旧 PROJECT 仍出现 56/56 历史测试口径，而当前代码和本轮实测均为 58/58；结论可以转引，证据必须回源。
- **FACT**：PowerShell 脚本未能加载不等于测试失败；本轮区分了“执行策略阻断”“shell 引号错误”和“实际测试结果”，最终用同一测试文件集合获得 58/58。
- **FACT**：嵌套 `cmd → bash -c` 的引号封装两次失败，测试没有开始；把循环留在外层 Git Bash、让每个 Dart 子进程分别经过项目入口后成功。
- **FACT**：`flutter doctor` 的 `.home` 失败不是首次出现，历史发布已经用 Gradle 路线成功构建；不能仅凭 doctor 失败断言项目不可构建，也不能仅凭历史成功断言当前构建通过。
- **INFERENCE**：以上问题不需要在本轮新增永久 AGENTS 规则；现有临时目录、证据、构建和真机规则已覆盖主要风险，后续可将成功测试入口和命令封装注意事项写入 HANDOFF/TROUBLESHOOTING，但本次遵守“不修改原有文件”未执行。

---

## 附录 A：高价值证据索引

| 标记 | 主题 | 路径 |
|---|---|---|
| FACT | 本报告 | `PI-MOBILE-LEADER-HANDOFF-2026-11-20.md` |
| FACT | DS2 总体交接 | `HANDOFF-2026-11-10-DS2.md` |
| FACT | R9 停止预算 | `docs/pi-1.5-handoff/deepseek-workers/DS2-R9/` |
| FACT | R10 准备未完成 | `docs/pi-1.5-handoff/deepseek-workers/DS2-R10/` |
| FACT | 六扩展加载 | `docs/pi-1.5-handoff/deepseek-workers/DS2-R11/` |
| FACT | R12 弹窗 controller | `docs/pi-1.5-handoff/deepseek-workers/DS2-R12/` |
| FACT | R13 release 语义与弹窗矩阵 | `docs/pi-1.5-handoff/deepseek-workers/DS2-R13/` |
| FACT | 当前正式发布闸门 | `pipocket/verification/release-gate-2026-11-04/README.md` |
| FACT | 发布风险 | `pipocket/releases/REVIEW-RISKS-v1.4.4.md` |
| FACT | 项目临时环境入口 | `docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd` |
| FACT | Pi 1.5 资产16开放项 | `docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/OPEN-ITEMS.json` |
| FACT | 逻辑测试定义 | `pipocket/tools/run-logic-tests.ps1:1-36` |
| FACT | release 校验器 | `pipocket/tools/verify-release.py:31-148` |

## 附录 B：本轮明确没有做的事

- **FACT**：没有修改任何业务源码、已有文档、已有补丁或既有证据文件。
- **FACT**：没有创建 git 分支、提交、推送、reset、restore、clean 或覆盖任何未提交改动。
- **FACT**：没有套用 R9/R10/R12 补丁，也没有把隔离副本声明为当前 main。
- **FACT**：没有构建 APK/AAB，没有安装、卸载或回滚任何应用。
- **FACT**：没有启动 App、操作 UI、发送系统按键或改变设备设置。
- **FACT**：没有运行完整 runtime 测试，没有调用真实模型，没有产生模型费用。
- **FACT**：没有读取、打印或导出任何 API Key 或 `auth.json` secret。
- **FACT**：没有运行 `flutter clean`，没有删除临时目录或其他 worker 的工作区。

---

**FACT（交接结论）**：当前 main 的静态分析和 58 个纯逻辑测试文件均通过，但 R9/R10/R12 仍未合入，完整构建、设备运行时、正式发布升级/回滚和手机矩阵仍缺当前证据。下一位 Leader 应从用户确认的 Phase 2 首个 Bug 开始，而不是从清理工作区或叠加旧补丁开始。
