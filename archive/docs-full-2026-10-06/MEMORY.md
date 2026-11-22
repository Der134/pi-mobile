# MEMORY.md

> **本文件 = 长期稳定知识**：跨会话必须记住的约定、事实与踩坑；「需要时」读。
> 分工：必须遵守的规则 → [AGENTS.md](AGENTS.md)；项目是什么 → [PROJECT.md](PROJECT.md)；
> 怎么排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；做过哪些修改 → [CHANGELOG.md](CHANGELOG.md)。
> 历史来源：`.workbuddy/memory/MEMORY.md`（**已降级为历史副本**，冲突时以本文件为准）。
> 规范原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。

---

## 1. 项目定位（一屏事实）

- PiPocket = 安卓平板/手机上的 pi coding agent 图形客户端，**B1 纯本机**
  （内嵌 Node 26.4.0 + pi 0.87.1，不需要电脑/Termux）；双风格双 App：
  **PiPoC**（`com.pipocket.pipoc`，暖白）/ **PiPoG**（`com.pipocket.pipog`，深色），数据各自独立。
- 代码仓库 `F:\workspace\pi-mobile\pipocket`（**git 在 `pipocket/` 下，不在工作区根**）。
- 当前交付 **v1.1.10 / 122**（phase-86，2026-09-29）；minSdk 24 / targetSdk 36；引擎资产 **assetVersion 6**。
- 真机：平板 Xiaomi Pad 7S Pro（`25053RP5CC`，serial `02888C1205441540`）；
  手机 OPPO PMA110（serial `3B1647011PA00000`）——**两机同接时所有 adb/flutter 命令必须带 `-s/-d`**。

（来源：`pipocket/README.md:3-12`、`:21`、`pipocket/app/pubspec.yaml:19`、`pipocket/docs/acceptance.md:3-4`）

> 已更正（2026-10-06）：原记录「内嵌 pi **0.85.1**」→ 现「**0.87.1**」（依据：phase-56 引擎资产升级
> 0.85.1→0.87.1，commit `4cbd072`；`pipocket/docs/progress.md:25`；当前 assetVersion=6）。
> 已更正（2026-10-06）：原记录仓库路径「`F:\workspace\pi mobile glm53flash\pipocket`」
> → 现「`F:\workspace\pi-mobile\pipocket`」（依据：实际文件系统；T1 S1）。
> 已更正（2026-10-06）：原记录「包名 `com.pipocket.pipocket`，versionName 1.0.0」
> → 现「双 flavor 双包名 `com.pipocket.pipoc` / `com.pipocket.pipog`，v1.1.10 (122)」
> （依据：T1 A-03；`pipocket/README.md:8-9`、`pipocket/docs/acceptance.md:99`）。

## 2. 用户协作习惯

- 中文；**提示词要短**，偏好「先定规格、再动手」——每条 issue 开工前先写全
  `pipocket/issues/ISSUE-00N.md`（【做什么】【验收标准 checkbox】【被什么阻塞】）。
- **多给判断题少给填空题**；不喜欢空转，让做的事直接做、做完给结论。
- 坏消息要在动手前说；做不到要给可选方案。
- **拒绝接收用户 API key**（敏感凭证不进对话/日志/记忆）——用假 key 本地复现通常就够定位。
- 文档整理力度（2026-10-06 拍板）：十文档落工作区根；旧文档归档到 `archive/`；
  `pipocket/` 零改动；`_scratch/` 只增不删。

（来源：`.workbuddy/memory/MEMORY.md:24-28`、`_scratch/standards-reorg/00-SPEC.md:5`）

## 3. 架构约定（改代码前必读）

> 节名逐字固定：根 [AGENTS.md](AGENTS.md) §0 第 1 条直接引用「`MEMORY.md` 的『架构约定（改代码前必读）』节」。

- `EngineService`：只管进程生命周期 + JSONL 帧拆装 + RPC 关联。**别绕过它自己 `Process.start`**。
- `SessionManager`：会话列表/切换/新建/重命名/删除/导出/分叉/克隆 + `enterWorkspace()`。
- `SettingsManager`：`settings.json` / `auth.json` / `models.json` + `engine_args.json`。**配置写入必须走它**。
- `WorkspaceManager`：工作区持久化 + 路径计算 + 权限桥，**刻意不 import EngineService 以免循环依赖**。
- `providers.dart`：供应商目录（**新增供应商只改这里**）；`provider_card.dart`：凭证录入 UI。
- 前台 Service：`EngineForegroundService`（specialUse），引擎启动成功后经 MethodChannel 拉起。
- **两条执行通道刻意分开**：① 常驻 `--mode rpc`（JSONL）② 一次性 CLI（`runCli`/`piVersion`，
  纯文本、跑完即退）。混用会污染帧解析。
