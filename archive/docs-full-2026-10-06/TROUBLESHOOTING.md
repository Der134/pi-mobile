# TROUBLESHOOTING.md —— 具体故障怎么排查

> **本文件 = Runbook 层**：记录「**以后再次遇到这个错误，照着排查**」。
> 分工：学到了什么 → [LESSONS.md](LESSONS.md)；AI 失败复盘 → [FAILURES.md](FAILURES.md)；
> 长期架构决策 → [DECISIONS.md](DECISIONS.md)；必须遵守的规则 → [AGENTS.md](AGENTS.md)；
> 项目是什么 → [PROJECT.md](PROJECT.md)；长期知识 → [MEMORY.md](MEMORY.md)。
> 规范来源：用户提供的 `standards.txt`（原件在工作区**外**：`C:\Users\12648\Desktop\standards.txt`），
> 原文逐字归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
>
> **每条固定五节**：`### Symptoms` / `### Diagnosis` / `### Root Cause` / `### Fix` / `### Verification`。
> **`### Verification` 必须是可复现判据**（命令 + 必须看到的输出），**不接受「应该好了」**。
> 设备：`02888C1205441540` = 平板 Xiaomi Pad 7S Pro；`3B1647011PA00000` = 手机 OPPO PMA110（两台都需 `-s` 指定）。

## 索引

| # | 症状一句话 | 典型耗时 |
|---|---|---|
| T1 | 构建失败：后台被掐 / 合一条命令静默死 / 镜像缺 keystore | 6~20 分钟 |
| T2 | 重打 APK 后交付物落后于代码 | 一个 phase 周期 |
| T3 | 真机点按不中：坐标来自目测截图 / 用了上一次 dump | 数分钟~数小时 |
| T4 | `flutter test` 在本机起不来 | 一次性 |
| T5 | 某供应商不能用 / 稳定 401 | 数小时 |
| T6 | 引擎起不来 / 「引擎资产已过期」提示条 | 数分钟 |
| T7 | compact 大会话长时间无响应 | 10~20 分钟 |
| T8 | 诊断包里没有本次失败的错误行 | 一次性 |
| T9 | 会话切换 / 切工作区点了没反应 | 数分钟 |
| T10 | `pi install` 某来源装不上 | 数分钟 |
| T11 | 引擎「没起来」的误判 | 数分钟 |
| T12 | 无 shell 时怎么读 commit 历史 | 一次性 |
| T13 | shell 工具不可用（两种成因，别误诊） | 一次性 |

---

## T1 构建失败：三种死法（后台被掐 / 命令合并 / 镜像缺 keystore）

### Symptoms
- 构建日志**停在第一行**或停在 `tree-shaking` 之后，**无任何报错**，`Duration` 恰好 **`2m1s`**；
- 或 kotlin-dsl accessors `.lock` 报「**拒绝访问**」（换全新 `GRADLE_USER_HOME` 也一样）；
- 或 `validateSigningRelease` 失败（缺 keystore），白跑约 6 分钟；
- 或 `flutter` 报 `CommandNotFoundException`，而 `*>` 重定向把错误吞成 `exit=1`。
### Diagnosis
1. 看日志**最后一行**：停在构建中途且无报错 ⇒ 疑似被看门狗/后台容器掐掉。
2. 确认是**前台**还是 `run_in_background`；确认 `robocopy` 与 `flutter build` 是不是写在**同一条命令**里。
3. 确认镜像根有 keystore（见 Fix 第 2 条）。4. 确认 `flutter` 用**绝对路径**调用（PowerShell 里 `flutter` 不在 PATH）。
5. 确认 `JAVA_HOME` 钉在 `jdk-22` —— PATH 上的更高版本 JDK 会打断 Gradle `jlink`，两个 flavor 构建全失败。
### Root Cause
- **看门狗**：后台任务（`run_in_background`）会被 **~2 分钟看门狗静默掐掉**；日志停在 tree-shaking 之后、无错误输出、`Duration` 恰好 `2m1s`（已复现 3 次）。后台任务容器还会干扰 JVM 的 FileLock ⇒ kotlin-dsl accessors `.lock` 拒绝访问。
- **命令合并**：`robocopy` 与 `flutter build` 合成一条会以 `2m1s` 静默死掉（日志停在第一行、无报错、连 `EXIT` 行都没写；已复现 5+ 次）。
- **keystore 的因果链**：`signingConfig` 走 `rootProject.file()` 解析、`key.properties` 的 `storeFile` 相对 `android/` 解析，而 `robocopy` **只同步 `app/` 子树** ⇒ 镜像根 `F:\workspace\pipocket-rel-build\` 下**永远不带过去** `releases/pipocket-release.keystore` ⇒ `validateSigningRelease` 失败。
  > **注意（防误判）**：keystore 的**权威/交付位置**是 `pipocket/releases/pipocket-release.keystore`（禁删），**镜像构建位置**是 `F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore` —— 这是**同一文件的两个位置**（副本构建必须把 keystore 放到副本根的 `releases/` 下），**不是两份 keystore、不是矛盾**。
- **Gradle 锁**：构建成功后残留的 Gradle daemon 会锁死项目 `.gradle` 目录，且 java 进程杀不掉（`Stop-Process` 访问被拒绝、`gradlew --stop` 也认不出它）⇒ 后续构建必报 `executionHistory.lock`「拒绝访问」。这也是改用镜像目录构建的来由（见 [DECISIONS.md](DECISIONS.md)）。
### Fix
1. **分两条命令、都前台跑**，`timeout` 给足（`600000`）：
   ```powershell
   # 命令 1：同步镜像（排除构建产物与本地凭据）
   robocopy F:\workspace\pi-mobile\pipocket\app F:\workspace\pipocket-rel-build\app /MIR `
     /XD build .dart_tool .gradle .gradle-* /XF key.properties local.properties
   ```
   ```powershell
   # 命令 2：前台构建
   $env:JAVA_HOME="C:\Program Files\Java\jdk-22"
   $env:GRADLE_USER_HOME="F:\workspace\.gradle-home-b"
   $env:GRADLE_OPTS="-Dorg.gradle.workers.max=1 -Dorg.gradle.vfs.watch=false"
   & "F:\flutter-sdk\bin\flutter.bat" build apk --release --target-platform=android-arm64
   ```
