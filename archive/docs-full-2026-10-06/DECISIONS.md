# DECISIONS.md —— 为什么这么设计

> **本文件 = 决策层（ADR）**：记录「为什么最终选了这个方案、否决了什么、代价是什么」。
> 分工：踩坑得到的经验 → [LESSONS.md](LESSONS.md)；具体故障怎么排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；
> AI 失败复盘 → [FAILURES.md](FAILURES.md)；必须遵守的规则 → [AGENTS.md](AGENTS.md)；
> 项目是什么 → [PROJECT.md](PROJECT.md)；长期知识 → [MEMORY.md](MEMORY.md)。
> 规范来源：用户提供的 `standards.txt`（原件在工作区**外**：`C:\Users\12648\Desktop\standards.txt`），
> 原文逐字归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
>
> **每条固定四节**：`### Decision` / `### Rejected` / `### Reason` / `### Consequence`，
> 标题格式 `## <日期> — <标题>`（逐字取自 standards.txt §3 的模板）。
>
> **三者关系（standards.txt §3 的关系树）**：
> ```
> 踩坑
>  │
>  ├── 怎么解决？          → TROUBLESHOOTING.md
>  ├── 学到了什么？        → LESSONS.md
>  └── 导致了什么长期决策？ → DECISIONS.md
> ```
> 因此本文件只收录**由踩坑/验证推动的长期决策**；一次性问题不进本文件。
> **日期口径**：用决策**发生并落地**的日期（取自对应 phase 的提交时间戳，可在 `pipocket/.git/logs/HEAD` 复核）。

## 索引

| # | 日期 | 决策 |
|---|---|---|
| D1 | 2026-09-20 | B1 纯本机单 APK（否决 App ↔ 电脑桥接） |
| D2 | 2026-09-20 | UI 风格锁定 C（Material You 种子色板） |
| D3 | 2026-09-20 | 签名 release keystore 方案 |
| D4 | 2026-09-20 | 引擎资产 `assetVersion` 版本号机制 |
| D5 | 2026-09-20 | 工作区用真实路径而非 SAF |
| D6 | 2026-09-20 | 工作区入口「GUI 为主，两个都做」 |
| D7 | 2026-09-20 | 两条执行通道刻意分离（常驻 RPC / 一次性 CLI） |
| D8 | 2026-09-20 | 安全约定：拒绝接收用户 API key |
| D9 | 2026-09-20 | 镜像目录构建（不修 Gradle 锁，改构建位置） |
| D10 | 2026-09-21 | 纯逻辑抽取 + 纯 dart 测试路线 |
| D11 | 2026-09-23 | 设备端安卓开发走 Termux 路线 |
| D12 | 2026-09-24 | 第三方包引入口径放开 |
| D13 | 2026-09-29 | 内置 npm 接入资产（O8 / ISSUE-078） |
| D14 | 2026-09-29 | ISSUE-073 F4：改验收口径、不改代码 |
| D15 | 2026-09-29 | compact 诊断面只在私有副本，改动不进仓库 |
| D16 | 2026-09-20 | 明令不做（四项） |
| D17 | 2026-10-06 | 十文档体系落地工作区根 + 旧文档归档 + 单一权威源 |

---

## 2026-09-20 — B1 纯本机单 APK

### Decision
PiPocket 定位为**纯本机单 APK**：pi 引擎与资产全部内嵌在 App 内，不依赖任何电脑侧组件。
### Rejected
App ↔ 电脑桥接架构（二维码配对 / 远程桥接）。
### Reason
- 单 APK 免去配对与网络依赖，用户装上即可用；
- 桥接方案需要电脑常开、且引入第二条传输链路（更多失败面）。
### Consequence
- 二维码/配对相关实现**移除**；远程桥接（ISSUE-001~005）**降级为可选迭代、未实现**（→ `pipocket/docs/acceptance.md:204`）；
- 引擎资产必须随包分发（约 90% 包体）⇒ 由此产生 D4 的 `assetVersion` 机制；
- README 架构图里残留的「WS/REST 127.0.0.1 桥」是 v1 遥控电脑架构的遗留，**与 B1 实现冲突**（真实实现是 `Process.start` + `--mode rpc` 逐行 JSONL，无端口无桥，见 D7 与 [LESSONS.md](LESSONS.md) L17）。
（来源：根 `项目记忆.md:5`；commit `4ff59cc`（phase-04「拍板变更 B1 纯本机单APK」）；`pipocket/issues/INDEX.md:27-38`；`pipocket/README.md:59-72`；`_scratch/standards-reorg/VERIFY-STALE.md` A-07）

