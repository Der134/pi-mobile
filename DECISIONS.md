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
| D18 | 2026-10-08 | 22 套主题体系实装：Dart 纯数据规格 + 官方双亮度（否决原生语言重写） |
| D19 | 2026-10-08 | MCP 管理走一次性 CLI 通道 + 项目级只读 + OAuth 只复制 URL（否决 RPC/直写 mcp.json） |
| D20 | 2026-10-08 | 主题「组件级签名层」+ 真实数据纪律（设计稿演示遥测一律不落实现） |
| D21 | 2026-10-09 | UI 冻结：手机侧两处设计差异**接受为既定取舍**（P-1 composer 高 / P-3 页头密度） |
| —（未编号） | 2026-10-09 | 设计稿与实现冲突的三条口径：多数派 / 功能保留 / 装饰补全（正文见下方同名小节） |
| D22 | 2026-10-09 | **合并为单 App**：PiPoC/PiPoG 双包 → 单包 `com.pipocket.pipoc`（默认 21、数据不迁移） |
| D23 | 2026-10-09 | **MCP 暴露配置直读写 `pihome/mcp.json`**（修订 D19 的「一律走 CLI」：CLI 无 `--tool-exposure` 且 `add` 同名整体替换条目） |
| D24 | 2026-10-10 | 实底强调块统一（π logo / 模型键 / 状态徽标）+ 官方 PiPoG 暗变体单色胶囊（v1.2.14） |
| D24（**编号重复，历史**） | 2026-10-10 | A8：工作区「单目录授权」= SAF 选目录 → 拷贝进 App 专属目录（不改内容 URI） |
| D25 | 2026-10-10 | 切换会话必须同步工作区（v1.2.15） |
| D26 | 2026-10-11 | **团队协作（pi-subagents）落地范围 = L1 前台委派 + L2 团队页；L3 后台/worktree 不做**（用户拍板 B；修订 R17「不装」） |
| D27 | 2026-10-11 | **后台/异步子代理解禁**：符号链接垫片 + App 私有 run 目录数据面（v1.2.43） |
| D28 | 2026-10-11 | **模型选择固化**：App 写 pi 的 `settings.json`（`defaultProvider`/`defaultModel`） |
| D29 | 2026-10-11 | 中止一轮后**保持现状**（不保留被丢弃的部分消息）—— **已被 D31 修订** |
| D30 | 2026-10-20 | **SAF 上架合规**：工作区固定 App 专属外部目录 + 系统文件夹单向导入 + 导出统一「另存为」（v1.4.2） |
| D31 | 2026-10-20 | **中止改为「半截内容 + 提示」并存**（修订 D29；v1.4.2） |

> ⚠️ 索引说明（2026-10-11）：历史上有**两处小节复用 D24 编号**（「实底强调块统一」与「A8 SAF 拷贝」），
> 本表按小节原文登记、**不重排历史编号**；新增决策从 **D26** 起（D25 已被「切换会话同步工作区」占用）。

---

## 2026-09-20 — B1 纯本机单 APK
### Decision PiPocket 定位为**纯本机单 APK**：pi 引擎与资产全部内嵌在 App 内，不依赖任何电脑侧组件。
### Rejected App ↔ 电脑桥接架构（二维码配对 / 远程桥接）。
### Reason
- 单 APK 免去配对与网络依赖，用户装上即可用；桥接方案需要电脑常开、且引入第二条传输链路（更多失败面）。
### Consequence
- 二维码/配对相关实现**移除**；远程桥接（ISSUE-001~005）**降级为可选迭代、未实现**（→ `pipocket/docs/acceptance.md:204`）；引擎资产必须随包分发（约 90% 包体）⇒ 由此产生 D4 的 `assetVersion` 机制；README 架构图里残留的「WS/REST 127.0.0.1 桥」是 v1 遥控电脑架构的遗留，**与 B1 实现冲突**（真实实现是 `Process.start` + `--mode rpc` 逐行 JSONL，无端口无桥，见 D7 与 [LESSONS.md](LESSONS.md) L17）。
（来源：根 `项目记忆.md:5`；commit `4ff59cc`（phase-04「拍板变更 B1 纯本机单APK」）；`pipocket/issues/INDEX.md:27-38`；`pipocket/README.md:59-72`；`_scratch/standards-reorg/VERIFY-STALE.md` A-07）

---

## 2026-09-20 — UI 风格锁定 C（Material You 种子色板）
### Decision UI 风格锁定 **C**：Material You 种子色板 + 亮度三档 × 种子色选择器，选择持久化。
### Rejected A / B 两套备选风格（phase-03 曾同时做出三套风格 token 层，默认 B）。
### Reason
- 种子色方案能同时覆盖浅色/深色/跟随系统，且实现成本集中在 token 层；用户显式拍板。
### Consequence
- 后续所有页面按 C 风格实现；`pipocket/docs/ui-spec.md` 与 mockup 同步（phase-07）；phase-72~74 的 v2 双风格重写（PiPoC / PiPoG）在此基础上做**主题差异化**，不改风格体系；`docs/ui-spec.md` 现已被 v2 规格取代（`pipocket-ui-redesign/` 为现行），顶部已标注取代声明 —— 两代是**历史基线 vs 现行**的关系，**不是重复文档**。
（来源：commit `41d8fe7`（phase-07「A2 v1.0 锁定 C 风格 + 主题颜色选择器」）；`pipocket/issues/INDEX.md:15`；`_scratch/standards-reorg/VERIFY-STALE.md` A-10）

---

## 2026-09-20 — 签名 release keystore 方案
### Decision 发布签名用**自签 keystore**：RSA 4096 / 有效期 30 年 / `CN=PiPocket`，PKCS12 格式、`keyPassword = storePassword`；凭据写在 `pipocket/app/android/key.properties`（gitignore）；Gradle `signingConfigs.release` 用 `rootProject.file()` 解析 `storeFile`。
### Rejected debug 签名发布；把 keystore 与凭据提交进仓库。
### Reason
- 侧载分发不需要 Play 签名，但要**能覆盖升级** ⇒ 签名必须长期稳定；keystore 与凭据属敏感资产，不入库。
### Consequence
- 证书 SHA-256 恒为 `450abf95…10b556`，是「同签名覆盖安装、数据保留」的判据；**`pipocket/releases/pipocket-release.keystore` 进入禁删清单**（丢失无法覆盖升级，→ [AGENTS.md](AGENTS.md) §5.6）；因为 `storeFile` 相对 `android/` 解析、`robocopy` 只同步 `app/` 子树 ⇒ **镜像构建必须先确认/补放** `F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore` —— 这是**同一文件的两个位置**（权威位置在 `pipocket/releases/`），**不是两份 keystore**（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1）；debug ↔ release 签名不同，互换需卸载。
（来源：根 `项目记忆.md:161-167`、`:594-597`；commit `f0b710b`（phase-12）；`pipocket/docs/acceptance.md:99`；`pipocket/README.md:130`；`pipocket/releases/VERSIONS-v1.1.10.md:89-90`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-18；[AGENTS.md](AGENTS.md) §5.6）

---

## 2026-09-20 — 引擎资产 `assetVersion` 版本号机制
### Decision 引擎资产（`pi.tgz` / `.so` 等）用**显式版本号** `assetVersion` 管理：`engine_manifest.json` 内嵌期望值，设备侧 marker 写 JSON；**旧文本 marker 或解析失败一律判 `needsUpdate`**。
### Rejected 靠文件存在性判断「资产是否已安装」；靠时间戳/mtime 比较。
### Reason
- 存在性无法区分「装过旧版」与「装过新版」⇒ 老用户升级后会**继续跑旧 pi**；时间戳在覆盖安装/多 flavor 场景下不可靠。
### Consequence
- **更新 `pi.tgz` / `.so` 必须 bump `assetVersion`**，否则升级不生效；历史序列：**2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11 → 12**（`49fb2f4` 引入 / `984c265` / `4cbd072` / `c59752a` / `6718864` / 引擎 1.0.4 换代 / v1.2.37 补 jiti / v1.2.38 补 dist 依赖闭包 / v1.3.0 换代 pi 1.1.0 / v1.4.0 换代 pi 1.3.0 / **v1.4.1 补 docs 闭包**）；**易混时点值**：**4** = phase-56 升级 pi 0.87.1 当时 / **5** = phase-61~85 / **6** = phase-86~87（内置 npm）/ **7** = phase-88~v1.2.50（引擎 1.0.4）/ **8** = v1.2.37（补 jiti）/ **9** = v1.2.38（补 dist 依赖闭包）/ **10** = v1.3.0（pi 1.1.0）/ **11** = v1.4.0（pi 1.3.0）/ **12** = **当前**（v1.4.1，pi 1.3.0 + docs）⇒ 引用「assetVersion 5/6/7/8/9」时必须标历史时点；过期时冷启动引擎**起不来**，运行中改 marker 则提示条**不可达**（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T6）；资产升级时必须回头核对所有「未做 / 待做」类记录（→ [FAILURES.md](FAILURES.md) F-013）。
（来源：commit `49fb2f4`（phase-31「engine_manifest.json(assetVersion=2)+marker改JSON带版本」）；根 `项目记忆.md:624-627`；`pipocket/app/assets/engine/engine_manifest.json:1`（2026-10-09 实测 = 7，2026-10-11 实测 = 10，2026-10-20 实测 = **12**）；`pipocket/docs/acceptance.md:101`；`pipocket/issues/ISSUE-078.md:30`；`_scratch/standards-reorg/VERIFY-STALE.md` S2/A-05、`VERIFY-STALE-ADDENDUM.md` A-23）