- **工作区链路**（ISSUE-029）：`WorkspaceManager` → `EngineService.cwdOverride`
  → `SessionManager.enterWorkspace()`。**别再把 cwd 写死成 `support.path`**；
  两条入口（GUI 按钮 / `/cd`）**必须共用同一个 `enter(path)`**。
- **聊天框本地命令**（`local_commands.dart`）：`/cd /pwd /ws /help`。
  **`/` 开头的输入永不发给模型**（未命中也不发）；行首加空格 = 当普通文本发。
  回显存 `_notices`，**渲染时与 `_msgs` 拼接**（`_items`）——别塞进 `_msgs`。
- 聊天页渲染是**帧驱动**（ISSUE-025）：`_Blk.reveal` 记已显示字符数（-1=全显），
  `Ticker._onTick` 每帧揭示 + `_followScroll()` 每帧走 28%。**别改回事件里 setState + jumpTo**。

（来源：`.workbuddy/memory/MEMORY.md:30-48`；组件表见 [PROJECT.md](PROJECT.md) §3）

## 4. 外部事实依据（已核实，别凭记忆改）

- 供应商与凭证：pi.dev/docs/latest/providers —— `auth.json` `{type:'api_key',key,env?}`，权限 0600。
- baseUrl/自定义端点：pi.dev/docs/latest/models —— `models.json` `providers.<id>.baseUrl`。
- `settings.json` 全量键：pi.dev/docs/latest/settings。RPC 命令：pi.dev/docs/latest/rpc。
- **RPC 共 33 个命令**（`chunk-JVUZSMYM.js` 的 switch），**没有任何 attach / 设 cwd 的命令**。
- **pi 没有「工作区」抽象**，等价物是**工作目录 cwd**；sessions 按 cwd 分组存储。
- **pi 本身没有 `/cd`**（内置斜杠命令 23 个）——聊天框里的 `/cd` 是 **App 自己的本地命令**
  （`local_commands.dart`），两者别混（易误读项，T1 之外我登记为 C9）。
- **`switch_session` 会采用目标 session 文件的 `header.cwd`** 并重建 runtime，**实测通过**
  （`_scratch/probe-cd-switch.mjs`）；对比 `new_session` **改不了** cwd。
- 路径规则：`getDefaultSessionDirPath(cwd) = <agentDir>/sessions/--<cwd 去开头 /、把 / : \ 换成 ->--`；
  `CURRENT_SESSION_VERSION=3`。
- **文件进对话**（ISSUE-026/028）：`@file` 在 RPC 模式被**显式拒绝**；三条可用通道 = 图片
  `prompt.images` base64 ／文本内联进 `prompt.message` ／大文件走 `bash cat`。**PDF/Office pi 无解析器**。
- `pi install <source>` **来源必须带前缀**（`npm:` / `git:` / `https://` / `ssh://` / `./`）；
  **pi 参数错误时退出码仍是 0** → 判成败看输出文本不是 exitCode。
- `--mode rpc` 属非交互模式 → `defaultProjectTrust=ask` 实际是**忽略项目级资源**（`ask` ≡ `never`，
  不弹框）；只有 `always` 才加载 `.pi/settings.json` 与项目扩展，要信任需 `--approve`。
- 实测差异清单见 `pipocket/docs/rpc-probe.md`（其顶部版本号 0.85.1 属**时点记录**，见下方更正）。

（来源：`.workbuddy/memory/MEMORY.md:50-75`）

> 已更正（2026-10-06）：`pipocket/docs/PRD.md:3`、`:231` 与 `pipocket/docs/rpc-probe.md:3` 记
> 「pi 0.85.1 + Node v24.21.0」——这是 **2026-09-20 闸门实测的时点事实**（当时确为 0.85.1），
> **不是当前值**；当前内嵌为 **pi 0.87.1 + Node 26.4.0**（assetVersion 6）。
> 引用这些文档的版本号时必须标注时点（依据：T1 A-08；`pipocket/app/assets/engine/engine_manifest.json:1`）。

## 5. 构建流程（可复用）

1. **静态分析**：`F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe analyze`
   （flutter CLI 需 git，dart 不需要）；**零问题**是提交门槛。
2. **robocopy 同步到镜像** `F:\workspace\pipocket-rel-build\app`
   （排除 `build/ .dart_tool/ .gradle*/ key.properties local.properties`）→ **前台** build；
   `robocopy` 与 `flutter build` **必须分成两条命令**（合一条会 `2m1s` 静默死掉）。