---

## 2026-09-20 — UI 风格锁定 C（Material You 种子色板）

### Decision
UI 风格锁定 **C**：Material You 种子色板 + 亮度三档 × 种子色选择器，选择持久化。
### Rejected
A / B 两套备选风格（phase-03 曾同时做出三套风格 token 层，默认 B）。
### Reason
- 种子色方案能同时覆盖浅色/深色/跟随系统，且实现成本集中在 token 层；
- 用户显式拍板。
### Consequence
- 后续所有页面按 C 风格实现；`pipocket/docs/ui-spec.md` 与 mockup 同步（phase-07）；
- phase-72~74 的 v2 双风格重写（PiPoC / PiPoG）在此基础上做**主题差异化**，不改风格体系；
- `docs/ui-spec.md` 现已被 v2 规格取代（`pipocket-ui-redesign/` 为现行），顶部已标注取代声明 —— 两代是**历史基线 vs 现行**的关系，**不是重复文档**。
（来源：commit `41d8fe7`（phase-07「A2 v1.0 锁定 C 风格 + 主题颜色选择器」）；`pipocket/issues/INDEX.md:15`；`_scratch/standards-reorg/VERIFY-STALE.md` A-10）

---

## 2026-09-20 — 签名 release keystore 方案

### Decision
发布签名用**自签 keystore**：RSA 4096 / 有效期 30 年 / `CN=PiPocket`，PKCS12 格式、`keyPassword = storePassword`；凭据写在 `pipocket/app/android/key.properties`（gitignore）；Gradle `signingConfigs.release` 用 `rootProject.file()` 解析 `storeFile`。
### Rejected
debug 签名发布；把 keystore 与凭据提交进仓库。
### Reason
- 侧载分发不需要 Play 签名，但要**能覆盖升级** ⇒ 签名必须长期稳定；
- keystore 与凭据属敏感资产，不入库。
### Consequence
- 证书 SHA-256 恒为 `450abf95…10b556`，是「同签名覆盖安装、数据保留」的判据；
- **`pipocket/releases/pipocket-release.keystore` 进入禁删清单**（丢失无法覆盖升级，→ [AGENTS.md](AGENTS.md) §5.6）；
- 因为 `storeFile` 相对 `android/` 解析、`robocopy` 只同步 `app/` 子树 ⇒ **镜像构建必须先确认/补放** `F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore` —— 这是**同一文件的两个位置**（权威位置在 `pipocket/releases/`），**不是两份 keystore**（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1）；
- debug ↔ release 签名不同，互换需卸载。
（来源：根 `项目记忆.md:161-167`、`:594-597`；commit `f0b710b`（phase-12）；`pipocket/docs/acceptance.md:99`；`pipocket/README.md:130`；`pipocket/releases/VERSIONS-v1.1.10.md:89-90`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-18；[AGENTS.md](AGENTS.md) §5.6）

---

## 2026-09-20 — 引擎资产 `assetVersion` 版本号机制