---

## 2026-09-20 — 工作区用真实路径而非 SAF
### Decision 工作区（cwd）用**真实文件系统路径**：申请「所有文件访问」+ **自建目录浏览器**，直接 `Directory(path).listSync()`。
### Rejected SAF（Storage Access Framework）URI 作为工作区。
### Reason 引擎对 cwd 做**裸 FS I/O**，SAF URI 不是合法 cwd ⇒ 引擎侧无法工作。（实测：目标目录不存在报 `MissingSessionCwdError`，不崩。）
### Consequence
- 明确**不为 Play 上架改 SAF**（当前侧载分发，→ 本文件 D16）；「SAF 单目录授权」降级为可选小项（→ `pipocket/docs/acceptance.md:216` O7）；工作区切换链路固定为 `WorkspaceManager`（持久化 + 路径 + 权限桥）→ `EngineService.cwdOverride` → `SessionManager.enterWorkspace()`（→ [AGENTS.md](AGENTS.md) §5.1）。
（来源：`pipocket/issues/INDEX.md:64-77`；`.workbuddy/memory/MEMORY.md:56-63`；commit `a93d51a`（phase-27）、`78eec28`（phase-28）；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 工作区入口「GUI 为主，两个都做」
### Decision 工作区切换同时提供**图形化按钮**与 **`/cd` 命令**两条入口，且**两条入口必须共用同一个 `enter(path)`**。
### Rejected 只做 `/cd`；或只做 GUI 按钮。
### Reason
- GUI 消灭「手打 Android 长路径」的痛点（这是主要场景）；`/cd` 保留键盘流用户的效率；**共用 `enter(path)`** 是关键 —— 否则两条入口的语义会漂移。
### Consequence
- `WorkspaceManager` → `EngineService.cwdOverride` → `SessionManager.enterWorkspace()` 链路不可漂移，**别再把 cwd 写死成 `support.path`**（→ [AGENTS.md](AGENTS.md) §5.1）；`enterWorkspace()` 的双机制设计（机制 1 切换失败 → 机制 2 重启引擎）成为既有意图，phase-86 让机制 1 能感知 `success:false` 属**修正而非回归**（→ [FAILURES.md](FAILURES.md) F-010）；⚠️ **口径澄清（防误读）**：pi 自身**没有** `/cd`（内置斜杠命令 23 个，cwd 在进程启动时定死）；`/cd` 是 **PiPocket 自己的本地命令**（`local_commands.dart`，零模型调用），实现方式 = 种 session 文件 + `switch_session` 采用目标 session 的 `header.cwd`。两者**不矛盾**，勿混为「pi 支持 /cd」。
（来源：commit `38c0a9e`（phase-26「入口选型决策——/cd vs 图形化按钮（结论：GUI 为主，两个都做）」）；`pipocket/issues/INDEX.md:68-72`；`.workbuddy/memory/MEMORY.md:42-45`、`:57-63`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-24(1)；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 两条执行通道刻意分离
### Decision 引擎调用分两条**互不混用**的通道：① **常驻 `--mode rpc`**：JSONL 帧 + RPC 关联（由 `EngineService` 独占管理）；② **一次性 CLI**（`runCli` / `piVersion`）：纯文本、跑完即退。
### Rejected 用同一条通道同时承载 RPC 帧与 CLI 输出。
### Reason CLI 的纯文本输出会**污染 JSONL 帧解析** —— 两种输出的形状不同，混在一起无法可靠区分。
### Consequence
- **引擎进程只由 `EngineService` 管**，别绕过它自己 `Process.start`（→ [AGENTS.md](AGENTS.md) §5.1）；诊断帧机制（D15）只挂在 RPC 通道上；`EngineService.rpc()` 对**任何** `type == 'response'` 帧都直接 `complete(obj)`、不因 `success:false` 抛异常 ⇒ 调用方必须自己校验成功位（这是 F-001 / F-017 / F-010 反复出现的根源，→ [FAILURES.md](FAILURES.md) F-017）；无端口无桥：命令写子进程 stdin、事件读子进程 stdout（→ [LESSONS.md](LESSONS.md) L17）。
（来源：`.workbuddy/memory/MEMORY.md:26-27`、`:36-37`；根 `项目记忆.md:339-341`；`_scratch/standards-reorg/VERIFY-STALE.md` A-07；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 安全约定：拒绝接收用户 API key
### Decision **拒绝接收用户的 API key**：敏感凭证不进对话、不进日志、不进记忆。排查供应商类问题用**假 key 本地 RPC 复现**。
### Rejected 让用户把 key 贴进对话以便直接复现；把 key 写进调试日志。
### Reason
- 对话/日志/记忆都是**长期留存**的载体，key 一旦进入就无法收回；实测证明**假 key 足够定位**：错误路径与真 key 相同（phase-19 就是用假 key 一次定位到根因）。
### Consequence
- 诊断包必须**三层脱敏**（`sk-` token / `Bearer` / JSON 凭证字段），`auth` 段只列供应商 id（→ [AGENTS.md](AGENTS.md) §5.4；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8）；「构造缺 key」这类验证在设备上**不可做**（需删用户凭证）⇒ 只能用单测替代并如实标注（例：ISSUE-071 F2b **不可验证**）；本地复现方法论成为固定套路（→ [LESSONS.md](LESSONS.md) L4）；**已知观察缺口**：`redactLine` 的覆盖范围**不含 URL query 里的 key**（`?api-key=` / `key=` / `access_token=`）⇒ 导出后建议额外扫一遍这几类模式。
（来源：根 `项目记忆.md:478-481`、`:664-666`；`pipocket/docs/acceptance.md:75`；`pipocket/issues/ISSUE-071.md:29-31`；`_scratch/ph3v/plan.md` G10/D2.3；[AGENTS.md](AGENTS.md) §5.4）

---

## 2026-09-20 — 镜像目录构建（不修 Gradle 锁，改构建位置）
### Decision 构建在**镜像目录** `F:\workspace\pipocket-rel-build\app` 进行，而不是在仓库内原地构建：`robocopy` 同步 `app/` 子树（排除 `build` / `.dart_tool` / `.gradle*` / `key.properties` / `local.properties`），**`robocopy` 与 `flutter build` 分成两条命令、都前台跑**。
### Rejected ① 原地构建并设法杀掉残留 Gradle daemon；② 修 Gradle 锁本身；③ 后台跑构建。
### Reason
- 构建成功后**残留的 Gradle daemon 会锁死项目 `.gradle` 目录**，且 java 进程**杀不掉**（`Stop-Process` 访问被拒绝、`gradlew --stop` 也认不出它）⇒ 后续构建必报 `executionHistory.lock`「拒绝访问」；后台任务容器会干扰 JVM FileLock（kotlin-dsl accessors `.lock` 拒绝访问），且会被 **~2 分钟看门狗静默掐掉**；换构建位置是**成本最低且可复现**的解法（一次通过 378.9s）。
### Consequence
- 每次构建前要**先确认镜像根有 keystore**（`robocopy` 只同步 `app/` 子树，永远不带过去）⇒ 缺了 `validateSigningRelease` 失败、白跑 6 分钟（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1）；镜像目录用独立的 `GRADLE_USER_HOME`（`F:\workspace\.gradle-home-b`；私有副本构建另用 `.gradle-home-tb`）；构建必须**前台**跑 + `timeout: 600000`；失败先直接重试一次（→ [AGENTS.md](AGENTS.md) §5.2）；`F:\workspace\.gradle-home-b` 进入禁删清单（Gradle 依赖缓存，→ [AGENTS.md](AGENTS.md) §5.6）。
（来源：根 `项目记忆.md:131-146`、`:171-175`、`:594-597`；`.workbuddy/memory/MEMORY.md:77-96`；`pipocket/docs/acceptance.md:99`；[LESSONS.md](LESSONS.md) L14）

---

## 2026-09-21 — 纯逻辑抽取 + 纯 dart 测试路线
### Decision 把**需要断言的逻辑抽成不 import flutter 的纯 dart 文件**（`app/test/logic/`），用 `dart run` + `pipocket/tools/run-logic-tests.ps1` 统一跑，而不是与 `flutter test` 对抗。
### Rejected ① 修 `flutter test` 的本机环境问题；② 放弃单测、只靠真机截图验证。
### Reason
- `flutter test` 在本机**起不来**（`Unable to connect to flutter_tester process`，WebSocket upgrade 失败）—— 这是环境限制，不是测试写法问题；「只靠真机截图」会让逻辑回归无法低成本覆盖（真机验证要装机、要点按、要人看）。
### Consequence
- `chat_reducer.dart`（ChatReducer / EventOutcome，状态变更与 UI 副作用的分界线）、`key_parse.dart`、`workspace_paths.dart` 三个无 flutter 依赖文件被抽出（`9fb0687`）；`app/test/logic/` 纯 dart 测试从 4 文件 75 断言成长为**当前基线 54/54**（2026-10-20 v1.4.1 闸门实跑；历史基线 24/24 → 27/27 → 40/40 → 45/45 → 46/46 → 49/49 → 50/50 → 52/52 → 53/53）（→ `pipocket/docs/acceptance.md:99`）；`test/logic` 的相对导入与 `print` 在 `analysis_options` 里**显式豁免**（刻意设计）；新增逻辑时先判断「能不能不依赖 flutter」（→ [AGENTS.md](AGENTS.md) §5.3）；测试入口脚本本身也要验证（历史事故：脚本因缺 BOM 从未成功执行过，→ [FAILURES.md](FAILURES.md) F-012）。
（来源：commit `9fb0687`（phase-32）；根 `项目记忆.md:658-663`、`:679-680`、`:426-427`；`pipocket/issues/INDEX.md:136`；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4；[LESSONS.md](LESSONS.md) L8）