2. 构建前**先确认**镜像根有 keystore：`F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`（不存在就从 `pipocket/releases/` 复制过去，否则白跑 6 分钟）。
3. 失败**先直接重试一次**，第二次通常成功 —— 不要先怀疑代码。
4. 锁目录被污染时换镜像目录或换 `GRADLE_USER_HOME`（历史用过 `.gradle-home` → `.gradle-home-b`；私有副本构建另用 `.gradle-home-tb`）。
### Verification
- 构建命令在**前台**跑完并打印 `Built build\app\outputs\flutter-apk\app-release.apk`；
- 日志**有** `EXIT` 行（不是停在第一行）；
- 产物存在且非空：`Get-Item F:\workspace\pipocket-rel-build\app\build\app\outputs\flutter-apk\app-release.apk`；
- 签名可验：`apksigner verify --print-certs <apk>` 输出的证书 SHA-256 与既有包一致（`450abf95…10b556`）；
- 耗时量级 ~120s（Gradle 缓存热），**不是** `2m1s` 的静默死。
（来源：根 `项目记忆.md:131-135`、`:140-146`、`:171-175`、`:594-597`；`.workbuddy/memory/MEMORY.md:77-96`；`pipocket/docs/acceptance.md:97`、`:99`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-18；[AGENTS.md](AGENTS.md) §5.2；[LESSONS.md](LESSONS.md) L14）

---

## T2 重打 APK 后交付物落后于代码

### Symptoms
`releases/` 下的 APK 比代码旧 —— 用户拿到的包缺若干 phase 的改动。
### Diagnosis
比对三者时间与内容：`releases/` 内 APK 的 mtime、`app/lib` 下最新源文件 mtime、HEAD commit 时间；再**反查产物特征**（特定字符串 / `assetVersion` / 残留文件是否在包内）。
### Root Cause
构建完成后**没有把新产物覆盖回 `releases/`**。历史事故：`releases/pipocket-v1.0.0-arm64-release.apk` 仍是 phase-12（14:38）那份，未随 phase-13/15/16 更新 ⇒ **落后 3 个 phase**。
### Fix
1. 重打后**必须**把产物覆盖到 `releases/`（命名与既有风格一致）。
2. `releases/` 下任何**新命名**先查 `.gitignore` 再 `git add -A` —— `releases/*.apk` **不匹配** `*.apk.phase12.bak`，曾把 54.8MB 备份二进制提交进 git。
3. 只需对账、不需重打时：反查产物特征即可（不必花 6 分钟构建）。
4. **构建后若又改了源码**：要么重打、要么显式登记「随下一版交付」（历史案例见 [FAILURES.md](FAILURES.md) F-020）。
### Verification
- `releases/` 内 APK 的 mtime **晚于** `app/lib` 下最新源文件 mtime；
- 反查特征命中：包内含本 phase 新增字符串、`assetVersion` 为期望值（**当前 = 6**）、已删除的残留文件不在包内；
- `git status --porcelain` 中**没有**误入库的大二进制；`git ls-files releases/` 不含 `*.bak` / `*.apk.*` 之类备份命名；
- 设备实装包与仓库产物 sha256 **逐字节相同**（曾用于 v1.1.5 / v1.1.10 复核）。
（来源：根 `项目记忆.md:325-326`、`:344-357`、`:366-369`、`:1051-1053`、`:1077-1078`；`.workbuddy/memory/MEMORY.md:95-96`；`pipocket/docs/acceptance.md:84-99`；commit `478b79d`、`19d19f2`（phase-17）；[AGENTS.md](AGENTS.md) §5.2；[FAILURES.md](FAILURES.md) F-005）

---

## T3 真机点按不中（坐标问题）