### Decision
引擎资产（`pi.tgz` / `.so` 等）用**显式版本号** `assetVersion` 管理：`engine_manifest.json` 内嵌期望值，设备侧 marker 写 JSON；**旧文本 marker 或解析失败一律判 `needsUpdate`**。
### Rejected
靠文件存在性判断「资产是否已安装」；靠时间戳/mtime 比较。
### Reason
- 存在性无法区分「装过旧版」与「装过新版」⇒ 老用户升级后会**继续跑旧 pi**；
- 时间戳在覆盖安装/多 flavor 场景下不可靠。
### Consequence
- **更新 `pi.tgz` / `.so` 必须 bump `assetVersion`**，否则升级不生效；
- 历史序列：**2 → 3 → 4 → 5 → 6**（`49fb2f4` 引入 / `984c265` / `4cbd072` / `c59752a` / `6718864`）；**三个易混时点值**：**4** = phase-56 升级 pi 0.87.1 当时 / **5** = phase-61~85 / **6** = **当前** ⇒ 引用「assetVersion 5」时必须标历史时点；
- 过期时冷启动引擎**起不来**，运行中改 marker 则提示条**不可达**（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T6）；
- 资产升级时必须回头核对所有「未做 / 待做」类记录（→ [FAILURES.md](FAILURES.md) F-013）。
（来源：commit `49fb2f4`（phase-31「engine_manifest.json(assetVersion=2)+marker改JSON带版本」）；根 `项目记忆.md:624-627`；`pipocket/app/assets/engine/engine_manifest.json:1`（当前 = 6）；`pipocket/docs/acceptance.md:101`；`pipocket/issues/ISSUE-078.md:30`；`_scratch/standards-reorg/VERIFY-STALE.md` S2/A-05、`VERIFY-STALE-ADDENDUM.md` A-23）

---

## 2026-09-20 — 工作区用真实路径而非 SAF

### Decision
工作区（cwd）用**真实文件系统路径**：申请「所有文件访问」+ **自建目录浏览器**，直接 `Directory(path).listSync()`。
### Rejected
SAF（Storage Access Framework）URI 作为工作区。
### Reason
引擎对 cwd 做**裸 FS I/O**，SAF URI 不是合法 cwd ⇒ 引擎侧无法工作。（实测：目标目录不存在报 `MissingSessionCwdError`，不崩。）
### Consequence
- 明确**不为 Play 上架改 SAF**（当前侧载分发，→ 本文件 D16）；
- 「SAF 单目录授权」降级为可选小项（→ `pipocket/docs/acceptance.md:216` O7）；
- 工作区切换链路固定为 `WorkspaceManager`（持久化 + 路径 + 权限桥）→ `EngineService.cwdOverride` → `SessionManager.enterWorkspace()`（→ [AGENTS.md](AGENTS.md) §5.1）。
（来源：`pipocket/issues/INDEX.md:64-77`；`.workbuddy/memory/MEMORY.md:56-63`；commit `a93d51a`（phase-27）、`78eec28`（phase-28）；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 工作区入口「GUI 为主，两个都做」

### Decision
工作区切换同时提供**图形化按钮**与 **`/cd` 命令**两条入口，且**两条入口必须共用同一个 `enter(path)`**。
### Rejected
只做 `/cd`；或只做 GUI 按钮。
### Reason
- GUI 消灭「手打 Android 长路径」的痛点（这是主要场景）；
- `/cd` 保留键盘流用户的效率；
- **共用 `enter(path)`** 是关键 —— 否则两条入口的语义会漂移。
### Consequence
- `WorkspaceManager` → `EngineService.cwdOverride` → `SessionManager.enterWorkspace()` 链路不可漂移，**别再把 cwd 写死成 `support.path`**（→ [AGENTS.md](AGENTS.md) §5.1）；
- `enterWorkspace()` 的双机制设计（机制 1 切换失败 → 机制 2 重启引擎）成为既有意图，phase-86 让机制 1 能感知 `success:false` 属**修正而非回归**（→ [FAILURES.md](FAILURES.md) F-010）；
- ⚠️ **口径澄清（防误读）**：pi 自身**没有** `/cd`（内置斜杠命令 23 个，cwd 在进程启动时定死）；`/cd` 是 **PiPocket 自己的本地命令**（`local_commands.dart`，零模型调用），实现方式 = 种 session 文件 + `switch_session` 采用目标 session 的 `header.cwd`。两者**不矛盾**，勿混为「pi 支持 /cd」。
（来源：commit `38c0a9e`（phase-26「入口选型决策——/cd vs 图形化按钮（结论：GUI 为主，两个都做）」）；`pipocket/issues/INDEX.md:68-72`；`.workbuddy/memory/MEMORY.md:42-45`、`:57-63`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-24(1)；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 两条执行通道刻意分离