---

## 2026-09-23 — 设备端安卓开发走 Termux 路线
### Decision 「让 AI 在设备内开发安卓 App」走 **Termux 桥**路线（PiPocket ↔ Termux），按四档递进探针验证：Java + 框架 API → Kotlin → Gradle/AGP → Jetpack Compose。
### Rejected 在 App 内自带完整 Android 构建工具链（无 Termux）。
### Reason
- Termux 已提供可用的 JDK / Android SDK / Gradle 环境（用户侧既有资产）；桥只做**启动与投递**，把构建留给设备端成熟工具链 ⇒ 实现面小。
### Consequence
- 四档探针**全部真机 PASS**（`2453926` → `72a6e44` / `9f20c8b` / `8446124` / `dbb2371`）；产品化产物落在 `pipocket/ondevice-android/`（`template` / `template-kotlin` / `template-gradle` / `template-compose`）；**进 `pipocket/ondevice-android/` 前必读其 `AGENTS.md`**（→ [AGENTS.md](AGENTS.md) §5.6）；**禁删清单是两层结构、同构互补（不是冲突）**：工作区级（仓库侧 2 项 + Termux 侧 4 项）+ 设备端级（`pipocket/ondevice-android/AGENTS.md` 的 4 项 Termux 清单）；设备端文档为该范围的权威源，根 AGENTS.md **引用而非复制**。
（来源：commit `2453926`（phase-50）→ `72a6e44`（phase-51）/ `9f20c8b`（phase-52）/ `8446124`（phase-53）/ `dbb2371`（phase-54）；`pipocket/issues/INDEX.md:175-183`；`pipocket/ondevice-android/AGENTS.md:3-7,11-20`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-19；[AGENTS.md](AGENTS.md) §5.6）

---

## 2026-09-24 — 第三方包引入口径放开
### Decision **放开第三方 Flutter 包的引入**，前提是**不违反 PRD §0 总原则**：任何功能**零额外 token 消耗**。平台通道类能力仍**优先自写 MethodChannel**。
### Rejected ① 完全禁止第三方包；② 无条件放开。
### Reason
- 完全禁止会让 UI/渲染类能力重复造轮子（成本高、质量低）；无条件放开可能引入「暗中调用模型/联网」的依赖，违反零额外 token 原则。
### Consequence
- 渲染层引入 `flutter_mermaid` 等（phase-60）；失败路径回退代码块；引入任何包前必须先核「它会不会产生额外 token / 联网行为」；平台通道类仍自写（→ [AGENTS.md](AGENTS.md) §5.1）。
（来源：`pipocket/issues/INDEX.md:213-216`；commit `4cbd072`（phase-56 记 PRD §0 总原则）；`pipocket/docs/acceptance.md:205`）

---

## 2026-09-29 — 内置 npm 接入资产（O8 / ISSUE-078）
### Decision 把 **npm 11.19.0 整棵目录**（含自带 `node_modules`）打进引擎资产 `app/assets/engine/npm.tgz`（3,389,735 B，全程离线），`assetVersion` **5 → 6**；并在**入口文件存在时**注入 `npmCommand = [<nativeLibraryDir>/libnode.so, <support>/npm/bin/npm-cli.js]`。
### Rejected ① 让 `pi install npm:` 永久不可用（如实告知用户）；② 在设备端联网安装 npm；③ 用 PATH 垫片脚本暴露 npm（SELinux 会拒 exec 私有目录文件，见 [FAILURES.md](FAILURES.md) F-006）。
### Reason
- `spawn npm ENOENT` 的真因是资产不含 npm + 引擎沙盒 PATH 不含任何 App 目录；`libnode.so` 是**唯一确定可 exec** 的东西 ⇒ 用它当解释器跑 `npm-cli.js`；内置 npm 满足 `engines.node = ^20.17.0 || >=22.9.0`（设备内嵌 node 为 v26.4.0）。
### Consequence
- APK 从 v1.1.8 `70,357,349 B` 增至 v1.1.10 `73,747,214 B`（**+3,389,865 B**），设备落盘 **+13.21 MB**；**解压失败不得连累 pi 安装**（降级退回 `spawn npm ENOENT`）—— 该降级已**结构性**移入 `extractNpm` 方法体，所有调用点自动继承；⚠️ **该修正发生在 v1.1.10 构建之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法，**随下一版交付**（→ [FAILURES.md](FAILURES.md) F-020）；`bash` 里的**裸 `npm`/`npx`** 是否可用**未验证**（注入的是 pi 的 `npmCommand`，不是 PATH 垫片）；设置页输入框 hint 恢复为「`npm:包名 或 ./local/path`」（→ `pipocket/docs/acceptance.md:116-119`）。
（来源：`pipocket/issues/INDEX.md:211`；`pipocket/docs/acceptance.md:99`、`:109`、`:116-119`、`:213`；commit `6718864`（phase-86）+ `9539fde`）

---

## 2026-09-29 — ISSUE-073 F4：改验收口径、不改代码
### Decision 对 ISSUE-034 的「错误行落盘」验收项：**收窄验收口径**，**不扩展日志实现**。ISSUE-034 的 PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；「prompt 级错误行落盘」**另立新项**并如实标注「**实测未达成**」（**不写成 PASS**）。
### Rejected **扩展日志实现**（让 prompt 级失败也落盘）—— 该分支**未拍板、未做**。
### Reason
- 实测证据一致（平板 + 手机两轮）：`RPC` 层 `success:false` 不落盘，包内日志末条仍是「引擎启动」；脱敏目标**已经达成**（`sk-` / `Bearer` 0 命中，长 token 全为 UUID）⇒ 不该因一个未达成的子项否定整项；需要 prompt 级可观测时，已有更合适的机制（诊断帧，见 D15）。
### Consequence
- 验收记录必须把「脱敏」与「错误行」**分开写**，不得用一个 PASS 覆盖另一个（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8；[FAILURES.md](FAILURES.md) F-008）；开放项登记到 [TODO.md](TODO.md)，不写成「已解决」；「口径收窄」本身也要**显式拍板**，不能由执行者默默调整（→ [AGENTS.md](AGENTS.md) §5.3）；⚠️ `pipocket/issues/INDEX.md:137` 的「口径待拍板」是**本条拍板之前**的记录，已过时。
（来源：`pipocket/issues/ISSUE-073.md:109-119`；`pipocket/issues/INDEX.md:206`；`pipocket/docs/acceptance.md:75`、`:171-177`、`:226`；commit `6718864`（phase-86）；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-20）

---

## 2026-09-29 — compact 诊断面只在私有副本，改动不进仓库
### Decision compact 诊断面（`diagCompactFrames` 落 compact 请求/响应帧 + pi 侧 `compaction*` 生命周期帧）**默认关**；真机验证时**只在私有副本** `F:\workspace\tb86-diag` 里**强制** `_diagFrames = true`，同 `versionCode` 122 覆盖安装到平板；验证完成后**装回正式版**。**该改动不进仓库。**
### Rejected ① 把开关默认值直接改成 `true` 后交付；② 在设置页加 UI 写入入口；③ 只改字段默认值就以为能打开（**不够**：`_diagFrames` 每次启动都被 `engine_args.json` 覆盖）。
### Reason
- 诊断帧会把**原始帧**落盘，属调试能力，默认开会让所有用户的日志体积与隐私面变大；`release` 无 `run-as`，走不了 `run-as cp files/engine_args.json` ⇒ 只能改源码重打包；用**私有副本**而非主干，保证交付物与仓库状态一致。
### Consequence
- 诊断版与交付版**同 versionCode 122 但内容不同** ⇒ 版本归属必须写清；⚠️ **版本双口径（防误判为矛盾）**：`v1.1.9/121` 是同 phase 的**中间产物、从未交付**（phase-86 已删除并升版为 1.1.10/122，以避免「同号不同内容」）。凡引用 ISSUE-069 / ISSUE-075 的版本号，须写明「**观测版 v1.1.9/121 / 交付版 v1.1.10/122**」；`diagCompactFrames` 全仓只出现在 `engine_service.dart` 的两处与契约测试里 ⇒ **设置页没有任何 UI 写入入口**，打开它只能改源码重打包或 `run-as`（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T7）；诊断帧的 frame **先过 `redactLine()` 再落盘**（与常规日志「原文落盘、导出时脱敏」刻意不同）；`engine_log` 轮转出的 `.log.1` **不在导出范围内** ⇒ 调查须事发后尽快导出。
（来源：`pipocket/issues/ISSUE-061.md:148-198`；`pipocket/issues/INDEX.md:194`、`:208`；`pipocket/docs/acceptance.md:98-101`；`pipocket/releases/VERSIONS-v1.1.10.md:11`；`pipocket/docs/progress.md:2286`；`_scratch/standards-reorg/VERIFY-STALE.md` A-14；commit `6718864`（phase-86））