3. **构建前确认镜像根有 keystore**：`F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`
   （缺了 `validateSigningRelease` 失败，白跑 6 分钟）。
4. **v2 起必须带 flavor**：`flutter build apk --release --flavor pipoc|pipog --target-platform=android-arm64`；
   且**必须先钉 `JAVA_HOME=C:\Program Files\Java\jdk-22`**（PATH 上的 JDK 27 会打断 Gradle `jlink`，
   两个 flavor 都构建失败）。
5. **同签名 `adb install -r` 保留数据**（签名 SHA-256 恒为 `450abf95…10b556`）；
   **重打后必须覆盖 `releases/`**（否则交付物落后于代码）。
6. **版本号三处必须同步**：`pubspec.yaml` 的 `x.y.z` 与 `+N`、`app_version.dart` 的 `kAppVersion` 与
   `kAppVersionCode`（`main.dart` 引用 `kAppVersion`）。**当前三处一致 = v1.1.10 / 122，无漂移（已核对）**。
7. **真机验证靠截图**（设备端 `screencap -p` 再 pull），uiautomator 只辅助取坐标。

（来源：`.workbuddy/memory/MEMORY.md:77-97`、`pipocket/README.md:114-124`、`:45`；T1 A-04）

> **keystore 有两个位置，不是两份 keystore（T1 A-18）**：① **权威/交付位置** =
> `pipocket/releases/pipocket-release.keystore`（**禁删**，丢失无法覆盖升级）；
> ② **镜像构建位置** = `F:\workspace\pipocket-rel-build\releases\…`——因为 `key.properties` 的
> `storeFile` 相对 `android/` 解析，副本构建必须把 keystore 放到**副本根**的 `releases/` 下
> （来源：`pipocket/README.md:130`、`pipocket/releases/VERSIONS-v1.1.10.md:89-90`）。

## 6. 验证陷阱（已踩过，别再踩）

- **`adb shell input text` 会把英文当拼音合成成中文**（`npm:@zzz` → 「你配吗: @啸啸喷」）→ 绕过：
  **逐词 `input text` + `input keyevent 62`（空格提交候选）**；数字/英文候选通常首选就是原文。
- **`keyevent 4`（BACK）不能用来收软键盘**——根页面无 dialog 时会把 App 整体退出，
  **且会杀掉 `pi` 子进程**（ISSUE-027）。收键盘点输入框以外区域。
- **点按坐标一律从 uiautomator 取，不要目测截图**（截图是缩放后的 720 宽）；
  **每次点击前必须重新 dump**（设备会旋转/进自由窗口，坐标空间随时变）。
- **uiautomator 对部分 Flutter Text（小字号/行内）不给 `content-desc`** → **截图才是可靠 oracle**。
- **平板锁屏/唤醒竞态会截到全黑图**（桌面正常、App 黑）→ 先 HOME→重进 App 再截，别急着判渲染 bug。
- **`adb exec-out screencap` 经 PowerShell `>` 会转 UTF-16 损坏 PNG**
  → 设备端 `screencap -p /sdcard/x.png` 再 pull。
- **`flutter test` 在本机起不来**（`Unable to connect to flutter_tester process`）→ 需要断言的逻辑抽成
  **无 flutter 依赖**的纯 dart 文件，走 `pipocket/tools/run-logic-tests.ps1`。
- **引擎子进程名是 `pi` 不是 `node`** → `ps | grep node` 抓不到 ≠ 引擎没起来；
  正确判据 `ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '`，**PPID 应等于 App 主进程 PID**。
- **release 包 `run-as` 不可用**（not debuggable）→ 设备端私有目录只能靠 UI 观察。
- **MethodChannel 取来的路径必须显式判空**：`nativeLibraryDir` 返回空串会拼成 `/libnode.so`，
  报 `OS Error: Read-only file system, errno = 30`——错跟病因毫无关系。
- **桥接功能的失败原因必须透出到 UI**（`piVersion()` 原实现失败返回 null → UI 只显示「探测中…」）。
- **现象为真 ≠ 归因成立**：判据本身也可能是错的（ISSUE-075/076 教训；[AGENTS.md](AGENTS.md) §5.3）。
- **否定判定必须交叉验证**（本次整理实战教训）：判断「某文件不存在」时，**不要**用会被截断的复合 glob
  下结论——工具会明确提示「Showing 100 of N paths」，**截断 ≠ 不存在**；必须换窄路径 glob / grep / 直接 read 复核。
- `pm clear <pkg>` 可模拟全新安装（会连凭证一起清掉）。

（来源：`.workbuddy/memory/MEMORY.md:99-128`）

## 7. 环境事实与工具链