### Decision
引擎调用分两条**互不混用**的通道：① **常驻 `--mode rpc`**：JSONL 帧 + RPC 关联（由 `EngineService` 独占管理）；② **一次性 CLI**（`runCli` / `piVersion`）：纯文本、跑完即退。
### Rejected
用同一条通道同时承载 RPC 帧与 CLI 输出。
### Reason
CLI 的纯文本输出会**污染 JSONL 帧解析** —— 两种输出的形状不同，混在一起无法可靠区分。
### Consequence
- **引擎进程只由 `EngineService` 管**，别绕过它自己 `Process.start`（→ [AGENTS.md](AGENTS.md) §5.1）；
- 诊断帧机制（D15）只挂在 RPC 通道上；
- `EngineService.rpc()` 对**任何** `type == 'response'` 帧都直接 `complete(obj)`、不因 `success:false` 抛异常 ⇒ 调用方必须自己校验成功位（这是 F-001 / F-017 / F-010 反复出现的根源，→ [FAILURES.md](FAILURES.md) F-017）；
- 无端口无桥：命令写子进程 stdin、事件读子进程 stdout（→ [LESSONS.md](LESSONS.md) L17）。
（来源：`.workbuddy/memory/MEMORY.md:26-27`、`:36-37`；根 `项目记忆.md:339-341`；`_scratch/standards-reorg/VERIFY-STALE.md` A-07；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 安全约定：拒绝接收用户 API key

### Decision
**拒绝接收用户的 API key**：敏感凭证不进对话、不进日志、不进记忆。排查供应商类问题用**假 key 本地 RPC 复现**。
### Rejected
让用户把 key 贴进对话以便直接复现；把 key 写进调试日志。
### Reason
- 对话/日志/记忆都是**长期留存**的载体，key 一旦进入就无法收回；
- 实测证明**假 key 足够定位**：错误路径与真 key 相同（phase-19 就是用假 key 一次定位到根因）。
### Consequence
- 诊断包必须**三层脱敏**（`sk-` token / `Bearer` / JSON 凭证字段），`auth` 段只列供应商 id（→ [AGENTS.md](AGENTS.md) §5.4；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8）；
- 「构造缺 key」这类验证在设备上**不可做**（需删用户凭证）⇒ 只能用单测替代并如实标注（例：ISSUE-071 F2b **不可验证**）；
- 本地复现方法论成为固定套路（→ [LESSONS.md](LESSONS.md) L4）；
- **已知观察缺口**：`redactLine` 的覆盖范围**不含 URL query 里的 key**（`?api-key=` / `key=` / `access_token=`）⇒ 导出后建议额外扫一遍这几类模式。
（来源：根 `项目记忆.md:478-481`、`:664-666`；`pipocket/docs/acceptance.md:75`；`pipocket/issues/ISSUE-071.md:29-31`；`_scratch/ph3v/plan.md` G10/D2.3；[AGENTS.md](AGENTS.md) §5.4）

---

## 2026-09-20 — 镜像目录构建（不修 Gradle 锁，改构建位置）

### Decision
构建在**镜像目录** `F:\workspace\pipocket-rel-build\app` 进行，而不是在仓库内原地构建：`robocopy` 同步 `app/` 子树（排除 `build` / `.dart_tool` / `.gradle*` / `key.properties` / `local.properties`），**`robocopy` 与 `flutter build` 分成两条命令、都前台跑**。
### Rejected
① 原地构建并设法杀掉残留 Gradle daemon；② 修 Gradle 锁本身；③ 后台跑构建。
### Reason
- 构建成功后**残留的 Gradle daemon 会锁死项目 `.gradle` 目录**，且 java 进程**杀不掉**（`Stop-Process` 访问被拒绝、`gradlew --stop` 也认不出它）⇒ 后续构建必报 `executionHistory.lock`「拒绝访问」；
- 后台任务容器会干扰 JVM FileLock（kotlin-dsl accessors `.lock` 拒绝访问），且会被 **~2 分钟看门狗静默掐掉**；
- 换构建位置是**成本最低且可复现**的解法（一次通过 378.9s）。
### Consequence
- 每次构建前要**先确认镜像根有 keystore**（`robocopy` 只同步 `app/` 子树，永远不带过去）⇒ 缺了 `validateSigningRelease` 失败、白跑 6 分钟（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1）；
- 镜像目录用独立的 `GRADLE_USER_HOME`（`F:\workspace\.gradle-home-b`；私有副本构建另用 `.gradle-home-tb`）；
- 构建必须**前台**跑 + `timeout: 600000`；失败先直接重试一次（→ [AGENTS.md](AGENTS.md) §5.2）；
- `F:\workspace\.gradle-home-b` 进入禁删清单（Gradle 依赖缓存，→ [AGENTS.md](AGENTS.md) §5.6）。
（来源：根 `项目记忆.md:131-146`、`:171-175`、`:594-597`；`.workbuddy/memory/MEMORY.md:77-96`；`pipocket/docs/acceptance.md:99`；[LESSONS.md](LESSONS.md) L14）