---

## 2026-09-20 — 明令不做（四项）
### Decision 以下四项**明确不做**：① Flutter 层抠包体；② 为 Play 上架改 SAF；③ 多会话并行；④ 远程桥接（已随 D1 降级）。
### Rejected 「顺手做掉」这四项中的任何一项。
### Reason
- **抠包体**：收益 <1MB，而引擎资产占约 90% ⇒ 投入产出比极低；**改 SAF 上架**：当前是**侧载分发**，上架不是目标（且引擎需要真实路径，见 D5）；**多会话并行**：pi 是**单 runtime**，架构上不支持；**远程桥接**：已由 D1 否决。
### Consequence
- 这四项不进 [TODO.md](TODO.md) 的开放项（避免被当成待办）；相关需求再次出现时，先引用本条决策，不要重新评估（→ `pipocket/docs/acceptance.md:231`、`pipocket/issues/INDEX.md:213-214`）；⚠️ 注：`pipocket/README.md:59-72` 的架构图仍画着远程桥接的 WS/REST 链路，属 v1 遗留（→ [LESSONS.md](LESSONS.md) L17）。
（来源：`pipocket/issues/INDEX.md:213-214`；`pipocket/docs/acceptance.md:205`、`:231`；根 `项目记忆.md:830`）

---

## 2026-10-06 — 十文档体系落地工作区根 + 旧文档归档 + 单一权威源
### Decision 按 `standards.txt` 把项目文档体系收敛为**十份文档落在工作区根 `F:\workspace\pi-mobile`**：`AGENTS.md` / `PROJECT.md` / `TODO.md` / `DECISIONS.md` / `MEMORY.md` / `LESSONS.md` / `TROUBLESHOOTING.md` / `FAILURES.md` / `RESEARCH.md` / `CHANGELOG.md`；旧文档移入 `archive/`（内容不改）；`pipocket/` **零改动**；`_scratch/` **只增不删**；**进度只写 `CHANGELOG.md`**（+ `pipocket/docs/progress.md` 过程明细）。
### Rejected ① 继续让进度同时写在根 `项目记忆.md` 与 `pipocket/docs/progress.md`（双源）；② 把十文档放进 `pipocket/` 仓库内；③ 删除旧文档（而非归档）。
### Reason
- **双源漂移已经真实发生**：`progress.md` 表头写 phase-84 / v1.1.7，根记忆停在 phase-76，实际已到 phase-86 / v1.1.10 —— 本次整理就是被它直接触发的（→ [LESSONS.md](LESSONS.md) L16）；`pipocket/` 是代码仓库、有自己的 git 与交付纪律 ⇒ 文档放仓库外才能保证「零改动」可验证；旧文档是**历史证据**，删除会丢失溯源（且用户明确要求归档而非删除）。
### Consequence
- 十份文档**各司其职、互不重复**：踩坑按「以后应该怎么被利用」分类（怎么解决 → TROUBLESHOOTING；学到什么 → LESSONS；导致长期决策 → DECISIONS；该变规则 → AGENTS）；每份文档必须有 `## 规范依据（standards.txt）` 小节，指向 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)（⚠️ 工作区根**没有** `standards.txt` 文件，引用一律用归档相对路径，否则断链）；整理前**必须先做事实审计**（过时/矛盾记录清单），再动笔 —— 本轮由 T1 产出 `_scratch/standards-reorg/VERIFY-STALE.md`（22 条）+ `VERIFY-STALE-ADDENDUM.md`（11 条）；过时记录一律**改写 + 保留「已更正」标注**（不静默抹掉历史）；状态标记统一为**五档带时点**：未修 / 已修 PASS / 已定性非缺陷 / 已证伪 / 不可判定（消灭「待拍板 / 状态不明」这类无时点模糊标记，→ [LESSONS.md](LESSONS.md) L16）。
（来源：`_scratch/standards-reorg/00-SPEC.md`（冻结 SPEC）；`archive/standards-原文-2026-10-06.txt`；`_scratch/standards-reorg/VERIFY-STALE.md` §0 最新事实基线、`VERIFY-STALE-ADDENDUM.md` A-17；根 `AGENTS.md` §5.5；[LESSONS.md](LESSONS.md) L16）

---

## 2026-10-08 — 22 套主题体系实装：Dart 纯数据规格 + 官方双亮度
### Decision 把 `UI-Design-Gemini/` 的 22 套主题方案实装为**运行时可切换**的主题体系：22 套规格落在纯 Dart 数据表
`app/lib/ui/theme_specs.dart`，由 `PiTokens` 投影为 ThemeExtension；官方 21 PiPoC / 22 PiPoG 保留浅/深双变体，
其余 20 套按设计固有亮度固定；组件特效用 token + 少量 painter（渐变画布/签名纹理/磨砂面板）表达。
### Rejected ① 用 C/C++/C# 重写主题层（用户提问「能否底层实现给应用减负」）；② 为 22 套各做一套页面结构；
③ 给其余 20 套自动派生浅/深变体；④ 本轮实现 MCP UI（受 ISSUE-079 阻塞）。
### Reason
- 主题是纯数据（颜色/圆角/字体/阴影常量），**换语言不减 APK 体积**——体积大头是内嵌引擎资产（libnode/pi/npm）；
  原生实现只会引入 JNI/FFI、丢失热重载与纯 Dart 可测性（用户减负诉求的真正杠杆是资产瘦身，见 TODO C6）；
- 22 套共用同一页面结构（主索引 §2），差异集中在视觉令牌与签名特效 ⇒ 数据驱动是最小实现；
- 设计只为官方两套定义了双亮度，其余 20 套是固定亮度设计 ⇒ 自动派生变体会伪造设计未定义的产物；
- MCP UI 的硬前置（pi 0.87.1 无 `mcp.json`）不满足，建死 UI 违反「不做没要求/不可用功能」。
### Consequence
- 新增/调整主题只改 `theme_specs.dart`（+ tokens 投影）；页面不再散落风格 if-else（`isWarm`/`PiStyle` 二分已清零）；
- `theme_specs_test`（纯 Dart，26 断言）锁 22 套完整性/对比度/亮度一致/默认映射/旧键迁移（warm→21、cool→22）；
- 主题选择器在 `ui/theme_picker.dart`；特效层在 `ui/theme_effects.dart`；逐主题像素级还原不承诺，
  按「令牌级 + 签名特效」验收（残余见根 [TODO.md](TODO.md) A11）；
- MCP 三页（ISSUE-080）曾挂 ISSUE-079 阻塞；**2026-10-09 更正：阻塞已随 D19 与 v1.1.12 解除**（MCP UI 首版已落地，残余见 [TODO.md](TODO.md) A12/B11）。

（来源：`UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md:3-9,98-108`；`pipocket/app/lib/ui/theme_specs.dart`；
`pipocket/app/lib/ui/tokens.dart`；用户 2026-10-08 拍板；构建/测试证据见根 `CHANGELOG.md` 2026-10-08 条）

---

## 2026-10-08 — MCP 管理走一次性 CLI 通道 + 项目级只读 + OAuth 只复制 URL
### Decision ISSUE-080 首版：MCP 服务器管理复用 pi 1.0.4 内建 `pi mcp` 命令，经 App 的**一次性 CLI 通道**
（`EngineService.runCli`）执行 `list/add/remove/login/logout`；UI 只写**全局** `pihome/mcp.json`，
项目级 `.pi/mcp.json` **只读展示**；OAuth 首版 = 复制授权 URL（并由 pi 自身尝试拉起浏览器），不做设备流。
### Rejected ① 走 RPC 内建命令 `/mcp`（要先发 prompt 由扩展消费 `disposition=handled`，链路长且依赖命令表缓存）；
② App 直接读写 mcp.json 文件；③ 首版写项目级 `.pi/mcp.json`；④ 自研 OAuth 回调 / 内嵌浏览器。
### Reason
- `pi mcp` 是**一次性命令**，正配 App 既有的 CLI 通道（[AGENTS.md](AGENTS.md) §5.1「两条执行通道刻意分开」）；
  RPC 是常驻会话帧通道，混用会污染帧解析（项目已有教训）；
- 直接写文件会绕过 pi 的字段语义收敛点（exposure / oauth 字段由 pi 定义），引擎一升级即漂移；CLI 是官方入口；
- 项目级文件属用户工作区，误写会污染仓库/项目配置 —— 用户 2026-10-08 拍板首版只读；
- 沙盒无桌面浏览器、`am` CLI 被系统拒（项目内已有记录）⇒ 完整 OAuth 设备流不可达，复制 URL 是可达兜底。
### Consequence
- MCP UI 的每个动作 = 一次 CLI 调用，失败时**原始 stdout/stderr 直接展示**（不加工诊断依据）；
- 变更写入 `mcp.json`，pi 在**会话启动时**读取 ⇒ UI 明确提示「重启引擎生效」；
- 暴露模式（codemode/deferred/direct/hidden）由 UI 下拉直传 CLI；「启停」首版用 `hidden`（不暴露）表达，
  进程级启停留待 pi 的 `/mcp` 通道（登记 [TODO.md](TODO.md) B11）；