### Symptoms
`input tap x y` 执行成功但页面无变化；或点到了别的控件。
### Diagnosis
1. 这个坐标是**目测截图**得来的，还是 `uiautomator dump` 的 `bounds`？
2. 用的是**本次** dump，还是缓存的上一次 dump？
3. `uiautomator dump` 里目标节点真的在吗？（部分 Flutter Text 不给 `content-desc`）
4. 操作前 App 在前台吗？（`mCurrentFocusedWindow` 是不是 `com.pipocket.pipoc`）
### Root Cause
- **截图是缩放后的 720 宽**，与设备真实坐标空间不是同一套 ⇒ 目测必然有缩放误差（实测：目测 `1889,232` 点空，真实是 `1889,612`）。
- **坐标空间随时变**：设备旋转/进自由窗口后，同一按钮 x 从 1951 变成 2953（超过旧屏宽 2136）。
- **dump 是屏幕的子集**：小字号/行内 Flutter Text 没有 `content-desc` ⇒ 用 dump 断言「文字渲染出来了」会得到假阴性。
- **App 不在前台时 tap 打到桌面**：产生**假读数**（曾出现「删除会话 bounds 为空」这类假读数）。
### Fix
1. 坐标**一律**从 `uiautomator dump` 的 `bounds` 取，**每次点击前重新 dump**；`uiautomator` 报的就是屏幕坐标，不需换算。
2. 按 `content-desc` 定位而不是缓存坐标（`_scratch/devtap.py` 自动做 HTML 反转义与 Tab 类元素「首段匹配」）。
3. **每次操作前先核 `mCurrentFocusedWindow`**；必要时 `input keyevent 224` + `wm dismiss-keyguard` + `am start` 拉回前台后再操作。
4. 判「渲染成不成立」改用**截图**；dump 只用来判「坐标在哪」。
5. 收软键盘**不要**用 `keyevent 4`（BACK）—— 根页面无 dialog 时会把 App 整体退出、**并杀掉 `pi` 子进程**；点输入框以外区域收键盘。
### Verification
- 同一坐标在**本次** dump 里能对应到目标节点的 `bounds`（逐字符核对）；
- tap 后重新 dump，目标状态**确实改变**（页面切换 / toast 出现）；
- 操作前后 `mCurrentFocusedWindow` 都是 `com.pipocket.pipoc`（或 `pipog`）；
- 需要程序化字符串比对时，比对值来自**本次** dump 且该节点确实存在。
（来源：根 `项目记忆.md:423-425`、`:221`；`.workbuddy/memory/MEMORY.md:100-112`；`pipocket/docs/acceptance.md:191-194`；[LESSONS.md](LESSONS.md) L9/L10/L11）

---

## T4 `flutter test` 在本机起不来

### Symptoms
`flutter test` 报 `Unable to connect to flutter_tester process`（WebSocket upgrade 失败）；单测方案不可用。
### Diagnosis
直接跑一次 `flutter test` 看报错原文；若确认是 tester WebSocket 失败 ⇒ 环境问题，不是测试写法问题。
### Root Cause
flutter_tester 的 WebSocket 通道在本机环境建立不起来（环境限制，与测试内容无关）。
### Fix
1. 不要与工具链对抗：把**需要断言的逻辑抽成不 import flutter 的纯 dart 文件**（放 `app/test/logic/`）。
2. 由 `pipocket/tools/run-logic-tests.ps1` 统一跑。3. 一次性探针脚本放 `_scratch/`，用 `dart run` 跑。
4. ⚠️ 该脚本本身有前科：曾因 **UTF-8 无 BOM** 被 PowerShell 5.1 按 GBK 解析成 `ParserError`（phase-45 已修）—— 若它报 ParserError，先查文件编码。
5. 用相对 import（`../../lib/...`）绕开 package 配置 —— **前提是被 import 的 lib 不 import flutter**。
### Verification
- `pwsh pipocket\tools\run-logic-tests.ps1` 输出 **`逻辑测试：24/24 全部通过`** 且 `exit=0`（当前基线 **24**，见 `pipocket/docs/acceptance.md:99`）；
- 每个 `app/test/logic/*_test.dart` 单独 `dart run` 也全绿；
- 脚本输出的总数与目录内测试文件数一致（防「脚本没跑到全部文件」这类假绿灯）。
（来源：根 `项目记忆.md:426-427`、`:520-521`、`:658-663`、`:679-680`；commit `9fb0687`（phase-32）、`bcee9c8`（phase-45）；`pipocket/docs/acceptance.md:99`；[AGENTS.md](AGENTS.md) §5.3；[LESSONS.md](LESSONS.md) L8）

---

## T5 某供应商不能用 / 稳定 401