---

## 2026-09-21 — 纯逻辑抽取 + 纯 dart 测试路线

### Decision
把**需要断言的逻辑抽成不 import flutter 的纯 dart 文件**（`app/test/logic/`），用 `dart run` + `pipocket/tools/run-logic-tests.ps1` 统一跑，而不是与 `flutter test` 对抗。
### Rejected
① 修 `flutter test` 的本机环境问题；② 放弃单测、只靠真机截图验证。
### Reason
- `flutter test` 在本机**起不来**（`Unable to connect to flutter_tester process`，WebSocket upgrade 失败）—— 这是环境限制，不是测试写法问题；
- 「只靠真机截图」会让逻辑回归无法低成本覆盖（真机验证要装机、要点按、要人看）。
### Consequence
- `chat_reducer.dart`（ChatReducer / EventOutcome，状态变更与 UI 副作用的分界线）、`key_parse.dart`、`workspace_paths.dart` 三个无 flutter 依赖文件被抽出（`9fb0687`）；
- `app/test/logic/` 纯 dart 测试从 4 文件 75 断言成长为**当前基线 24/24**（→ `pipocket/docs/acceptance.md:99`）；
- `test/logic` 的相对导入与 `print` 在 `analysis_options` 里**显式豁免**（刻意设计）；
- 新增逻辑时先判断「能不能不依赖 flutter」（→ [AGENTS.md](AGENTS.md) §5.3）；
- 测试入口脚本本身也要验证（历史事故：脚本因缺 BOM 从未成功执行过，→ [FAILURES.md](FAILURES.md) F-012）。
（来源：commit `9fb0687`（phase-32）；根 `项目记忆.md:658-663`、`:679-680`、`:426-427`；`pipocket/issues/INDEX.md:136`；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4；[LESSONS.md](LESSONS.md) L8）

---

## 2026-09-23 — 设备端安卓开发走 Termux 路线

### Decision
「让 AI 在设备内开发安卓 App」走 **Termux 桥**路线（PiPocket ↔ Termux），按四档递进探针验证：Java + 框架 API → Kotlin → Gradle/AGP → Jetpack Compose。
### Rejected
在 App 内自带完整 Android 构建工具链（无 Termux）。
### Reason
- Termux 已提供可用的 JDK / Android SDK / Gradle 环境（用户侧既有资产）；
- 桥只做**启动与投递**，把构建留给设备端成熟工具链 ⇒ 实现面小。
### Consequence
- 四档探针**全部真机 PASS**（`2453926` → `72a6e44` / `9f20c8b` / `8446124` / `dbb2371`）；
- 产品化产物落在 `pipocket/ondevice-android/`（`template` / `template-kotlin` / `template-gradle` / `template-compose`）；
- **进 `pipocket/ondevice-android/` 前必读其 `AGENTS.md`**（→ [AGENTS.md](AGENTS.md) §5.6）；
- **禁删清单是两层结构、同构互补（不是冲突）**：工作区级（仓库侧 2 项 + Termux 侧 4 项）+ 设备端级（`pipocket/ondevice-android/AGENTS.md` 的 4 项 Termux 清单）；设备端文档为该范围的权威源，根 AGENTS.md **引用而非复制**。
（来源：commit `2453926`（phase-50）→ `72a6e44`（phase-51）/ `9f20c8b`（phase-52）/ `8446124`（phase-53）/ `dbb2371`（phase-54）；`pipocket/issues/INDEX.md:175-183`；`pipocket/ondevice-android/AGENTS.md:3-7,11-20`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-19；[AGENTS.md](AGENTS.md) §5.6）

---

## 2026-09-24 — 第三方包引入口径放开