- ⚠️ **部分修订（2026-10-09，见 D23）**：本条的 Rejected ②「App 直接读写 mcp.json 文件」与「一律走 CLI」
  **对既有服务器的 `exposure`/`toolExposure` 编辑不再成立**（CLI 无 `--tool-exposure`、`add` 同名整体替换条目、
  `list --json` 读不回配置）⇒ 该场景改为**直读写全局 `mcp.json`**；`add/remove/login/logout` 仍走 CLI，
  项目级只读不变。
- 解析与参数构造抽到纯 Dart `pipocket/app/lib/mcp_config.dart`，由 `mcp_config_test` 覆盖
  （本机 `flutter test` 起不来，逻辑测试走纯 dart，见 [MEMORY.md](MEMORY.md)）。

（来源：`pi mcp --help`（1.0.4 实测，2026-10-08）；用户 2026-10-08 拍板；根 `CHANGELOG.md` 2026-10-08 二期；
`pipocket/releases/VERSIONS-v1.1.12.md`）

---

## 2026-10-08 — 主题「组件级签名层」+ 真实数据纪律
### Decision 22 套主题的差异**必须落到组件形态**，而不只是颜色令牌：新增 `ui/theme_signature.dart`
（`PiSignatureStrip` + `PiFacts`），用 18 种签名形态（bento/swiss/glass/brutal/giant/flat/elev/soft/oled/
hero/glossy/chapter/kpi/dense/memphis/win95/vu/mono）映射 22 套主题，接入引擎栏签名板与手机设置页顶部；
**所有数字取自真实运行态**（pi 版本 / 工具数 / MCP / 会话 / 自检 / 引擎状态），设计稿里的演示遥测
（`18.4%` 升降、`28 次`、`0.18ms`、`+1.7dB`）**一律不落实现**——趋势改为真实阈值下的 GROW/WATCH/ACT 标签。
### Rejected ① 继续以「令牌 + 背景特效」交付并宣称主题已实装；② 按设计稿把演示遥测直接写进 UI（好看但造假）；
③ 为 22 套各写一套独立页面（重复代码、维护不可控）。
### Reason
- 用户在验收中指出「UI 与设计方案存在大量错误」——根因是**把 §2 的组件级要求排除在验收之外**（范围收缩），
  令牌级实装无法表达 Win95 标题栏 / VU 表头 / 便当模块这类「视觉签名」；
- 本项目已有硬纪律：**伪造遥测 = 欺骗用户**（theme board 早就确立「真实数据，不伪造」）；
  设计稿里的百分比/次数是示意值，落实现即造假；
- 22 套主题共用同一页面结构 ⇒ 形态用**枚举 + 参数化模块**表达（一套代码映射 22 主题），
  比 22 套页面更可控，也与 D18「数据驱动」一致。
### Consequence
- 主题差异从此有**三层**：令牌（D18）→ 背景/纹理（phase-87）→ 组件签名（本决策）；
- 新增主题只需在 `piSignatureByTheme` 登记形态（未登记回退 flat），不改页面；
- 设计稿的示意数字**永远不落实现**，缺口以「真实数据 + 阈值标签」表达；本纪律同样适用于 220 张渲染图走查；
- 残余（220 张渲染图逐张比对、其余 15 形态逐套截图）登记 [TODO.md](TODO.md) A13。

（来源：用户 2026-10-08 验收反馈；`UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md` §一/§二；
`pipocket/releases/VERSIONS-v1.1.13.md`；`pipocket/docs/progress.md` phase-89）
---

## 2026-10-09 — 设计稿与实现冲突时的三条口径（主题面）

### Decision
1. **同一元素在多套稿里给出的值不一致时，按「多数派」改**（本轮案例：composer 输入框底色 ——
   12 套审计 canvas 7 / input 3 / card 1 ⇒ 改 canvas）。
2. **稿里不存在、但承载真实功能的元素，保留实现**（本轮案例：会话栏「工作区 · <cwd>」分组表头 ——
   稿中不存在，但它是「按工作区分组」的唯一视觉载体 ⇒ **保留**）。
3. **稿里有、实现没有的纯视觉装饰，按稿补**（本轮案例：工具卡「入参」条实底 ——
   稿 8 套审计 06/07/08/09/21 逐字节 = 各套 codeBg ⇒ 全主题上 codeBg）。

### Rejected
- 「少数派稿也逐套特判」：会引入套级字段与分支，收益仅 1–3 套且彼此口径不同（05 白 / 06 近 input / 08 card）。
- 「稿里没有就一律删」：会删掉分组语义（决定 2），把可用性换成像素对齐。
- 「没有 MCP 端点就用官方主题凑验证」：官方主题本就走 codeBg 分支，**不能**证实/证伪本次改动 ⇒ 记为未验证而非伪 PASS。

### Reason
三套稿是**各自独立生成**的 mock：同一元素的值跨套漂移是常态（本轮亦因此产生过一次假缺陷，见 [LESSONS.md](LESSONS.md) L28）。
需要一个**可复算**的裁决口径，避免每次过套都临时拍脑袋；同时必须把「像素对齐」与「功能保留」的冲突显式化。

### Consequence
- 口径统一为「多数派 + 功能保留 + 装饰补全」，后续过套按此执行；偏离需用户拍板（本轮决定 1/2/3 均来自用户 2026-10-09 指令）。
- **代价已知且记录**：决定 1 让 05（稿白底）产生 Δ15；决定 3 目前**无 MCP 端点 ⇒ 未验证**（判据见
  pipocket/releases/VERSIONS-v1.1.67.md §5）。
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

---

## D21 —— UI 冻结：手机侧两处设计差异接受为既定取舍（2026-10-09）

### 背景

手机侧（OPPO PMA110，`pipoc_phone_*` 稿 360×792）逐元素比对后余下两处与稿的差异：
**P-1** 手机 composer pill 外高（稿 37 dp / 机 47 dp，已由 52 dp 收敛）、
**P-3** 手机页头密度（两行中心距 38.5 dp vs 稿 19 dp，总占位 74 vs 37 dp）。

### Decision（用户 2026-10-09 拍板：**两项都选 (a)**）

1. **P-1 接受**：维持 47 dp。理由：再压到 37 dp 必须强制固定高（缩圆钮到 27 dp 或裁切文字），
   会破坏 **44 dp 触控目标**；保真让位于可用性。
2. **P-3 接受**：维持现页头密度。理由：手机页头含系统状态栏避让 + 两行语义（标题/路径/团队 + 模型/思考/指标），
   稿的紧凑版未考虑安全区；收紧会牺牲可点区与可读性。

### Impact

- 这两项**不再是「未修缺陷」**，而是**登记在案的既定取舍**（本文件 + [TODO.md](TODO.md) 同步）；
- 手机侧「可比范围内无未解释差异」判据据此成立 ⇒ **UI 正式冻结**（冻结基线 = **v1.1.75 / 187**，代码 HEAD `8b06297`）；
- 后续主题/签名层只做「不改令牌语义」的增量；新功能可在此基线上落地。
- **Rejected**：为贴稿而牺牲触控目标/安全区，或引入「手机专属覆盖」新机制（新机制成本 > 收益）。

---

## D22 —— 合并为单 App：PiPoC / PiPoG 双包 → 单包（2026-10-09）

### 背景
v1.1.0（phase-72~74）起为「双风格双 App」：`com.pipocket.pipoc`（暖白）/ `com.pipocket.pipog`（深色），
两个独立 APK、**数据各自独立**、可同时安装。2026-10-09 用户指令：「PiPoC和PiPoG合并为一个应用」。

### Decision（用户 2026-10-09 拍板，含三项子选择）
1. **合并为单 App**：删 Gradle 双 flavor；`applicationId` 固定 **`com.pipocket.pipoc`**（老 PiPoC 用户可覆盖升级、数据保留）；
2. **默认主题固定 21 PiPoC（暖白）**——22 套主题**仍运行时可切换**（22 = PiPoG 深色），双风格体验不丢；
3. **旧数据不迁移**（凭证需重录；会话/工作区留在旧 App）。

### Rejected
- **新包名 `com.pipocket.pipocket`**：语义最干净，但两个旧 App 的用户都要重装 + 重录凭证；
- **沿用 `com.pipocket.pipog`**：会让暖白主线用户（多数）承担重装成本；
- **凭证/数据自动迁移**：Android 私有目录互不可读（release 无 `run-as`），且「界面永不回显 API Key」（[PROJECT.md](PROJECT.md) §1）⇒ 无合规通道；
- **删掉 22 套主题中的官方两套**：合并只改打包方式，不动主题体系（D18/D20）。