### Symptoms
某个供应商的 key 填了、保存了，发消息却失败（401 / 无反应）。
### Diagnosis
1. **不要先怀疑 key**。先本地复现拿原始报文（见 Fix 第 1 步）。
2. 核对**产品线**：同一个厂商的不同产品线 key **不通用**。例：Kimi 三条产品线中，`kimi-coding` 是**会员订阅专用**（只认 OAuth Bearer），**开放平台 key 必须选 `moonshotai-cn`**（`api.moonshot.cn/v1`）或 `moonshotai`（`api.moonshot.ai/v1`）。
3. 核对**端点可达性**：`curl` 假 key 打端点，应返回**规范的错误 JSON**（返回规范错误 = 端点正常）。
4. 核对 pi 内置定义是否完整、`credential.key` 格式是否为 `{"type":"api_key","key":"..."}`。
### Root Cause
历史真因（ISSUE-024）：**App 缺项** —— `lib/providers.dart` 里没有 `moonshotai` / `moonshotai-cn`，用户唯一能选的 Kimi 选项（`kimi-coding`）就是错的。**不是 key 问题、不是凭证格式问题。**（第一轮曾误归因为「key 含 `=` 被截断」，见 [FAILURES.md](FAILURES.md) F-004。）
### Fix
1. **本地复现**：解 APK 内 `app/assets/engine/pi.tgz`（`tar -xzf`）拿到真 pi，用 managed node 起 RPC：`node <dir>/pi-apk/dist/bundle/cli.js --mode rpc`，环境变量 `PI_CODING_AGENT_DIR=<临时 home>` + `auth.json`（`{provider:{type:'api_key',key}}`）；发 `get_state` / `get_available_models` / `set_model` / `prompt`，**直接读 pi 的原始事件 JSON**。
2. 按原始错误决定修哪一层：缺供应商定义 ⇒ 改 `lib/providers.dart`（新增供应商**只改这一个文件**）；凭证录入 UI 在 `provider_card.dart`。
3. 修完真机只验 **UI 渲染**（发消息类验证走本地 RPC 脚本；`adb shell input text` 会被输入法拼音化，见 T3）。
4. 顺带核对**错误映射**：`friendlyError`（引擎页 hero）与 `piErrorInfo`（聊天页气泡）两处的「认得模式集合」必须一致，否则同一条错误会出现两个文案。
### Verification
- 本地 RPC 探针拿到**成功回合**的原始事件（含 assistant 文本，无 `errorMessage`）；
- 真机上该供应商可保存、列表可见、发消息有回复；
- 若是「缺 key」类错误（`No API key for <provider>/<model>`，**小写 k**），归因到「前往供应商设置 →」而不是兜底文案（历史 bug：大小写敏感导致整类落兜底）；
- 网络类错误在 hero 与气泡**文案一致**（曾不一致：hero 落兜底 `请求失败。`、气泡给具体网络文案）。
（来源：`.workbuddy/memory/MEMORY.md:130-134`；根 `项目记忆.md:542-591`、`:472-476`；commit `4b10c0d`（phase-21）；`pipocket/issues/ISSUE-024.md`；`pipocket/issues/ISSUE-071.md:18-65`；[AGENTS.md](AGENTS.md) §5.1；[LESSONS.md](LESSONS.md) L4）

---

## T6 引擎起不来 / 「引擎资产已过期」提示条

### Symptoms
- 冷启动时引擎**起不来**；或引擎页出现「引擎资产已过期：…停止引擎后点『重装引擎资产』，下次启动生效。」；
- 或（历史）引擎运行中改了 marker、回前台却**不出提示条**。
### Diagnosis
1. 比对**设备 marker 的 `assetVersion`** 与**内嵌期望值**（`app/assets/engine/engine_manifest.json`）。**当前合法值 = 6**；历史时点值：**4**（phase-56 升级 0.87.1 当时）/ **5**（phase-61~85）—— 引用时必须标时点。
2. 确认是「冷启动过期」还是「运行中过期」—— 两者行为不同。
3. 若提示条文案把内嵌期望值误写成「设备 assetVersion」，是 phase-86 前的旧文案 bug。
### Root Cause
- marker 与内嵌 `assetVersion` 不一致 ⇒ 冷启动时引擎**起不来**；运行中改 marker 则提示条**不可达**。
- 旧实现里 `svc.assetsNeedsUpdate` **只在 App 初始化算一次**（`engine_service.dart:98-104`），回前台对账**不重算**；且冷启动过期时引擎起不来（`engine_setup.dart:112-121` + `engine_service.dart:234/597`）⇒ 「引擎运行中」与「提示条」**无法共存**（这就是 ISSUE-058 修 2 曾**构造不出/未复现 FAIL** 的根因）。
### Fix
1. 引擎页点「重装引擎资产」→ 等解压完成（真机曾见 `已解压 9808 个文件…`）→ 重启引擎。
2. **更新 `pi.tgz` / `.so` 时必须 bump `assetVersion`**，否则老用户升级后仍跑旧 pi（历史实证序列：**2 → 3 → 4 → 5 → 6**）。
3. 运行中过期提示条已修（phase-86）：新增 `refreshAssetsStaleness()` **只刷** `assetsNeedsUpdate` + marker 实际版本，`reconcile()` 首行调用；**刻意不改** `assetsReady` / 不写 status / 不碰 `_proc`（否则引擎页 `actions()` 会把「停止引擎」整行换成「重装引擎资产」，提示条那句「停止引擎后重装」就无从执行）。
### Verification
- 重装后过期提示条**消失**，且引擎可启动（真机 PASS 口径）；
- `assetVersion` 一致性：诊断包内 `settings.json` / marker 值与 `engine_manifest.json` 相等（**当前 6**）；
- 运行中过期：release 上**无法构造**（无 `run-as`）⇒ 判据为**代码级 + 源码契约测试** `app/test/logic/asset_staleness_test.dart`（**21 断言**）；变异验证：删掉 `reconcile()` 里的调用应 **FAIL**；
- 文案并列实际值与期望值（逐字：`引擎资产已过期：设备已装 assetVersion 5、内嵌 assetVersion 6，…`）。
（来源：`pipocket/issues/ISSUE-073.md:54-93`、`:109-130`；`pipocket/issues/INDEX.md:206`；`pipocket/docs/acceptance.md:35`、`:101`、`:228`；`pipocket/app/assets/engine/engine_manifest.json:1`；`pipocket/issues/ISSUE-078.md:30`；commit `6718864`（phase-86）；`_scratch/standards-reorg/VERIFY-STALE.md` S2/A-05、`VERIFY-STALE-ADDENDUM.md` A-23；[FAILURES.md](FAILURES.md) F-009）