### Decision
**放开第三方 Flutter 包的引入**，前提是**不违反 PRD §0 总原则**：任何功能**零额外 token 消耗**。平台通道类能力仍**优先自写 MethodChannel**。
### Rejected
① 完全禁止第三方包；② 无条件放开。
### Reason
- 完全禁止会让 UI/渲染类能力重复造轮子（成本高、质量低）；
- 无条件放开可能引入「暗中调用模型/联网」的依赖，违反零额外 token 原则。
### Consequence
- 渲染层引入 `flutter_mermaid` 等（phase-60）；失败路径回退代码块；
- 引入任何包前必须先核「它会不会产生额外 token / 联网行为」；
- 平台通道类仍自写（→ [AGENTS.md](AGENTS.md) §5.1）。
（来源：`pipocket/issues/INDEX.md:213-216`；commit `4cbd072`（phase-56 记 PRD §0 总原则）；`pipocket/docs/acceptance.md:205`）

---

## 2026-09-29 — 内置 npm 接入资产（O8 / ISSUE-078）

### Decision
把 **npm 11.19.0 整棵目录**（含自带 `node_modules`）打进引擎资产 `app/assets/engine/npm.tgz`（3,389,735 B，全程离线），`assetVersion` **5 → 6**；并在**入口文件存在时**注入 `npmCommand = [<nativeLibraryDir>/libnode.so, <support>/npm/bin/npm-cli.js]`。
### Rejected
① 让 `pi install npm:` 永久不可用（如实告知用户）；② 在设备端联网安装 npm；③ 用 PATH 垫片脚本暴露 npm（SELinux 会拒 exec 私有目录文件，见 [FAILURES.md](FAILURES.md) F-006）。
### Reason
- `spawn npm ENOENT` 的真因是资产不含 npm + 引擎沙盒 PATH 不含任何 App 目录；
- `libnode.so` 是**唯一确定可 exec** 的东西 ⇒ 用它当解释器跑 `npm-cli.js`；
- 内置 npm 满足 `engines.node = ^20.17.0 || >=22.9.0`（设备内嵌 node 为 v26.4.0）。
### Consequence
- APK 从 v1.1.8 `70,357,349 B` 增至 v1.1.10 `73,747,214 B`（**+3,389,865 B**），设备落盘 **+13.21 MB**；
- **解压失败不得连累 pi 安装**（降级退回 `spawn npm ENOENT`）—— 该降级已**结构性**移入 `extractNpm` 方法体，所有调用点自动继承；
- ⚠️ **该修正发生在 v1.1.10 构建之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法，**随下一版交付**（→ [FAILURES.md](FAILURES.md) F-020）；
- `bash` 里的**裸 `npm`/`npx`** 是否可用**未验证**（注入的是 pi 的 `npmCommand`，不是 PATH 垫片）；
- 设置页输入框 hint 恢复为「`npm:包名 或 ./local/path`」（→ `pipocket/docs/acceptance.md:116-119`）。
（来源：`pipocket/issues/INDEX.md:211`；`pipocket/docs/acceptance.md:99`、`:109`、`:116-119`、`:213`；commit `6718864`（phase-86）+ `9539fde`）

---

## 2026-09-29 — ISSUE-073 F4：改验收口径、不改代码

### Decision
对 ISSUE-034 的「错误行落盘」验收项：**收窄验收口径**，**不扩展日志实现**。ISSUE-034 的 PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；「prompt 级错误行落盘」**另立新项**并如实标注「**实测未达成**」（**不写成 PASS**）。
### Rejected
**扩展日志实现**（让 prompt 级失败也落盘）—— 该分支**未拍板、未做**。
### Reason
- 实测证据一致（平板 + 手机两轮）：`RPC` 层 `success:false` 不落盘，包内日志末条仍是「引擎启动」；
- 脱敏目标**已经达成**（`sk-` / `Bearer` 0 命中，长 token 全为 UUID）⇒ 不该因一个未达成的子项否定整项；
- 需要 prompt 级可观测时，已有更合适的机制（诊断帧，见 D15）。
### Consequence
- 验收记录必须把「脱敏」与「错误行」**分开写**，不得用一个 PASS 覆盖另一个（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8；[FAILURES.md](FAILURES.md) F-008）；
- 开放项登记到 [TODO.md](TODO.md)，不写成「已解决」；
- 「口径收窄」本身也要**显式拍板**，不能由执行者默默调整（→ [AGENTS.md](AGENTS.md) §5.3）；
- ⚠️ `pipocket/issues/INDEX.md:137` 的「口径待拍板」是**本条拍板之前**的记录，已过时。
（来源：`pipocket/issues/ISSUE-073.md:109-119`；`pipocket/issues/INDEX.md:206`；`pipocket/docs/acceptance.md:75`、`:171-177`、`:226`；commit `6718864`（phase-86）；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-20）