### Reason
- 双风格**早已由运行时主题体系承载**（21/22 就是 PiPoC/PiPoG，D18）；两个 APK 只是把「默认主题」写进了包名；
- 单包 ⇒ 一次构建、一份产物、一套交付记录，构建与交付成本减半；用户换风格不再需要重装；
- 数据隔离是**包名隔离的副作用**而非产品目标，合并代价（PiPoG 老用户重装）小于长期双包维护成本。

### Consequence
- **v1.2.0 / 189**（phase-118）为合并版；构建**不再带 `--flavor`**（[AGENTS.md](AGENTS.md) §5.2 与 [MEMORY.md](MEMORY.md) §5 已同步）；
- 应用标签由 flavor 提供的 `PiPoC`/`PiPoG` 改为 **`PiPocket`**（`app/android/app/src/main/res/values/strings.xml`）；
- 平板上的旧 `com.pipocket.pipog`（v1.1.59）**不再交付**，是否卸载由用户决定；
- 未验证（如实）：手机侧装机（PMA110 本轮未接入）；「默认主题固定 21」的**全新安装**对照（本机为覆盖升级、数据保留）。
  > 已更正（2026-10-11）：**手机侧装机已完成**（PMA110 `3B1647011PA00000` 覆盖安装 v1.2.36/225，数据保留、主题 21 生效；
  > 证据 `_scratch/phone-closeout-2026-10-10/README.md` §1/§10）；「全新安装对照」仍未做。
- 证据：`_scratch/merge-v1.2.0-2026-10-09/README.md`；`pipocket/releases/VERSIONS-v1.2.0.md`。

---

## D23 —— MCP 暴露配置**直读写 `pihome/mcp.json`**（修订 D19；2026-10-09）

### 背景
D19（2026-10-08，MCP UI 首版）把「App 直接读写 mcp.json 文件」列为 **Rejected**，理由 =「会绕过 pi 的字段语义收敛点，
引擎一升级即漂移」，首版一律走 `pi mcp` 一次性 CLI。ISSUE-082（F2）要做「既有服务器的 exposure + `toolExposure` 编辑」
时三条实证把这条路堵死（全部本机解包 `pi.tgz` 回源，证据 `_scratch/pi-dist-inspect-2026-10-09/`）：

| # | 事实 | 出处 |
|---|---|---|
| 1 | CLI **没有** `--tool-exposure` 选项（`toolExposure` 无命令面入口） | `dist/extensions/mcp/cli.js:212-225` |
| 2 | `pi mcp add <同名>` **整体替换**该条目（不是合并）；App 的 `add()` 不回填 command/url/args/env/headers/description ⇒ 改 exposure 走 CLI 会**丢配置** | `dist/extensions/mcp/config.js:152-162`；`mcp_manager.dart:55-74` |
| 3 | `pi mcp list --json` 的 `toolExposure` 是**从「已连接工具的生效暴露」反推**的覆盖项（连接失败即无该字段）⇒ **读不回**用户配置 | `dist/extensions/mcp/cli.js:369-376` |

真机实验同向：`--exposure model-only` 被拒（MCP 只有 4 级）、手写 `toolExposure` 被静默接受但不回显
（`_scratch/mcp-exposure-probe-2026-10-09/`）。

### Decision（2026-10-09，随 F2 落地）
**MCP 暴露相关的读写改为直读/直写 `<pihome>/mcp.json`**，并把风险控制写进代码：
① **只写 pi 定义的 4 个值**（`codemode`/`deferred`/`direct`/`hidden`，含 `codemode-deferred` 别名归一），写前校验，
非法值**抛错且不落盘**（pi 侧非法值会让整条服务器被跳过并记 `errors`）；
② **不发明字段语义**：写回行为逐条对齐 pi 自身写入口 `updateMcpServerConfig`（`config.js:123-147`）——
`codemode` 写**非覆盖型**条目 ⇒ **删键**（回默认）、保留原缩进与末尾换行（`:181-193`）；
③ **解析闸门**：坏 JSON / `mcpServers` 非对象 / 服务器不存在 / `toolExposure` 结构坏 ⇒ **拒绝写**；
④ 归口 `SettingsManager`（[AGENTS.md](AGENTS.md) §5.1），**只写全局文件**；项目级 `.pi/mcp.json` 仍**只读**（D19 该部分不变）；
⑤ 有项目级覆盖（`pi mcp list --json` 的 `override` 字段）或项目级服务器 ⇒ UI **禁用编辑并写明原因**。

### Rejected
- **改造 `pi mcp add` 以「读全量字段再原样重写」**：CLI 无法表达 `enabled`/`timeout`/`oauth`/`auth`/`type`，
  仍会丢字段，且把数据丢失风险留在命令面；
- **只做展示、不做编辑**（放弃 F2 的一半范围）：用户明确选定 F2，且 `toolExposure` 无任何其他入口；
- **写项目级 `.pi/mcp.json`**：首版只读是用户拍板（D19），本项不扩权。

### Reason
- 结论不是「CLI 不好」，而是「**CLI 的能力边界覆盖不到 `toolExposure`**」——把 D19 的「一律走 CLI」修正为
  「**命令面能表达的走 CLI（add/remove/login/logout），配置面独有的走文件（exposure/toolExposure）**」；
- D19 担心的「绕过语义收敛点」用**对齐 pi 自身写回语义 + 只写合法值 + 解析失败拒绝**来对冲；
  代价（引擎升级若改 schema 需回扫本项）**如实登记**；
- 证据优先于旧结论：三条实证可复现（`_scratch/pi-dist-inspect-2026-10-09/`），不是猜测。

### Consequence
- `mcp_config.dart` 增 `McpFileEntry`/`mcpFileEntries`/`setMcpExposureIn`/`setMcpToolExposureIn`（纯函数，44 断言覆盖）；
  `settings_manager.dart` 增 `readMcpText`/`mcpEntries`/`setMcpExposure`/`setMcpToolExposure`；
  `ui/mcp_page.dart` 卡片「暴露策略」行可点 ⇒ 抽屉（服务器级 4 级 + 工具级覆盖增改删），保存后**重启引擎生效**；
- 真机验证（**v1.2.1 / 190**）：改 `deferred` + 覆盖 `special_tool=hidden` ⇒ **`pi mcp list --json` 回显
  `"exposure": "deferred"` 且 `"errors": []`**（pi 自身加载器 = 独立判据）、重启后持久；
- 未验证（如实）：`toolExposure` 的**生效**暴露（需可连接的 MCP 端点）、含 `*` 匹配式的真机匹配行为
  —— 登记 [pipocket/issues/ISSUE-082.md](pipocket/issues/ISSUE-082.md) §6；
- 维护提示：**pi 换代后须回扫** `core/mcp-servers.js` 的 `MCP_EXPOSURES` / `getMcpToolExposure` 与
  `extensions/mcp/config.js` 的 `updateMcpServerConfig` 语义是否变化（本项直接依赖它们）。
- 证据：`_scratch/mcp-exposure-probe-2026-10-09/`、`_scratch/pi-dist-inspect-2026-10-09/`、
  `_scratch/f2-verify-2026-10-09/`；`pipocket/releases/VERSIONS-v1.2.1.md`。

---

## D24 —— 实底强调块统一（π logo / 模型键 / 状态徽标）+ 官方 PiPoG 暗变体的单色胶囊（2026-10-10，v1.2.14）

**背景（FACT）**：平板收口轮逐套比对发现，稿里 **π logo / 模型键 / 引擎栏『运行中』徽标 / 工具卡『执行成功』徽标**
是**同一套「该套 `accent` 实底 + 对比字」语义**（官方 PiPoG = 白底黑字）；实现里模型键用了 `accent`，
两个徽标却走 `okSoft/ok` 的「语义绿」。稿侧 22 套 `*_tablet_wide_4pane.png` 扫描：徽标 **19 套 = 该套 `accent`**
（04 `#FFDE59`、15 `#606C38` 为套内专色；22 = 白底）；工具卡徽标 4/4 抽检命中。22 暗稿的**模型键**为白底黑字、
**次级胶囊（思考/上下文/金额/条数）**为中性 `#383838`。

**决策**（用户 2026-10-10 拍板「按稿改」，含追加批准的工具卡徽标；徽标文案保持「运行中」不随稿的「运行时」）：

1. **三处实底强调块统一走 `PiTokens.brandBg/brandFg`**（该对 getter 语义从「π logo」扩为「π logo / 模型键 / 状态徽标」）：
   非官方主题 = `accent` + `accentContrast`（`brandFg` 与既有 `btnText` 等价）；官方 PiPoG = 白底 + `#0D0D0D`。
   失败态徽标仍用 `errText/errBg`（无稿，不动）。
2. **次级胶囊新增 `PiTokens.chipBg`**：`spec.id == 'pipog' && dark` ⇒ `#383838`（稿值），其余 ⇒ `accentSoft`。
   **亮变体无稿 ⇒ 不跟随**（保持原语义）。
3. **不变量（必须成立）**：非 pipog 主题 `brandBg == accent`、`brandFg == btnText`、`chipBg == accentSoft`
   ⇒ **其余 20 套取值逐字节不变**（真机抽检 19/21 Δ0、20 Δ1–7）。