- Flutter SDK：`F:\flutter-sdk`（Dart 3.13.4）；adb：`C:\Users\12648\AppData\Local\Android\Sdk\platform-tools\adb.exe`。
- `JAVA_HOME=C:\Program Files\Java\jdk-22`；`GRADLE_USER_HOME=F:\workspace\.gradle-home-b`。
- 构建镜像：`F:\workspace\pipocket-rel-build\app`（**构建前确认镜像根有 keystore**，见 §5）。
- **工作区根目录归属（2026-10-06 结构整理后）**：
  - **原地保留**：`.pi/pi-agent-ide/`（pi-agent-ide 配置）、`.workbuddy/memory/`（WorkBuddy 工具记忆，
    已降级为历史副本）、`.zcodeignore`（ZCode 搜索忽略规则，工具配置）。
  - **已归位（批次 B2，用户拍板「移入 `archive/`，不删」）**：`archify-out/` → `docs/architecture/`
    （4 文件 / 1,648,523 B）、`.qoder-credits/` → `.tools/qoder-credits/`（17 文件 / 2,307,592 B）、
    `ui-out.txt` → `archive/ui-out-2026-09-20.txt`（6,578 B）、
    孤儿 `node_modules/` → `archive/node_modules-orphan-2026-10-06/`（1 文件 / 62 B）；
    旧位置 `Test-Path` 全部 False，映射见 [archive/README.md](archive/README.md) A5/A6。
  - **口径**：`standards.txt` 只规定十文档布局，不规定代码/证据/工具目录——根结构是按它的
    「按未来怎么被使用来分类」原则推广而来（详见 [PROJECT.md](PROJECT.md) §4）。
- **禁删清单**（与 `pipocket/ondevice-android/AGENTS.md` 的 Termux 侧清单**同构互补**，非冲突，T1 A-19）：
  - 仓库侧 2 项：`pipocket/releases/pipocket-release.keystore`、`F:\workspace\.gradle-home-b`。
  - Termux 侧 4 项：`~/.gradle`、`~/android-sdk`、`~/bin`、`~/.android/debug.keystore`。
- 无 shell 时的只读证据：`pipocket/.git/logs/HEAD`（reflog）可读 commit 历史。

（来源：`.workbuddy/memory/MEMORY.md:78-97`、`项目记忆.md:44`、[AGENTS.md](AGENTS.md) §5.6、Lead 2026-10-06 实测）

> 已更正（2026-10-06）：原记录「Bash 工具 coreutils 缺失（`dirname/ls/cat/wc/grep/tail/sleep` 全
> command not found）／PowerShell 工具**不回传 stdout**」→ 现「本 harness 的 `bash` / `pwsh` 工具
> 本身可用且正常回传 stdout」（依据：2026-10-06 本次会话实测；原记录属旧 WorkBuddy 工具环境，
> 保留于 `.workbuddy/memory/MEMORY.md:124-127` 作历史）。
> ⚠️ **「shell 不可用」有两种成因，别混（T1 A-24(4)）**：
> ① **旧环境 = coreutils 缺失**（命令找不到，属工具环境缺陷）；
> ② **本会话 = 渐进披露未解锁**（调用报 `ctx.shell.execute is not a function`，**阶段 3 才解锁 shell**，
> 属机制而非缺陷）。两者现象相似、成因完全不同——不要据此写「环境坏了」。

## 8. 文档维护纪律

- **单一权威源**：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 过程明细，
  `pipocket/docs/acceptance.md` 只记验收结论），**禁止**在多处并行维护同一份进度
  （历史上双源漂移，见 [LESSONS.md](LESSONS.md)）。
- 写文档**不虚构** commit/issue/行号；每条事实带 `（来源：…）`。
- 过时记录改写格式：`> 已更正（2026-10-06）：原记录「…」→ 现「…」（依据：…）`。
- 引用规范原文一律用归档路径 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)
  （工作区根**没有** `standards.txt`，T1 A-17）。
- 踩坑生命周期：一次性 → [CHANGELOG.md](CHANGELOG.md)；可复现 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
  → [LESSONS.md](LESSONS.md) → 会再发生则升级 [AGENTS.md](AGENTS.md)。

（来源：[AGENTS.md](AGENTS.md) §5.5；[archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt) `:215-248`）

## 规范依据（standards.txt）

对应职责表 `MEMORY.md = 长期稳定知识 / 需要时` 一行
（原文 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt) `:316`）。
standards.txt 未规定 MEMORY.md 的内部小节；本文件按「跨会话必须记住」的四类填充：
协作习惯 / 架构约定 / 外部事实依据 / 构建流程，并补齐验证陷阱、环境事实与文档纪律。