---

## 2026-09-29 — compact 诊断面只在私有副本，改动不进仓库

### Decision
compact 诊断面（`diagCompactFrames` 落 compact 请求/响应帧 + pi 侧 `compaction*` 生命周期帧）**默认关**；真机验证时**只在私有副本** `F:\workspace\tb86-diag` 里**强制** `_diagFrames = true`，同 `versionCode` 122 覆盖安装到平板；验证完成后**装回正式版**。**该改动不进仓库。**
### Rejected
① 把开关默认值直接改成 `true` 后交付；② 在设置页加 UI 写入入口；③ 只改字段默认值就以为能打开（**不够**：`_diagFrames` 每次启动都被 `engine_args.json` 覆盖）。
### Reason
- 诊断帧会把**原始帧**落盘，属调试能力，默认开会让所有用户的日志体积与隐私面变大；
- `release` 无 `run-as`，走不了 `run-as cp files/engine_args.json` ⇒ 只能改源码重打包；
- 用**私有副本**而非主干，保证交付物与仓库状态一致。
### Consequence
- 诊断版与交付版**同 versionCode 122 但内容不同** ⇒ 版本归属必须写清；
- ⚠️ **版本双口径（防误判为矛盾）**：`v1.1.9/121` 是同 phase 的**中间产物、从未交付**（phase-86 已删除并升版为 1.1.10/122，以避免「同号不同内容」）。凡引用 ISSUE-069 / ISSUE-075 的版本号，须写明「**观测版 v1.1.9/121 / 交付版 v1.1.10/122**」；
- `diagCompactFrames` 全仓只出现在 `engine_service.dart` 的两处与契约测试里 ⇒ **设置页没有任何 UI 写入入口**，打开它只能改源码重打包或 `run-as`（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T7）；
- 诊断帧的 frame **先过 `redactLine()` 再落盘**（与常规日志「原文落盘、导出时脱敏」刻意不同）；
- `engine_log` 轮转出的 `.log.1` **不在导出范围内** ⇒ 调查须事发后尽快导出。
（来源：`pipocket/issues/ISSUE-061.md:148-198`；`pipocket/issues/INDEX.md:194`、`:208`；`pipocket/docs/acceptance.md:98-101`；`pipocket/releases/VERSIONS-v1.1.10.md:11`；`pipocket/docs/progress.md:2286`；`_scratch/standards-reorg/VERIFY-STALE.md` A-14；commit `6718864`（phase-86））

---

## 2026-09-20 — 明令不做（四项）

### Decision
以下四项**明确不做**：① Flutter 层抠包体；② 为 Play 上架改 SAF；③ 多会话并行；④ 远程桥接（已随 D1 降级）。
### Rejected
「顺手做掉」这四项中的任何一项。
### Reason
- **抠包体**：收益 <1MB，而引擎资产占约 90% ⇒ 投入产出比极低；
- **改 SAF 上架**：当前是**侧载分发**，上架不是目标（且引擎需要真实路径，见 D5）；
- **多会话并行**：pi 是**单 runtime**，架构上不支持；
- **远程桥接**：已由 D1 否决。
### Consequence
- 这四项不进 [TODO.md](TODO.md) 的开放项（避免被当成待办）；
- 相关需求再次出现时，先引用本条决策，不要重新评估（→ `pipocket/docs/acceptance.md:231`、`pipocket/issues/INDEX.md:213-214`）；
- ⚠️ 注：`pipocket/README.md:59-72` 的架构图仍画着远程桥接的 WS/REST 链路，属 v1 遗留（→ [LESSONS.md](LESSONS.md) L17）。
（来源：`pipocket/issues/INDEX.md:213-214`；`pipocket/docs/acceptance.md:205`、`:231`；根 `项目记忆.md:830`）