**与既有决策的关系**：不动 D18（令牌体系）与 D21（UI 冻结：只做「不改令牌语义」的增量）——
本决策改的是**组件的取色来源**，令牌语义与取值未变；04/15 的套内专色**不新增机制**（残差 Δ89/Δ22 登记为已知）。

**代价 / 残留**：① 04、15 的徽标仍非稿的专色（残差 Δ89/Δ22）；② 22 亮变体的模型键随之变白底黑字（无稿可依，
标注「与 `brandBg` 定义一致」）；③ 引擎栏徽标在 `EngineStatus.stopped/crashed` 时仍走中性 `bgSoft`（未改）。

---

## D25 —— 切换会话必须同步工作区（2026-10-10，v1.2.15；用户拍板）

**背景（FACT）**：pi 的 `switch_session` 会采用**目标会话文件头行的 `cwd`** 重建 runtime
（与 `enterWorkspace` 的既有注释同源：`core/session-manager.js` 语义，见 `session_manager.dart:355-393`）。
而 App 侧 `sessions_page._continue → SessionManager.switchSession` 此前**只发 RPC**、不同步 `WorkspaceManager.currentPath()` /
`EngineService.cwdOverride` ⇒ 聊天页头（读 `cwdOverride`）与引擎实际 cwd 可能不一致；
同期发现的**引擎栏「工作区」卡**（读 `_ws.currentPath()`）在跨工作区操作后还会保留启动时旧值，**重启 App 才正确**。

**决策（用户 2026-10-10：「解决现有，问题切换会话应同步工作区」）**：

1. **切会话即同步工作区**：`SessionManager.switchSession()` 在**成功位校验之后**、`sessionChanged++` **之前**调用
   `_syncWorkspaceForSession(path)`：读目标会话头行 `cwd`，按**纯函数** `session_files.workspaceToSync(headerCwd, currentPath)`
   判据（缺失/全空白/与当前逐字相同 ⇒ `null` = 不动）写 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride` + `_enteredPath`。
   ⇒ 与 `/import`、`enterWorkspace`（`/cd`、GUI 按钮）**同一口径**；页面层**不得**各自写工作区（避免双写分叉）。
2. **卡片随之刷新**：`ui/engine_page.dart` 订阅 `sessionChanged`（`attach/detach` 成对），新增 `refreshWorkspace()`
   只重取「工作区 + 该工作区会话数」，整页 `refresh()` 复用它。
3. **回执口径**：`importSessionFile` 的「（已同步）」判据改用**切换前**的工作区（否则新逻辑会让标记永远不显示），并保留一次幂等兜底。

**代价 / 残留**：① 引擎**进程实际 cwd** 仍无零成本回读手段（判据 = App 侧两处 UI 一致 + pi 采用目标头行 cwd 的既有结论）；
② `renameSession`（切过去改名再切回）在跨工作区场景会**瞬时切两次**工作区，未构造真机样本；
③ 显式 `/cd` 到某目录后，若再点开**别的工作区**的会话，工作区会跟着会话走 —— 这是本决策的**预期行为**（用户拍板）。


## D24（2026-10-10）A8：工作区「单目录授权」用 **SAF 选目录 → 拷贝进 App 专属目录**，不改成内容 URI

- **背景**：用户要求「A8 尝试其他实现办法」（原诉求 = 免「所有文件访问」也能用任意目录）。
- **事实约束（FACT）**：工作区必须是**真实文件系统路径** —— 引擎是 App 的子进程、做裸 FS I/O；
  SAF 的内容 URI + 一次性授权对 `open()`/`spawn` **无效**（`lib/dir_picker.dart:3-11`，v1.2.24 已判定「按字面不可行」）。
- **决策**：保留 all-files 路径（任意目录、实时读写）；**另加**免权限替代 —— SAF 选目录后**一次性拷贝**到
  `<appExternal>/imported/<名>/` 并把它设为工作区（v1.2.30 / 219）。
- **代价（已在 UI 明示）**：不与源目录同步、占双份磁盘、大目录耗时、上限 5000 文件、同名整目录替换。
- **被否方案**：① 把内容 URI 直接当工作区（引擎读不了）；② 工作区 I/O 全面走 SAF + 私有副本（破坏「与在该目录新开 pi 等价」语义，AGENTS §5.1）。

---

## D26（2026-10-11）团队协作（`pi-subagents`）落地范围 = **L1 前台委派 + L2 团队页**；L3 不做（修订 R17）

- **背景**：用户提问「本机已装 `pi-subagents`，探查能否在本项目实现真正的团队协作」，随后**拍板 B**（A 的最小可用 + 团队页）。
- **事实（FACT，R18 实测）**：① 前台子代理 = 父 pi 进程**同进程内**的 `AgentSession`（`child-session.js:9-17`）；
  ② `--mode rpc`（App 通道）下 `get_commands` 返回 **19 条命令（17 subagent）**，`/subagents-doctor` 经 RPC 执行成功且**零模型调用**；
  ③ App 侧现成面：`get_commands` 命令转发 + `extension_ui.dart:165-192` 的 `setWidget` 渲染；
  ④ 后台异步需 `spawn("node")` + 宿主 `node_modules` 下 6 个 peer 包（App 的 pi-apk 无 `node_modules`）+ 上游只验证 Linux x64；
  worktree 隔离需 git（沙盒无 git，ISSUE-047）。
- **决策**：放开 **L1**（同进程前台委派：scout/reviewer/oracle/worker 等，共享 cwd 单写者）与 **L2**（App 团队运行态页）；
  **L3**（后台/异步 runner、worktree 隔离、外部 CLI 代理、FleetView/tmux 等 TUI 面）**不做**。
  L1 **不属于** D16 ③「多会话并行」——它是单引擎、单前台会话内部的子会话（D16 ③ 针对的是 App 侧多会话并行形态）。
- **被否方案**：① 维持 R17「不装」（与用户诉求冲突）；② 一步做到 L3（Android 三重硬阻塞，且上游未覆盖 Android）；
  ③ 先升引擎到 1.1.x 再说（无必要：新资产已能加载 `pi-subagents@0.77.0`，见 `pi104_jiti_experiment.md`/预演）。
- **代价与约束**：子代理按设计消耗**真实 token** ⇒ 移动端必须有**成本提示 + 上限**（fan-out 默认 64、spawn budget 默认 unlimited，均需收紧）；
  L2 需新增 UI 入口（属 UI 冻结的**增量入口**例外，只加不改令牌语义）；扩展=可执行代码、与引擎同权限（R17 §3 安全口径不变，安装确认框已有安全提示）。
- **前置（已完成）**：ISSUE-098 修复（v1.2.37 / 226，assetVersion 8）—— 扩展加载不再崩溃；真机验证见 acceptance §56。
- **下一步**：阶段 1 = App 内 `pi install npm:pi-subagents` → 零成本 `/subagents-doctor`、`/subagents-models` → 1 次真实 `scout`；
  阶段 3 = 团队页（运行态列表 / 结果卡 / 成本 / 停止与 steer）。
- （来源：`RESEARCH.md` **R18**；`_scratch/pi-subagents-recon-2026-10-11/README.md`；`pipocket/releases/VERSIONS-v1.2.37.md`；用户 2026-10-11 拍板 B）
- **阶段 2 补充（2026-10-11，无版本变更）**：移动端口径固化**不改 APK**，落**工作区项目作用域文件**——
  `.pi/agents/*.md`（builtin + `async: false`）、`AGENTS.md`（先激活 `subagents_enable` 再 `subagent({async:false})` + 成本护栏）、
  `.pi/settings.json`（`thinking=false` + `modelScope.agents.<name>.allow=["inherit"]`）。
  理由（FACT）：`async` 只能来自 frontmatter/入参；`asyncByDefault`/`toolActivation`/spawn caps 在**私有扩展 config**（设备不可写）。
  验收：普通说法即委派成功（`subagent 执行成功`，`$0.01 / 3 步`）；反例（跳过激活自己干）= `$0.06 / 377.5k tok / 31 步`。
  残余：全局 spawn/fan-out 上限仍无法从项目侧硬收紧（需 App 支持写扩展 config —— 候选）。证据 `_scratch/pi-subagents-stage2-2026-10-11/`；验收 §58。
- **阶段 3 补充（2026-10-11，v1.2.39 / 228）**：团队页**数据面 = `subagent` 工具卡**（`args`/`output`/`seconds`/状态位）。
  理由（FACT）：pi 1.0.4 的 RPC 不回吐扩展命令文本；扩展 run artifacts 在 App 私有路径且格式随版本变；
  `setWidget` 载荷为空。实现 = 纯逻辑 `team_runs.dart` + `team_runs_test.dart`（23 断言）+ 既有团队面板增量（委派运行/结果/成本 + 边界说明）。
  **不做**（如实登记）：steer（前台同步运行下无意义；异步在 Android 不可用）、per-run 子会话费用拆分、跨会话运行聚合。
  证据 `_scratch/pi-subagents-stage3-2026-10-11/`；交付 `releases/VERSIONS-v1.2.39.md`；验收 §59。

### D27 后台/异步子代理解禁：符号链接垫片 + App 私有 run 目录数据面（2026-10-11，**v1.2.43 / 232**）

- **背景（FACT）**：D26 把「L3 后台/异步」列为**不做**，理由是 `spawn node EACCES`（Android 无 `node` 可执行）。
  本轮零成本探针证明这**可绕过**：SELinux 拦的是 `app_data_file` 的 exec，而**符号链接指向 APK 原生库目录**的
  `libnode.so` 可以 exec（内核按**目标 inode 的标签**判权限，实测 `node -e` / `node <script.js>` / 走 PATH 全通）。
- **决策**：
  1. **App 侧固化垫片**（`engine_service.dart::_ensureNodeShim`）：引擎启动前建 `<support>/bin/{node,nodejs}`
     → `<nativeDir>/libnode.so`（目标不一致自动重建，App 升级换 lib 路径已验证），并给引擎/CLI env 注入 `PATH=<support>/bin:…`。
     不改 pi、不改 pi-subagents。与既有 bash 函数垫片互补（函数只覆盖 shell）。
  2. **不装宿主 npm 包**：`piPackageRoot` 已解析到 App 自带的 `<support>/pi-apk`（name 匹配、peer 别名 missing=0）。
  3. **后台运行的数据面 = App 直接读私有 run 目录**（`<cache>/pi-subagents-uid-*/async-subagent-runs/<id>/`），
     不依赖 RPC 回吐（pi 1.0.4 不回吐扩展文本）。
  4. **停止/steer 走扩展斜杠命令**（`/subagents-stop <id>`、`/subagents-steer <id> <msg>`）⇒ 团队页按钮**零模型调用**。
  5. **状态判定以「人类可读日志的 Ended/Duration」为准**；`process-terminal.json` 的 `unknown` 视为**仍在运行**
     （它早期就会写，据此判失败会让「运行中」行与按钮不可达 —— 真机踩过并修正）。
- **代价/边界（UNKNOWN）**：后台运行与前台一样计费；App 未做后台完成主动通知（靠 `bg_wait` 回收）；
  per-run 费用拆分未做；停止/steer 的**效果**尚未按 runId 逐份取证（下一轮）。
- 证据：`_scratch/pi-subagents-async-2026-10-11/`；交付 `pipocket/releases/VERSIONS-v1.2.43.md`；验收 §60；教训 L65。

### D28 模型选择要固化：App 写 pi 的 `settings.json`（2026-10-11，**v1.2.49 / 238** —— 历史交付时点；> 已更正（2026-10-12）：原「当前交付 = v1.3.0 / 240」为写作时的当前值，**现行交付见 [PROJECT.md](PROJECT.md)**；用户拍板「需要固化」）

- **背景（FACT，回源 pi dist）**：RPC `set_model` → `session.setModel(model)` **没带 `{persist:true}`**
  （`pi-apk/dist/modes/rpc/rpc-mode.js:371`；持久化分支见 `dist/core/agent-session.js:1944-1952`）⇒ 默认模型从不落盘；
  pi 读取的默认值是 `<agentDir>/settings.json` 的 `defaultProvider` + `defaultModel`
  （`dist/core/settings-manager.js:99,506-523`）。真机现象 = 选完模型、重启 App/引擎即回到旧默认（v1.2.48 复现）。
- **决策**：App 侧在用户**显式选择**模型后，用 `SettingsManager.writeSettings(...)` 合并写回这两个顶层键
  （AGENTS §5.1：配置写入必须走 SettingsManager）；不做「引擎启动后再补一发 set_model」的兜底（多一条时序，且不解决持久化根因）。
- **判据**：选 flash → `am force-stop` → 重启 ⇒ 芯片与引擎就绪行仍为 flash（已真机 PASS，截图 `211`）。
- 证据 `_scratch/model-persist-2026-10-11/`；交付 `pipocket/releases/VERSIONS-v1.2.49.md`；验收 §62。

### D29 中止一轮后**保持现状**：不保留被丢弃的部分消息（2026-10-11，**v1.2.49**，用户拍板「保持现状」）> **已被 D31 修订（2026-10-20，v1.4.2）：用户改口径为「半截内容 + 提示」并存。**

- **背景（FACT）**：用户中止一轮时 pi 以 `errorMessage`（`This operation was aborted`）结束该轮；
  `chat_reducer.dart:553-573` 在失败/中止的 `message_end` 上**先 `msgs.removeLast()` 再只放一个错误块** ⇒
  中止轮的部分内容（含运行中的工具卡）被丢弃 ⇒ 灰「已中止」徽标**不可达**（7 次真机 + 截图 `181/182/201`）。
- **决策**：**保持现状** —— 中止后只显示中止提示（`⚠ 已中止 / 已按你的要求中止…`），不改 reducer 的替换语义。
  理由：现状语义清晰（该轮没有可用回复，提示用户可重发），且改动会引入「部分消息 + 提示」并存的新渲染分支（收益低、回归面大）。
- **保留**：`markRunningToolsAborted` 及其 4 条单测（中止瞬间的即时反馈仍然正确）。
- **若日后要改**：在 `message_end` 的 failed 分支里保留 partial 消息（不 `removeLast`）并追加错误块 —— 代价是要处理
  「部分 assistant 消息 + 错误块」的排版与滚动锚点，需重新过一遍中止相关真机用例。
- 证据 `_scratch/pi-subagents-todo-2026-10-11/`；验收 §61 第 7 行；教训 L67。

### D30 SAF 上架合规：工作区固定 App 专属外部目录 + 系统文件夹**单向导入** + 导出统一「另存为」（2026-10-20，**v1.4.2 / 251**）

- **背景（FACT）**：Google Play 对「全盘/任意路径读写」收紧，`MANAGE_EXTERNAL_STORAGE` 与 `WRITE_EXTERNAL_STORAGE` 在 targetSdk 36 下不再适合
  「用户自选任意目录当工作区」；而 pi 引擎按**真实文件路径**读写工作区，不能直接吃 `content://` URI。