---

## T7 compact 大会话长时间无响应

### Symptoms
对较大会话发起「立即压缩上下文」后，**>10 分钟无回执**；有时零计费、上下文不变；App 超时先于 pi 实际结果到达。（手机侧 phase-83 有效对照：`12m46s 无回执` / 跨供应商 `6m50s 无回执`，两供应商都**先扣费**。）
### Diagnosis
1. 先看 `httpIdleTimeoutMs`（默认 **300s**）与 `retry.maxRetries`（默认 **3**）—— 算最坏耗时。
2. 本地 mock 复现：正常 SSE 下 compact 是否秒级完成？（曾实测 **697ms**，证明 pi 流程本身无挂点。）
3. 确认会话是否**足够大**：小会话会被 App/pi **主动短路**（回执 `会话太小，无需压缩（未调用模型）`）⇒ 对照**不成立**。
4. 区分三种形态：**stall**（无回执）／**abort**（3–5 秒内被客户端中止）／**成功**。
### Root Cause
- 已定位的机制：stall 出在**摘要请求本身**（provider 接受连接后既不吐数据也不结束）；pi 每次尝试要等 `httpIdleTimeoutMs`（默认 300s）才判超时，`retry.maxRetries=3`（baseDelay 2s 指数退避）⇒ 最坏 **4 次尝试 × 5 分钟 + 退避 ≈ 20 分钟**才返回 `success=false "Summarization failed: terminated"`；期间 pi 0% CPU、不计费。
- **单因定性已被否证**：手机侧跨供应商有效对照显示**两个供应商都 stall 且都先扣费** ⇒ 须把「App/引擎侧 compact 链路」重新纳入排查范围。
- **本 issue 的 stall 定性维持「不可判定」**：>20k tokens 大会话上的 stall 复现**未做**；跨供应商对照在平板侧因 App 主动短路而**不可判定**。⚠️ **不得写成「stall 已解决」**。
### Fix
1. 缓解（已落地）：设置页「网络」组可调 `httpIdleTimeoutMs`（5 分钟默认 / 30 秒 / 1 分钟 / 2 分钟 / 禁用），写入 `settings.json` 顶层键，**重启引擎生效** —— 可把 20 分钟级空等缩到 30s 级失败。
2. 诊断面（已落地、**默认关**）：`diagCompactFrames` 落 compact 请求/响应帧 + pi 侧 `compaction*` 生命周期帧。打开方式只有两条：改源码重打包，或 `run-as` 改 `engine_args.json`（**设置页没有任何 UI 写入入口**）。
3. **注意轮转**：`engine_log` 轮转出的 `.log.1` **不在 `tail()` / 诊断导出范围内** ⇒ 调查须**事发后尽快导出**。
4. 长等待前先把 `screen_off_timeout` 调长并保持亮屏（休眠会让 tap 落空、在飞请求被 `terminated`）；**收尾必须还原 `300000`**。
5. 大会话避免 compact，或换供应商（compact 不作为卖点）。
### Verification
- **stall 是否复现**：以「有出帧、无入帧」为判据 —— 诊断面落盘后应能看到 `[diag →] type=compact` 而**没有**对应的 `[diag ←] type=response`；⚠️ 该场景的真机形态**尚未构造过**（现只有一次 1% 小会话 `Nothing to compact` 的样本）。
- **诊断面可用性**（已真机 PASS 的判据）：一次真实 compact 落盘 4 行，且「请求已发出」与「收到响应帧」**可区分**并带端到端时间差（`elapsedMs=10`）：`[diag →] type=compact` / `[diag ←] type=compaction_start` / `[diag ←] type=compaction_end` / `[diag ←] type=response elapsedMs=10`。
- **超时设置生效**：导出诊断包后 `piHome/settings.json` 内 `"httpIdleTimeoutMs": 30000`（曾真机实测命中）。
- **反例判据**：回执 `会话太小，无需压缩（未调用模型）` ⇒ 本轮**不构成有效对照**，不得据此判 stall 有无。
（来源：`pipocket/issues/ISSUE-061.md:7-47`、`:95-100`、`:148-198`；`pipocket/issues/ISSUE-071.md:91-135`；`pipocket/issues/INDEX.md:194`；`pipocket/docs/acceptance.md:198-200`、`:211-212`；commit `f72bfb1`（phase-67）、`867efa0`（phase-68）、`6718864`（phase-86）；[FAILURES.md](FAILURES.md) F-007）

---

## T8 诊断包里没有本次失败的错误行