---

## 2026-10-06 — 十文档体系落地工作区根 + 旧文档归档 + 单一权威源

### Decision
按 `standards.txt` 把项目文档体系收敛为**十份文档落在工作区根 `F:\workspace\pi-mobile`**：`AGENTS.md` / `PROJECT.md` / `TODO.md` / `DECISIONS.md` / `MEMORY.md` / `LESSONS.md` / `TROUBLESHOOTING.md` / `FAILURES.md` / `RESEARCH.md` / `CHANGELOG.md`；旧文档移入 `archive/`（内容不改）；`pipocket/` **零改动**；`_scratch/` **只增不删**；**进度只写 `CHANGELOG.md`**（+ `pipocket/docs/progress.md` 过程明细）。
### Rejected
① 继续让进度同时写在根 `项目记忆.md` 与 `pipocket/docs/progress.md`（双源）；② 把十文档放进 `pipocket/` 仓库内；③ 删除旧文档（而非归档）。
### Reason
- **双源漂移已经真实发生**：`progress.md` 表头写 phase-84 / v1.1.7，根记忆停在 phase-76，实际已到 phase-86 / v1.1.10 —— 本次整理就是被它直接触发的（→ [LESSONS.md](LESSONS.md) L16）；
- `pipocket/` 是代码仓库、有自己的 git 与交付纪律 ⇒ 文档放仓库外才能保证「零改动」可验证；
- 旧文档是**历史证据**，删除会丢失溯源（且用户明确要求归档而非删除）。
### Consequence
- 十份文档**各司其职、互不重复**：踩坑按「以后应该怎么被利用」分类（怎么解决 → TROUBLESHOOTING；学到什么 → LESSONS；导致长期决策 → DECISIONS；该变规则 → AGENTS）；
- 每份文档必须有 `## 规范依据（standards.txt）` 小节，指向 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)（⚠️ 工作区根**没有** `standards.txt` 文件，引用一律用归档相对路径，否则断链）；
- 整理前**必须先做事实审计**（过时/矛盾记录清单），再动笔 —— 本轮由 T1 产出 `_scratch/standards-reorg/VERIFY-STALE.md`（22 条）+ `VERIFY-STALE-ADDENDUM.md`（11 条）；
- 过时记录一律**改写 + 保留「已更正」标注**（不静默抹掉历史）；
- 状态标记统一为**五档带时点**：未修 / 已修 PASS / 已定性非缺陷 / 已证伪 / 不可判定（消灭「待拍板 / 状态不明」这类无时点模糊标记，→ [LESSONS.md](LESSONS.md) L16）。
（来源：`_scratch/standards-reorg/00-SPEC.md`（冻结 SPEC）；`archive/standards-原文-2026-10-06.txt`；`_scratch/standards-reorg/VERIFY-STALE.md` §0 最新事实基线、`VERIFY-STALE-ADDENDUM.md` A-17；根 `AGENTS.md` §5.5；[LESSONS.md](LESSONS.md) L16）

---

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §3「`DECISIONS.md`：如果踩坑最终导致了架构决策」（原文 `:116-164`）：
标题格式 `## <日期> — <标题>` 与小节名 `### Decision / ### Rejected / ### Reason / ### Consequence`
**逐字取自该节示例**（原文 `:126-148`）。
该节明确要求：「这种不要只写 Lessons」（原文 `:122`）—— 即**由踩坑推动的长期决策必须单独成条**。
**三者关系树**（原文 `:150-164`）要求本文件对应「导致了什么长期决策？」分支，本文件开头已复现该树。
文末职责表中本文件一行 = 「DECISIONS.md ｜ 为什么这么设计 ｜ 修改架构时」（原文 `:317`）。
踩坑生命周期（原文 `:219-248`）中，本文件承接「可复现问题」在 LESSONS 之后的**长期化**环节；
§4 的升级闭环（踩坑 → Lessons → 发现会重复发生 → 升级为规则 → [AGENTS.md](AGENTS.md)，原文 `:198-210`）
解释了为什么本文件与 [AGENTS.md](AGENTS.md) 必须分开：**决策是「为什么」，规则是「必须怎么做」**。