- **决策**：
  1. **工作区根固定为 App 专属外部目录** `/storage/emulated/0/Android/data/com.pipocket.pipoc/files`（`WorkspaceManager.defaultPath()`）；
     App 卸载即随包清理，不需要任何存储权限。
  2. **手机里其他目录 = 一次性拷贝进来**：`ACTION_OPEN_DOCUMENT_TREE` 选源目录 → 原生
     `DocumentsContract.getTreeDocumentId` / `buildChildDocumentsUriUsingTree` 递归拷贝到
     `<appExternal>/imported/<源目录名>/`（`MainActivity.kt:302-325`）。**单向**，不回写源目录。
  3. **导出统一走 `ACTION_CREATE_DOCUMENT`**：诊断包（引擎页日志卡）与聊天 HTML 都调用
     `WorkspaceManager.saveFileViaSaf()`，由系统「另存为」让用户选位置（`MainActivity.kt:174-186`）。
     不再向 `Download/` 等公共目录直写。
  4. **旧工作区迁移**：启动校验失败 ⇒ 切 `defaultPath()` 并 `markLegacyPath(saved)`，引擎页显示黄色提示；
     用户经「更换工作区…」重新 `enterWorkspace()` 后清除标记。
- **代价/边界（FACT/UNKNOWN）**：① 系统文件夹只能单向导入（导入后源目录变更不同步）；② HyperOS 3.0 / Android 16 的 DocumentsUI
  **禁止把内部存储根或任意文件夹授权给第三方**（「为保护您的隐私，请选择其他文件夹」），实测 Termux provider 可选 ⇒
  该限制属系统策略，不是 App 缺陷，但会让部分用户无法从内部存储导入（UNKNOWN：其他 ROM 行为是否相同，缺多机型证据）；
  ③ 导入大目录受 `MAX_FILES=5000` 上限保护；④ Play 控制台的 Data safety / FGS 声明仍需人工填写（见 TODO §0）。
- 证据：`_scratch/saf-2026-10-20/`（截图 01–71）；交付 `pipocket/releases/VERSIONS-v1.4.2.md`；验收 §63。

### D31 中止改为「半截内容 + 提示」并存（**修订 D29**；2026-10-20，**v1.4.2 / 251**）

- **背景（FACT）**：D29 曾拍板「中止保持现状（丢弃半截）」。用户 2026-10-20 明确要求改为「半截内容 + 提示」并存，
  理由：中止时已生成的内容仍有价值，只给一条提示等于把用户已付费的 token 结果丢掉。
- **决策**：① **实时路径**：中止帧到达时保留已流入的 partial assistant 块，并在其后追加中止提示块（不再 `removeLast()` 丢弃）；
  ② **历史回放路径**：`ChatReducer.absorbMessage(..., notifyFailure: true)` 在重放历史时，若 `errorMessage != null` 或
  `stopReason` ∈ {`error`,`aborted`}，重新生成同一提示块（`chat_reducer.dart`；`chat_page.dart::_refreshState` 传 `true`）。
  ③ 提示文案沿用 `friendlyError` 的「已按你的要求中止…」分支，避免出现「请求失败。」的误导。
- **判据**：中止后**不重启**可见半截 + 「已中止」；**杀进程重启**后仍可见半截 + 提示（已真机 PASS，debug + release；证据 `_scratch/saf-2026-10-20/shots/54-55,58-bottom`）。
- 证据：`pipocket/app/test/logic/chat_reducer_test.dart` 新增历史回放中止用例（4 断言）；交付 `VERSIONS-v1.4.2.md`；教训 L74。