### Symptoms
真机失败后导出诊断包，**引擎日志段最后一行只是引擎启动**，没有任何本次失败行；8 类错误串在包内 **0 命中**。
### Diagnosis
1. 在包内 grep 错误关键字（`自检|请求失败|Network is unreachable|unreachable`）—— 命中 0 即复现本症状。
2. 同时确认**脱敏是否正常**（这是另一件事，两者必须分开判）。
3. 注意：`RPC 层 success:false` 不落盘；只有**非 JSON 的 stdout/stderr** 会落。
### Root Cause
日志层只保证「引擎 start/exit + 非 JSON 行 + stderr」落盘；**prompt 级错误行实测未达成**（`RPC` 的 `success:false` 响应帧不进日志）。
### Fix
**口径已拍板（2026-09-29 phase-86，用户）：收窄验收口径、不改代码。** ISSUE-034 的 PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；「prompt 级错误行落盘」**另立新项并如实标注「实测未达成」**（**不写成 PASS**）。「扩展日志」分支**未拍板、未做**。
> 如需 prompt 级错误可观测，走诊断帧机制（见 T7 Fix 第 2 条，默认关），不要指望常规日志。
### Verification
- **脱敏（独立判据，PASS）**：包内 `sk-[A-Za-z0-9_\-]{6,}` **0 命中**、`Bearer\s+(?!\*\*\*)\S+` **0 命中**；长 token 逐个分类**全为 UUID**（手机侧实测 65/65）；`auth` 段只列供应商 id。另建议一并扫 URL query 里的 key（`api-key=` / `api_key=` / `apikey=` / `access_token=` / `key=`）—— `redactLine` 的覆盖范围不含这部分，是已知的观察缺口。
- **错误行（判据为「未达成」）**：包内日志段 grep 错误关键字 = **0 命中**，末条仍为 `引擎启动`。
- 两者必须**分别记录**，不得用一个 PASS 覆盖另一个。
（来源：`pipocket/issues/ISSUE-073.md:11-50`、`:109-119`；`pipocket/issues/INDEX.md:137`、`:206`；`pipocket/docs/acceptance.md:75`、`:171-177`、`:226`；`_scratch/tb81/evidence2/T6_diagnostics_after_fail.txt` L8/L127；`_scratch/ph3v/plan.md` G10/D2.3；[FAILURES.md](FAILURES.md) F-008）

---

## T9 会话切换 / 切工作区点了没反应

### Symptoms
引擎运行中、具备切换条件时，单击会话行**完全无反应**：页面停在列表、内容零变化、**连一条 snackbar 都没有**。
### Diagnosis
1. 先确认**是否真的没反应**：会话列表的「当前会话」标记是**纯颜色高亮 + 左侧 accent 边** —— **uiautomator 的 dump 看不到颜色变化** ⇒ 「dump 字节数不变」**不能**证明没切换（这正是原归因被更正的原因，见 [FAILURES.md](FAILURES.md) F-010）。
2. 看是否有 toast：失败路径**有**提示（`切换失败：…`、`引擎未运行`）；**没提示本身就是异常信号**。
3. 查成功位校验：`switchSession` / `newSession` 是否检查 `r['success']`。
4. 切工作区：目标目录不存在会报 `MissingSessionCwdError`（不崩）；SAF URI 不能当 cwd（引擎做裸 FS I/O）。
### Root Cause
- 静默返回点 1：`_continue()` 第一条语句 `if (file == _sess.currentSessionFile) return;` —— **同会话点击直接 return、无提示**。
- 静默返回点 2：`switchSession()` 调 `rpc({...})` 后**不检查 `r['success']`**，而 `EngineService.rpc()` 对**任何** `type == 'response'` 帧都直接 `complete(obj)`、**不因 `success:false` 抛异常** ⇒ pi 回 `success:false` 时函数正常返回、页面看起来没变 = 与观测到的静默 no-op 完全一致。
- **真实缺口（更正后的定性）**：成功后**既无文字反馈、也不跳转聊天页** ⇒ 用户体感仍是「点了没反应」。
### Fix
已修（phase-86）：① `session_manager.dart` 新增 `_rpcSucceeded` / `_ensureRpcOk`（口径：`r['success'] != true` 即失败）；`switchSession` 在**同步会话文件之前**校验成功位、失败即抛 `RpcException`；`newSession` 同口径。② `sessions_page.dart` `_continue()`：同会话守卫改为 `_toast('已是当前会话')` 再返回；成功路径补 `_toast('已切换到：<title>')`（**刻意不跳页** —— 是否跳页属产品决策）。③ **同族缺口仍在**（如实）：`forkFrom` / `cloneSession` / `exportHtml` / `renameSession` 内 `set_session_name` / `renameCurrent` **仍不校验 `success`**。④ 行为改变（失败可见化，非功能扩张）：`renameSession` 失败会 toast「重命名失败」（原先**静默改错会话却提示成功**）；`enterWorkspace()` 机制 1 能感知 `success:false` ⇒ 落回机制 2 重启引擎（与既有设计意图一致，属修正非回归）。
### Verification
- 同会话点击 → toast **`已是当前会话`**（修复前完全静默）；
- 草稿会话下点历史会话行 → **真的切换成功**（切到聊天页显示该会话 `13 条 · $0.04`），且出现 toast `已切换到：<会话标题>`（真机 PASS，平板 Xiaomi Pad 7S Pro）；
- `renameSession` 失败路径出现 toast「重命名失败」；
- **不要**再用「dump 字节数不变」当判据（它测不到高亮移动）。
（来源：`pipocket/issues/ISSUE-075.md:1-33`、`:88-131`；`pipocket/issues/INDEX.md:208`；`pipocket/docs/acceptance.md:229`、`:101`；commit `6718864`（phase-86）；[LESSONS.md](LESSONS.md) L7）

---

## T10 `pi install` 某来源装不上

### Symptoms
`pi install <source>` 报 `spawn git EACCES` / `spawn npm ENOENT` / `Path does not exist`。
### Diagnosis
1. 确认来源**带了前缀**：`npm:` / `git:` / `https://` / `ssh://` / `./` —— **裸名字报 `Path does not exist`**。
2. ⚠️ **`pi` 参数错误时退出码仍是 0** ⇒ 判成败要**看输出文本**，不是 `exitCode`。
3. 按来源对号入座（见 Root Cause 表）。
4. 装包后若设置页计数不刷新，先切一次 Tab 触发 `_reload`（历史根因是「CLI 操作后不重读 settings」，phase-80 已修）。
### Root Cause
| 来源 | 状态 | 原因 |
|---|---|---|
| `git:` / `https:` / `ssh:` | ❌ 不可用 | `spawn git EACCES`（真机三测）；补 git 判 **NO-GO**（SELinux 拒 exec 私有目录文件 + 真二进制进不了 jniLibs 确切名） |
| `npm:` | ✅ 可用（2026-09-29 phase-86 起） | 原 `spawn npm ENOENT`：`pi.tgz` 资产不含 npm、引擎沙盒 PATH 不含任何 App 目录。现由**内置 npm 11.19.0** + `npmCommand` 注入解决 |
| `./local/path`（含裸相对名） | ✅ 可用 | **不需要 npm、不需要 git** |
| 设置页 `skills/extensions/prompts/themes` 本地路径 | ✅ 可用 | archify 经 skills 路径加载成功 |
### Fix
1. `git:` 系列：**不要**再尝试补 git 二进制（NO-GO 已定论，见 [DECISIONS.md](DECISIONS.md)）。
2. `npm:`：需**先装好引擎资产**；`npmCommand` 注入只在 `npm/bin/npm-cli.js` 存在时发生。⚠️ **边界（如实）**：`extractNpm` 的降级修正发生在 **v1.1.10 构建之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法（该路径在包内 `npm.tgz` 存在时不可达），**随下一版交付**。`bash` 里的**裸 `npm`/`npx`** 是否可用 **未验证**（注入的是 pi 的 `npmCommand`，不是 PATH 垫片）。
3. 本地路径：把包放进引擎 cwd 后用**裸相对名**输入即成功；**别以 `/` 开头**（输入法英文联想会把 `/` 补成学过的路径）。
4. 移除包要用 `pi list` 里的**同一条 target 串** —— `pi remove <裸包名>` 报 `No matching package`（pi 路径键语义，非 App 缺陷）。
### Verification
- `pi install npm:is-number` → 设置页 `packages` 计数 **0 → 1 项**；`pi list` 原文含 `npm:is-number` 与落盘路径（退出码 0）；
- `pi remove npm:is-number` → `removed 1 package, and audited 4 packages in 495ms / found 0 vulnerabilities`（**audit 真跑 = npm 完整可用**）→ 回 **0 项**；
- 诊断包 `settings.json` 含 `"npmCommand": ["…/libnode.so", "…/npm/bin/npm-cli.js"]`（该注入**只在入口文件存在时**发生 ⇒ 同时证明 npm 资产已真机解压落盘）；
- 反例：`pi remove is-number`（裸包名）→ `[stderr] No matching package found for is-number`（退出码 1）；
- 本地路径来源：`Installed <name>` + `pi list` 有记录 + `pi remove` 可撤（**不需要 npm、不需要 git**）。
（来源：`pipocket/issues/INDEX.md:211`、`:213-216`；`pipocket/docs/acceptance.md:105-119`、`:213`；`.workbuddy/memory/MEMORY.md:71-74`；根 `项目记忆.md:1054-1060`；commit `6718864`（phase-86）、`9539fde`；[FAILURES.md](FAILURES.md) F-020）

---

## T11 引擎「没起来」的误判

### Symptoms
`ps | grep node` 抓不到进程 ⇒ 判「引擎没起来」。
### Diagnosis
1. **子进程名是 `pi` 不是 `node`** —— `grep node` 抓不到 ≠ 引擎没起来。
2. 用正确判据：`ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '`，**PPID 应等于 App 主进程 PID**。
3. 前台 Service 用 `dumpsys activity services com.pipocket.pipoc`（PiPoC）或 `com.pipocket.pipog`（PiPoG）看 `isForeground` —— v2 起为**双 flavor 双包名**；v1 时代的单包名 `com.pipocket.pipocket` **已不再交付**（见 [CHANGELOG.md](CHANGELOG.md)）。
4. ⚠️ 别把**静态文案**当判据：`engine_active 标记 存在 · 重开自动拉起` 在引擎已停止时也照写。
5. ⚠️ 也别把「App 重启后引擎没自动拉起」当缺陷：**自动拉起跟随 force-stop 之前的引擎状态**（kill 前运行中 → 会拉起；先点「停止引擎」再 force-stop → 保持停止），属预期行为。
### Root Cause
用**错误的观测对象**（进程名）代理「引擎是否运行」，而真实标识是 UID + PPID 关系。
### Fix
改用 `ps -A -o PID,PPID,USER,NAME` 按 UID 过滤，并核对 PPID 指向 App 主进程。
### Verification
- `ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '` 能列出 `pi` 进程；
- 该行 PPID == App 主进程 PID（曾实测 pid 6262 `pi`、PPID=19602）；
- `dumpsys activity services com.pipocket.pipoc`（PiPoC）或 `com.pipocket.pipog`（PiPoG）显示 `isForeground=true`（v2 双 flavor；单包名 `com.pipocket.pipocket` 已不再交付）；
- 引擎退出后该行消失（判「停止」同样用这条判据）。
（来源：`.workbuddy/memory/MEMORY.md:115-117`；根 `项目记忆.md:360-362`；commit `478b79d`（phase-17）；`pipocket/issues/INDEX.md:210`）

---

## T12 无 shell 时怎么读 commit 历史

### Symptoms
执行环境没有可用 shell（或 coreutils 缺失），但需要 commit 历史 / 某 phase 的哈希。
### Diagnosis
`pipocket/.git/logs/HEAD` 是**纯文本文件**，可以直接 read —— 每行 = 一次 ref 更新。
### Root Cause
不是故障，是**取证手段**：reflog 文件不经过任何命令即可读取，是受限环境下的只读证据来源。
### Fix
用 read 工具直接读 `pipocket/.git/logs/HEAD`；行格式为 `<旧哈希> <新哈希> <作者> <时间戳> <时区>\tcommit: <phase 标题>`。
> ⚠️ **`.git/logs/HEAD` 不是工作区文件**：引用它时必须写明完整相对路径，且它**不在 `git status` 输出范围内**（所以「git status 干净」不能反推它不存在）。
### Verification
- read `pipocket/.git/logs/HEAD` 返回非空（当前 **115 行**，phase-01 → phase-86）；
- 能从中直接读出目标 phase 的哈希与标题（例：`6718864` = phase-86；`4cbd072` = phase-56）；
- 交叉核对：引用的 commit 哈希能在该文件中**同时**作为「新哈希」出现。
（来源：`pipocket/.git/logs/HEAD`（115 行；本轮逐个核对 30 个 commit 哈希全部命中）；[AGENTS.md](AGENTS.md) §5.3）

---

## T13 shell 工具不可用（两种成因，别误诊）

### Symptoms
调用 shell 类工具（`bash` / `pwsh`）失败或命令找不到（`command not found`）。
### Diagnosis
**先分清是哪一种**——两者的根因与处置完全不同：

| 症状 | 成因 | 处置 |
|---|---|---|
| 工具调用直接报错（如 `ctx.shell.execute is not a function`） | **harness 的渐进披露未解锁**该阶段工具 | 查当前阶段（`dev_router_status`），按阶段推进解锁；**不是环境缺东西** |
| 工具能跑，但 `dirname` / `ls` / `cat` / `wc` / `grep` / `tail` / `sleep` 全 `command not found` | **旧 WorkBuddy 工具环境**缺 coreutils（**时点事实**） | 用全路径 `…\PortableGit\versions\<ver>\usr\bin\*.exe`；`git` 在 `cmd/git.exe` |
### Root Cause
「工具不可用」是一个**症状**，不是根因。历史上至少有两种完全不同的成因：① **平台/harness 层**：工具未到解锁阶段 ⇒ 调用被拒绝（报 `is not a function` 之类）；② **环境层**：shell 存在但缺 coreutils ⇒ 命令找不到。`.workbuddy/memory/MEMORY.md` 里那条「Bash 工具 coreutils 缺失」是**旧 WorkBuddy 环境**的时点记录；在 DSH harness 下 `bash` / `pwsh` 工具可用且正常回传 stdout。
### Fix
1. 遇到 shell 不可用，**先查阶段解锁状态**，再查环境缺件 —— 顺序反了会把「工具没解锁」误诊成「环境缺 coreutils」。
2. 确认是环境缺件时，用全路径二进制（见上表）；`git` 走 `cmd/git.exe`。
3. 完全无 shell 时改走只读证据路径（见 T12）。
### Verification
- **解锁类**：`dev_router_status` 的 `callable` 列表里出现 `pwsh`/`bash`（或对应阶段已推进）；解锁后同一条命令返回正常 stdout。
- **环境类**：`<全路径>/ls.exe --version` 能执行，而裸 `ls` 报 `command not found`。
- 两种判据互斥：若解锁后裸命令仍 `command not found`，才是环境缺件。
（来源：`.workbuddy/memory/MEMORY.md:124-127`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-24(3)；`_scratch/standards-reorg/notes-scribe-core.md:534`（C13））

---

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §2「TROUBLESHOOTING.md：具体故障怎么解决」（原文 `:66-112`）：
小节名 `### Symptoms / ### Diagnosis / ### Root Cause / ### Fix / ### Verification`
**逐字取自该节示例**（原文 `:74-108`）。
该节给出的定位是「**以后再次遇到这个错误，照着 Runbook 排查**」（原文 `:110-112`）。
`### Fix` 与 `### Root Cause` 在原文示例里丢了 `###` 标记，本项目**补全为标题**（内容口径不变）。
文末职责表中本文件一行 = 「TROUBLESHOOTING.md ｜ 具体问题怎么排查 ｜ 出故障时」（原文 `:319`）。
踩坑生命周期中本文件的位置 = 「可复现问题 → TROUBLESHOOTING（怎么解决）」（原文 `:219-248`）；
三者关系树中本文件对应「怎么解决？」分支（原文 `:150-158`）。
