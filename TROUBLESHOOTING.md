# TROUBLESHOOTING.md —— 具体故障怎么排查

> 出故障时照着排查：每条固定 `Symptoms / Diagnosis / Root Cause / Fix / Verification`，**Verification 是可复现判据**（命令 + 必须看到的输出），不接受「应该好了」。
> 分工：经验 → [LESSONS.md](LESSONS.md)；失败复盘 → [FAILURES.md](FAILURES.md)；决策 → [DECISIONS.md](DECISIONS.md)；规则 → [AGENTS.md](AGENTS.md)。
> 规范原文（`standards.txt`）归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
> 设备：`02888C1205441540` = 平板 Xiaomi Pad 7S Pro；`3B1647011PA00000` = 手机 OPPO PMA110（两台都需 `-s`）。

## 索引

| # | 症状一句话 |
|---|---|
| T1 | 构建失败：后台被掐 / 合一条命令静默死 / 镜像缺 keystore |
| T2 | 重打 APK 后交付物落后于代码 |
| T3 | 真机点按不中：坐标来自目测截图 / 用了上一次 dump |
| T4 | `flutter test` 在本机起不来 |
| T5 | 某供应商不能用 / 稳定 401 |
| T6 | 引擎起不来 / 「引擎资产已过期」提示条 |
| T7 | compact 大会话长时间无响应 |
| T8 | 诊断包里没有本次失败的错误行 |
| T9 | 会话切换 / 切工作区点了没反应 |
| T10 | `pi install` 某来源装不上 |
| T11 | 引擎「没起来」的误判 |
| T12 | 无 shell 时怎么读 commit 历史 |
| T13 | shell 工具不可用（两种成因，别误诊） |
| —（未编号） | release 版整页空白（内容区全白，rail 正常）—— 见正文「release 版整页空白」节 |
| T14 | 自动化验证里「从某一步开始全部失效」（真凶常是更早的一次 BACK） |
| T15 | 设置页开关「按关键字定位」会拨错行，并留下未还原的状态 |
| T16 | 聊天输入框（composer）按文本找不到（已更正：它在语义树里，只是没有 text/content-desc） |
| T17 | 登记扩展后引擎起不来（崩溃循环）—— 先删登记恢复，再看 stderr 是否 `Cannot find module 'jiti'` |

---

## T1 构建失败：三种死法

### Symptoms 日志**停在第一行**或 tree-shaking 后，无报错，`Duration` 恰好 **`2m1s`**；或 `.lock` 报「拒绝访问」；或 `validateSigningRelease` 失败（白跑 6 分钟）。
### Diagnosis 1. 看日志最后一行：停在构建中途且无报错 ⇒ 疑似被看门狗/后台容器掐掉。
2. 确认前台还是 `run_in_background`；确认 `robocopy` 与 `flutter build` 是否写在**同一条命令**里。
3. 确认镜像根有 keystore；确认 `flutter` 用绝对路径（PowerShell 里不在 PATH）。
4. 确认 `JAVA_HOME` 钉在 `jdk-22` —— PATH 上更高版本会打断 Gradle `jlink`，两个 flavor 全失败。
### Root Cause
- **看门狗**：后台任务被 **~2 分钟看门狗静默掐掉**（已复现 3 次）；后台容器还干扰 JVM FileLock ⇒ `.lock` 拒绝访问。
- **命令合并**：`robocopy` + `flutter build` 合一条会以 `2m1s` 静默死（已复现 5+ 次）。
- **keystore 因果链**：`storeFile` 相对 `android/` 解析、`robocopy` **只同步 `app/` 子树** ⇒ 镜像根永远不带 keystore。
  > keystore 的**权威位置**是 `releases/pipocket-release.keystore`（禁删），**镜像位置**是 `pipocket-rel-build\releases\` —— 同一文件的两个位置，**不是矛盾**。
- **Gradle 锁**：残留 daemon 锁死项目 `.gradle`，java 进程杀不掉 ⇒ 后续构建必报 `executionHistory.lock` 拒绝访问（这就是改用镜像目录构建的来由）。
### Fix 1. **分两条命令、都前台跑**（`timeout` 给足）：
   ```powershell
   robocopy F:\workspace\pi-mobile\pipocket\app F:\workspace\pipocket-rel-build\app /MIR `
     /XD build .dart_tool .gradle .gradle-* /XF key.properties local.properties
   $env:JAVA_HOME="C:\Program Files\Java\jdk-22"; $env:GRADLE_USER_HOME="F:\workspace\.gradle-home-b"
   $env:GRADLE_OPTS="-Dorg.gradle.workers.max=1 -Dorg.gradle.vfs.watch=false"
   & "F:\flutter-sdk\bin\flutter.bat" build apk --release --target-platform=android-arm64
   ```
2. 构建前先确认镜像根有 keystore（不存在就从 `pipocket/releases/` 复制过去）。
3. 失败**先直接重试一次**，不要先怀疑代码。4. 锁被污染就换镜像目录或换 `GRADLE_USER_HOME`。
### Verification
- 前台跑完并打印 `Built build\app\outputs\flutter-apk\app-release.apk`，日志**有** `EXIT` 行；
- 产物存在且非空；`apksigner verify --print-certs` 的证书 SHA-256 与既有包一致（`450abf95…10b556`）；
- 耗时 ~120s（缓存热），**不是** `2m1s` 的静默死。（`项目记忆.md:131-146`、`:594-597`；`MEMORY.md:77-96`；VERIFY-STALE-ADDENDUM.md A-18）

---

## T2 重打 APK 后交付物落后于代码

### Symptoms `releases/` 下的 APK 比代码旧 —— 用户拿到的包缺若干 phase 的改动。
### Diagnosis 比对三者时间：`releases/` 内 APK 的 mtime、`app/lib` 最新源文件 mtime、HEAD commit 时间；再**反查产物特征**（字符串 / `assetVersion` / 残留文件）。
### Root Cause 构建完成后**没把新产物覆盖回 `releases/`**。历史事故：`releases/pipocket-v1.0.0-arm64-release.apk` 仍是 phase-12 那份，未随 phase-13/15/16 更新 ⇒ **落后 3 个 phase**。
### Fix 1. 重打后**必须**覆盖到 `releases/`。2. 任何**新命名**先查 `.gitignore` 再 `git add -A`（`releases/*.apk` 不匹配 `*.apk.phase12.bak`，曾把 54.8MB 备份提交进 git）。
3. 只需对账不必重打时，反查产物特征即可。4. **构建后又改了源码**：要么重打、要么登记「随下一版交付」。
### Verification
- APK mtime **晚于** `app/lib` 最新源文件 mtime；
- 反查命中：新增字符串在包内、`assetVersion` 为期望值（**当前 = 12**，v1.4.1 起；**历史** 11 = v1.4.0 / 10 = v1.3.0 / 7 = 引擎 1.0.4 代）、已删残留文件不在包内；
- `git status --porcelain` 无误入库的大二进制；设备实装包与仓库产物 sha256 逐字节相同。（`项目记忆.md:325-357`、`:366-369`；`478b79d`、`19d19f2`）

---

## T3 真机点按不中

### Symptoms `input tap x y` 执行成功但页面无变化；或点到了别的控件。
### Diagnosis 1. 坐标是**目测截图**得来的还是 `uiautomator dump` 的 `bounds`？2. 用的是**本次** dump 还是缓存的上一次？
3. 目标节点在 dump 里真的在吗（部分 Flutter Text 不给 `content-desc`）？4. 操作前 App 在前台吗（`mCurrentFocusedWindow`）？
### Root Cause
- 截图是**缩放后的 720 宽**，与真实坐标空间不是同一套（实测目测 `1889,232` 点空，真实 `1889,612`）；
- 坐标空间随时变：旋转/自由窗口后同一按钮 x 从 1951 变 2953；**dump 是屏幕的子集**；
- App 不在前台时 tap 打到桌面 ⇒ **假读数**。
### Fix 1. 坐标**一律**从 dump 的 `bounds` 取、**每次点击前重新 dump**（报的就是屏幕坐标，不需换算）。2. 按 `content-desc` 定位（`devtap.py`）。
3. 每次操作前先核 `mCurrentFocusedWindow`，必要时 `keyevent 224` + `wm dismiss-keyguard` + `am start` 拉回前台。
4. 判「渲染成不成立」改用截图。5. 收键盘**别用** `keyevent 4`（BACK）—— 会把 App 退出并**杀掉 `pi` 子进程**。
### Verification
- 同一坐标在**本次** dump 里对应到目标节点的 `bounds`（逐字符核对）；tap 后重新 dump，目标状态确实改变；
- 操作前后 `mCurrentFocusedWindow` 都是 `com.pipocket.pipoc`（或 `pipog`）。（`项目记忆.md:423-425`；`MEMORY.md:100-112`）

---

## T4 `flutter test` 在本机起不来

### Symptoms 报 `Unable to connect to flutter_tester process`（WebSocket upgrade 失败）；单测方案不可用。
### Diagnosis 直接跑一次看报错原文；确认是 tester WebSocket 失败 ⇒ 环境问题，不是测试写法问题。
### Root Cause flutter_tester 的 WebSocket 通道在本机环境建立不起来（环境限制，与测试内容无关）。
### Fix 1. 把要断言的逻辑抽成**不 import flutter** 的纯 dart 文件（放 `app/test/logic/`）。2. 由 `tools/run-logic-tests.ps1` 统一跑。
3. 一次性探针脚本放 `_scratch/`，`dart run` 跑。4. ⚠️ 该脚本有前科：曾因 **UTF-8 无 BOM** 被 PS 5.1 按 GBK 解析成 `ParserError`（已修）—— 报 ParserError 先查编码。
### Verification
- `pwsh tools\run-logic-tests.ps1` 输出 **`逻辑测试：56/56 全部通过`** 且 `exit=0`（2026-10-28 v1.4.4 闸门实跑；历史基线 55/55（v1.4.3）→ 54/54 → 53/53 → 52/52 → 50/50 → 46/46 → 45/45 → 40/40 → 33/33 → 32/32 → 31/31 → 30/30 → 29/29 → 28/28 → 27/27 → 24/24）；
- 每个 `app/test/logic/*_test.dart` 单独 `dart run` 也全绿；脚本输出总数与目录内文件数一致（防假绿灯）。（`项目记忆.md:426-427`、`:658-663`；`9fb0687`、`bcee9c8`）

---

## T5 某供应商不能用 / 稳定 401

### Symptoms 某供应商 key 填了、保存了，发消息却失败（401 / 无反应）。
### Diagnosis 1. **不要先怀疑 key** —— 先本地复现拿原始报文。2. 核对**产品线**：同厂商不同产品线 key **不通用**（Kimi 的 `kimi-coding` 是会员订阅专用、只认 OAuth Bearer；开放平台 key 必须选 `moonshotai-cn` 或 `moonshotai`）。
3. 核对端点可达性（`curl` 假 key 应返回规范错误 JSON）。4. 核对 `credential.key` 格式为 `{"type":"api_key","key":"…"}`。
### Root Cause 历史真因（ISSUE-024）：**App 缺项** —— `lib/providers.dart` 没有 `moonshotai` / `moonshotai-cn`，用户唯一能选的 Kimi 选项就是错的。**不是 key 问题、不是凭证格式问题**（首轮曾误归因为「key 含 `=` 被截断」）。
### Fix 1. 解 APK 内 `pi.tgz`，用 managed node 起 RPC：`node <dir>/dist/bundle/cli.js --mode rpc`（`PI_CODING_AGENT_DIR` + `auth.json`），发 `get_state` / `get_available_models` / `set_model` / `prompt`，**直接读原始事件 JSON**。
2. 按原始错误定层：缺供应商定义 ⇒ 只改 `lib/providers.dart`；凭证 UI 在 `provider_card.dart`。3. 真机只验 UI 渲染。
4. 顺带核对 `friendlyError`（hero）与 `piErrorInfo`（气泡）的「认得模式集合」一致，否则同一条错误两个文案。
### Verification
- 本地探针拿到**成功回合**的原始事件（含 assistant 文本、无 `errorMessage`）；真机可保存、可见、有回复；
- 「缺 key」类错误（`No API key for …`，**小写 k**）归因到「前往供应商设置 →」而非兜底；网络类错误 hero 与气泡**文案一致**。（`MEMORY.md:130-134`；`项目记忆.md:542-591`；`4b10c0d`；ISSUE-071）

---

## T6 引擎起不来 / 「引擎资产已过期」提示条

> **2026-10-09 复核**：本机 JDK 实测路径 = C:\Program Files\Java\jdk-22（PROJECT.md §5 要求「先钉 JAVA_HOME=…jdk-22」）；
> 本工作区的历次 v1.1.59~v1.1.74 构建**未显式设 JAVA_HOME** 也成功（Gradle 自行解析到该 JDK）⇒
> 要求实质满足，但**显式钉住仍是推荐做法**（换机/换 shell 时可复现）。

### Symptoms 冷启动时引擎**起不来**；或出现「引擎资产已过期：…停止引擎后点『重装引擎资产』…」；或（历史）运行中改 marker 后回前台**不出提示条**。
### Diagnosis 1. 比对**设备 marker 的 `assetVersion`** 与**内嵌期望值**（`engine_manifest.json`）。**当前合法值 = 12**（2026-10-20 v1.4.1 起，引擎 pi 1.3.0；`engine_manifest.json:1` = `{"assetVersion": 12, "piVersion": "1.3.0"}`）；**历史时点值 4**（phase-56 升级当时）/ **5**（phase-61~85）/ **6**（至 2026-10-07）/ **7**（2026-10-08 起，引擎 1.0.4）/ **8**（v1.2.37 补 jiti）/ **9**（v1.2.38 补依赖闭包）/ **10**（v1.3.0 换代 pi 1.1.0）/ **11**（v1.4.0 换代 pi 1.3.0）—— 引用必须标时点。
2. 区分「冷启动过期」与「运行中过期」（行为不同）。3. 提示条若把内嵌期望值误写成「设备 assetVersion」，是旧文案 bug。
### Root Cause marker 与内嵌 `assetVersion` 不一致 ⇒ 冷启动引擎起不来、运行中改 marker 则提示条不可达。旧实现 `assetsNeedsUpdate` **只在 App 初始化算一次**（`engine_service.dart:98-104`）、回前台不重算，且冷启动过期时引擎起不来 ⇒ 「引擎运行中」与「提示条」**无法共存**（ISSUE-058 修 2 曾构造不出的根因）。
### Fix 1. 点「重装引擎资产」→ 等解压完成（真机曾见 `已解压 9808 个文件…`）→ 重启引擎。
2. **更新 `pi.tgz` / `.so` 必须 bump `assetVersion`**（历史序列 2→3→4→5→6→7→8→9→10→11→**12**；**2026-10-09 实测更正**：本文原写「当前合法值 = 6」；**2026-10-20 更正**：7 为 2026-10-08~v1.2.50 期间口径，**当前 = 12**），否则老用户升级后仍跑旧 pi。
3. 运行中过期已修：`refreshAssetsStaleness()` 只刷 `assetsNeedsUpdate` + marker 实际版本，`reconcile()` 首行调用；**刻意不改** `assetsReady`/不写 status/不碰 `_proc`。
### Verification
- 重装后提示条**消失**且引擎可启动；诊断包内 `settings.json` / marker 值与 `engine_manifest.json` 相等（**当前 12**，v1.4.1 起；**历史** 11 = v1.4.0 / 10 = v1.3.0 / 7 = 引擎 1.0.4 代）；
- 运行中过期 release **无法构造**（无 `run-as`）⇒ 判据为契约测试 `asset_staleness_test.dart`（**21 断言**），变异验证：删 `reconcile()` 里的调用应 **FAIL**；
- 文案并列实际值与期望值：`引擎资产已过期：设备已装 assetVersion 5、内嵌 assetVersion 6，…`。（**示例为历史值**：上一代口径为「设备已装 6 / 内嵌 7」；**当前口径 = 「设备已装 9 / 内嵌 10」** —— v1.3.0 平板实测横幅即「设备 9 / 内嵌 10」，见 `pipocket/releases/VERSIONS-v1.3.0.md:48`）（ISSUE-073:54-130；`6718864`；VERIFY-STALE-ADDENDUM.md A-23）

---

## T7 compact 大会话长时间无响应

### Symptoms 对较大会话发起「立即压缩上下文」后 **>10 分钟无回执**；有时零计费、上下文不变。（手机侧有效对照：`12m46s 无回执` / 跨供应商 `6m50s 无回执`，两供应商都**先扣费**。）
### Diagnosis 1. 先看 `httpIdleTimeoutMs`（默认 **300s**）与 `retry.maxRetries`（默认 **3**）算最坏耗时。
2. 本地 mock 复现：正常 SSE 下 compact 是否秒级完成（曾实测 **697ms**，证明 pi 流程无挂点）。
3. 确认会话足够大：小会话会被**主动短路**（回执 `会话太小，无需压缩（未调用模型）`）⇒ 对照**不成立**。
4. 区分三形态：**stall**（无回执）/ **abort**（3–5 秒被客户端中止）/ **成功**。
### Root Cause stall 出在**摘要请求本身**（provider 接受连接后不吐数据也不结束）；pi 每次尝试等 `httpIdleTimeoutMs`（300s）、`maxRetries=3` ⇒ 最坏 **≈20 分钟**才返回 `Summarization failed: terminated`，期间 0% CPU、不计费。**单因定性已被否证**（手机侧两供应商都 stall）⇒ 须把 App/引擎侧链路重新纳入排查。**stall 定性维持「不可判定」**，⚠️ **不得写成「已解决」**。
### Fix 1. 设置页「网络」组可调 `httpIdleTimeoutMs`（5 分钟默认 / 30s / 1m / 2m / 禁用），写 `settings.json` 顶层键、**重启引擎生效**。
2. 诊断面（**默认关**）：`diagCompactFrames` 落 compact 请求/响应帧 + pi 侧 `compaction*` 帧；**设置页没有 UI 写入入口**，只能改源码重打包或 `run-as`。
3. `engine_log` 轮转出的 `.log.1` **不在导出范围内** ⇒ 事发后**尽快导出**。
4. 长等待前调长 `screen_off_timeout` 并保持亮屏（休眠会让 tap 落空、在飞请求被 `terminated`），**收尾还原 `300000`**。
### Verification
- **stall 判据**：有 `[diag →] type=compact` 而**无**对应 `[diag ←] type=response`（⚠️ 该真机形态**尚未构造过**）；
- **诊断面判据**（已真机 PASS）：一次真实 compact 落盘 4 行、出帧/入帧可区分且带 `elapsedMs=10`；
- **超时生效**：诊断包 `settings.json` 内 `"httpIdleTimeoutMs": 30000`；
- **反例**：回执 `会话太小，无需压缩（未调用模型）` ⇒ 不构成有效对照。（ISSUE-061:17-198；ISSUE-071:91-135；`f72bfb1`、`867efa0`、`6718864`）

---

## T8 诊断包里没有本次失败的错误行

### Symptoms 失败后导出诊断包，**引擎日志段最后一行只是引擎启动**，无本次失败行；8 类错误串 **0 命中**。
### Diagnosis 1. 在包内 grep 错误关键字（`自检|请求失败|Network is unreachable|unreachable`）—— 0 命中即复现。
2. 同时确认**脱敏是否正常**（另一件事，必须分开判）。3. `RPC 层 success:false` 不落盘；只有非 JSON 的 stdout/stderr 会落。
### Root Cause 日志层只保证「引擎 start/exit + 非 JSON 行 + stderr」落盘；**prompt 级错误行实测未达成**（`success:false` 响应帧不进日志）。
### Fix **口径已拍板（phase-86，用户）：收窄验收口径、不改代码。** ISSUE-034 的 PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；「prompt 级错误行落盘」**另立新项并如实标注「实测未达成」**（不写成 PASS）；「扩展日志」分支未拍板、未做。
> 如需 prompt 级可观测，走诊断帧机制（见 T7，默认关），不要指望常规日志。
### Verification
- **脱敏（PASS）**：包内 `sk-[A-Za-z0-9_\-]{6,}` **0 命中**、`Bearer\s+(?!\*\*\*)\S+` **0 命中**；长 token 全为 UUID（实测 65/65）；`auth` 段只列供应商 id。建议另扫 URL query 里的 key（`redactLine` 覆盖不到，已知缺口）。
- **错误行（判据为「未达成」）**：日志段 grep 错误关键字 = **0 命中**，末条仍为 `引擎启动`。（ISSUE-073:11-50；INDEX.md:137；`ph3v/plan.md` G10）

---

## T9 会话切换 / 切工作区点了没反应

### Symptoms 引擎运行中、具备切换条件时单击会话行**完全无反应**：页面停在列表、零变化、**连一条 snackbar 都没有**。
### Diagnosis 1. 先确认是否真的没反应：「当前会话」标记是**纯颜色高亮 + 左侧 accent 边** —— **dump 看不到颜色变化** ⇒ 「dump 字节数不变」**不能**证明没切换。
2. 看是否有 toast：失败路径**有**提示（`切换失败：…`、`引擎未运行`）⇒ **没提示本身就是异常信号**。3. 查 `switchSession` / `newSession` 是否检查 `r['success']`。
### Root Cause ① `_continue()` 首句 `if (file == _sess.currentSessionFile) return;` —— 同会话点击直接 return、无提示；
② `switchSession()` 调 `rpc` 后**不检查 `r['success']`**，而 `EngineService.rpc()` 对任何 `response` 帧都直接 `complete(obj)`、不因 `success:false` 抛异常 ⇒ 失败即静默 no-op。
**真实缺口**：成功后**既无文字反馈、也不跳页**。
### Fix phase-86 已修：① 新增 `_rpcSucceeded` / `_ensureRpcOk`，`switchSession` 在同步会话文件**之前**校验成功位、失败抛 `RpcException`，`newSession` 同口径；② `_continue()` 同会话守卫改 `_toast('已是当前会话')`、成功路径补 `_toast('已切换到：<title>')`（**刻意不跳页**）。
③ **同族缺口仍在**：`forkFrom` / `cloneSession` / `exportHtml` / `set_session_name` / `renameCurrent` 仍不校验 `success`。
### Verification
- 同会话点击 → toast **`已是当前会话`**；草稿会话下点历史会话行 → **真的切换成功**（聊天页显示 `13 条 · $0.04`）+ toast `已切换到：…`；
- `renameSession` 失败路径出现 toast「重命名失败」；**不要**再用「dump 字节数不变」当判据。（ISSUE-075:1-131；`6718864`）

---

## T10 `pi install` 某来源装不上

### Symptoms 报 `spawn git EACCES` / `spawn npm ENOENT` / `Path does not exist`。
### Diagnosis 1. 确认来源**带了前缀**：`npm:` / `git:` / `https://` / `ssh://` / `./` —— **裸名字报 `Path does not exist`**。
2. ⚠️ **`pi` 参数错误时退出码仍是 0** ⇒ 判成败要**看输出文本**，不是 `exitCode`。3. 装包后计数不刷新，先切一次 Tab 触发 `_reload`。
### Root Cause
| 来源 | 状态 | 原因 |
|---|---|---|
| `git:` / `https:` / `ssh:` | ❌ | `spawn git EACCES`；补 git 判 **NO-GO**（SELinux 拒 exec 私有目录文件） |
| `npm:` | ✅（phase-86 起） | 原 `spawn npm ENOENT`：资产不含 npm、沙盒 PATH 不含 App 目录 ⇒ 现由内置 npm 11.19.0 + `npmCommand` 注入解决 |
| `./local/path`（含裸相对名） | ✅ | **不需要 npm、不需要 git** |
| 设置页 skills/extensions/prompts/themes 本地路径 | ✅ | archify 经 skills 路径加载成功 |
### Fix 1. `git:` 系列**不要**再补 git 二进制（NO-GO 已定论）。2. `npm:` 需**先装好引擎资产**；⚠️ `extractNpm` 降级修正发生在 v1.1.10 构建**之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法，**随下一版交付**；bash 里裸 `npm`/`npx` 是否可用**未验证**。
3. 本地路径用**裸相对名**输入即成功，**别以 `/` 开头**（输入法会把 `/` 补成学过的路径）。4. 移除包要用 `pi list` 里的**同一条 target 串**（裸包名报 `No matching package`，属 pi 路径键语义）。
### Verification
- `pi install npm:is-number` → `packages` **0 → 1 项**；`pi remove npm:is-number` → `removed 1 package, and audited 4 packages in 495ms`（audit 真跑 = npm 完整可用）→ 回 **0 项**；
- 诊断包 `settings.json` 含 `"npmCommand": ["…/libnode.so", "…/npm/bin/npm-cli.js"]`（只在入口存在时注入 ⇒ 同时证明资产已真机落盘）；
- 反例：`pi remove is-number`（裸包名）→ `No matching package found`（退出码 1）。（INDEX.md:211-216；`6718864`、`9539fde`）

---

## T11 引擎「没起来」的误判

### Symptoms `ps | grep node` 抓不到进程 ⇒ 判「引擎没起来」。
### Diagnosis 1. **子进程名是 `pi` 不是 `node`** —— `grep node` 抓不到 ≠ 引擎没起来。2. 用 `ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '`，**PPID 应等于 App 主进程 PID**。
3. 前台 Service 用 `dumpsys activity services com.pipocket.pipoc`（PiPoC）或 `com.pipocket.pipog`（PiPoG）看 `isForeground`（v2 双 flavor；单包名 `com.pipocket.pipocket` 已不再交付）。
4. ⚠️ 别把**静态文案**当判据：`engine_active 标记 存在 · 重开自动拉起` 在引擎已停止时也照写。5. ⚠️ 「App 重启后引擎没自动拉起」**跟随 force-stop 之前的引擎状态**，属预期行为、非缺陷。
### Root Cause 用**错误的观测对象**（进程名）代理「引擎是否运行」，而真实标识是 UID + PPID 关系。
### Fix 改用 `ps -A -o PID,PPID,USER,NAME` 按 UID 过滤，并核对 PPID 指向 App 主进程。
### Verification
- 该命令能列出 `pi` 进程，且 PPID == App 主进程 PID（曾实测 pid 6262 `pi`、PPID=19602）；
- `dumpsys activity services <包名>` 显示 `isForeground=true`；引擎退出后该行消失。（`MEMORY.md:115-117`；`项目记忆.md:360-362`；INDEX.md:210）

---

## T12 无 shell 时怎么读 commit 历史

### Symptoms 执行环境没有可用 shell（或 coreutils 缺失），但需要 commit 历史 / 某 phase 的哈希。
### Diagnosis `pipocket/.git/logs/HEAD` 是**纯文本文件**，可直接 read —— 每行 = 一次 ref 更新。
### Root Cause 不是故障，是**取证手段**：reflog 不经过任何命令即可读取，是受限环境下的只读证据来源。
### Fix 用 read 直接读；行格式为 `<旧哈希> <新哈希> <作者> <时间戳> <时区>\tcommit: <phase 标题>`。
> ⚠️ 它不是工作区文件，**不在 `git status` 输出范围内** ⇒ 「git status 干净」不能反推它不存在。
### Verification
- read 返回非空（当前 **115 行**，phase-01 → phase-86）；
- 能直接读出目标 phase 的哈希与标题（`6718864` = phase-86；`4cbd072` = phase-56）；引用的哈希在该文件中**同时**作为「新哈希」出现。（`.git/logs/HEAD`）

---

## T13 shell 工具不可用（两种成因，别误诊）

### Symptoms 调用 shell 类工具（`bash` / `pwsh`）失败或命令找不到（`command not found`）。
### Diagnosis **先分清是哪一种** —— 两者根因与处置完全不同：
| 症状 | 成因 | 处置 |
|---|---|---|
| 调用直接报错（如 `ctx.shell.execute is not a function`） | **harness 渐进披露未解锁**该阶段工具 | 查当前阶段并推进解锁；**不是环境缺东西** |
| 能跑，但 `ls`/`cat`/`grep`/`tail` 等全 `command not found` | **旧 WorkBuddy 环境**缺 coreutils（时点事实） | 用全路径 `…\PortableGit\…\usr\bin\*.exe`；`git` 在 `cmd/git.exe` |
### Root Cause 「工具不可用」是**症状**不是根因：① **平台层**（工具未解锁 ⇒ 调用被拒）；② **环境层**（shell 在但缺 coreutils）。`MEMORY.md` 那条「Bash 工具 coreutils 缺失」是**旧环境**的时点记录。
### Fix 1. **先查阶段解锁状态**，再查环境缺件 —— 顺序反了会把「工具没解锁」误诊成「环境缺 coreutils」。2. 确认缺件时用全路径二进制。3. 完全无 shell 时改走只读证据（见 T12）。
### Verification
- **解锁类**：阶段推进后同一条命令返回正常 stdout；
- **环境类**：`<全路径>/ls.exe --version` 能执行而裸 `ls` 报 `command not found`；
- 两种判据互斥：解锁后裸命令仍 `command not found` 才是环境缺件。（`MEMORY.md:124-127`；VERIFY-STALE-ADDENDUM.md A-24(3)）

---

## release 版整页空白（内容区全白，rail 正常）

### Symptoms
真机 release 包打开某页只见背景/侧栏，**内容区全白**；同页在 debug 下会显示红色错误框。

### Diagnosis
1. `adb logcat -d | grep -i flutter` 在 release 下**通常抓不到**（日志被过滤）⇒ 别把「没日志」当「没异常」；
2. 用「上一个能渲染的版本 / 本次改动」做二分（本例：签名条从引擎栏搬到引擎页顶部后首次出现）；
3. 检查新增或移动的布局里有没有 `CrossAxisAlignment.stretch`、`Expanded` 用在无界高度、`Spacer` 在无界 Column 中等。

### Root Cause
组件挂在 `ListView` / `SingleChildScrollView`（高度无界）里却用了 `CrossAxisAlignment.stretch`
（要求交叉轴有界）⇒ build 期抛 unbounded/infinite height 异常；**release 不画红屏，只留空白**。

### Fix
去掉 `CrossAxisAlignment.stretch`（或包 `IntrinsicHeight`，或给明确高度）。见 `LESSONS.md` L24（原引 L22 有误：L22 是「转引的证据必须回源」）。

### Verification
真机重装后截图确认内容渲染（本例 `_scratch/design-gap-2026-10-08/10_crop.png`：
引擎页首屏签名 KPI 条 + 「引擎运行中」卡 + 4 个 KPI 卡全部可见）。

---

## T14 自动化验证里「从某一步开始全部失效」（真凶常是更早的一次 BACK）

### Symptoms
脚本前半段截图正常，从某一套主题/某一页开始：截图**方向变了**（横屏变竖屏）、rails 定位全失败、
页面切换「静默无效」，但截图**看起来还有内容**（非白比很高）。

### Diagnosis
① 看 `mCurrentFocus`：若为 `com.miui.home/...Launcher` ⇒ **App 已退出**，后续一切都在桌面上做；
② 看截图尺寸：与预期方向不符即判 FAIL（`wm size` 报自然尺寸，**不随旋转变化**，只能信截图）；
③ 回溯脚本里所有 `input keyevent 4` / `input keyevent 27`。

### Root Cause
PiPocket 的**设置页与推入子页按 BACK 会直接退出 App**（不是回上一页）。桌面是竖屏、非白比 ≈0.99，
于是「方向变了 + 页面没变」被误读成主题/布局问题（本轮实测：一次 BACK 污染了一整段脚本）。

### Fix
1. 自动化**禁用 BACK**：页间切换走应用内导航（rail / 按钮）；
2. 需要「回到干净状态」用 `am force-stop <pkg>` + `monkey -p <pkg> -c android.intent.category.LAUNCHER 1`；
3. 每个阶段加**前台包名断言 + 尺寸断言**，不满足立即失败（不要继续跑）。

### Verification
每张关键截图都记录 `mCurrentFocus` 与尺寸；重跑后全阶段包名恒为 `com.pipocket.pipoc`。

---

## T15 设置页开关「按关键字定位」会拨错行（并留下未还原的状态）

### Symptoms
按「含某关键字的行 → 该行右侧开关」定位并点击后，目标开关**没变**，而**另一行**的开关被拨动（本轮：把『自动压缩』拨成 OFF）。

### Diagnosis
`uiautomator dump` 里卡片是**容器节点**，其 `content-desc/text` 会**吞并整张卡的文字** ⇒「含关键字的最小节点」仍可能是容器，
其 y 跨度覆盖多行 ⇒ 取到的右侧开关属于别的行。

### Root Cause
用文本匹配推坐标，而不是用控件本身的状态属性。

### Fix
1. 先**枚举**该卡内全部开关（点击节点、尺寸 < 200×200、在控件列），**按 y 排序**并逐个读 `checked`；
2. 用行序（第 1/2/3… 个开关）+ 行标题文本双重核对；
3. 每次写操作后**复读 `checked`** + 截图，再进入下一步；
4. 验证结束**逐项还原**并复读（本轮：自动压缩 ON / 自动重试 ON / 诊断帧 OFF）。

### Verification
每个开关都有「拨前 checked → 拨后 checked → 还原后 checked」三段记录（本轮 `op6/op7/op8` 日志）。

---

## T16 聊天输入框（composer）按文本找不到（**已更正**：它在语义树里，只是没有 text/content-desc）

> **已更正（2026-10-10 A7 审计实测）**：原结论「composer **不在** uiautomator 语义树里」是**错的**。
> 实测节点 = `class="android.widget.EditText"`、`text=""`、`content-desc=""`、**`hint="输入消息，或继续输入命令名…"`**、
> `clickable="true"`、`focusable="true"`、`bounds="[1060,1891][2270,1996]"`（横屏 3200×2136）。
> 当年之所以「找不到」，是因为只匹配 `text`/`content-desc`，**没有看 `hint` 属性**。

### Symptoms
按 `输入消息，或继续输入命令名…` 搜 `text`/`content-desc` 找不到输入框；`input text` 看似"没反应"（其实是没聚焦）。

### Diagnosis
dump 出的 XML 里搜 **`hint=`** 与 `class="android.widget.EditText"` 即可定位；同屏还有会话页搜索框（`hint="搜索会话（标题 / 目录）"`）。

### Root Cause
Flutter `TextField` 的提示文案走 **`hint` 属性**（空值时 `text`/`content-desc` 都是空串），不是 `text`。

### Fix
1. 定位：按 `class=EditText` / `hint` 匹配，或直接用**标定坐标**聚焦（横屏 `(1735,1970)`、竖屏 `(1163,3017)`）；
2. `adb shell input text`：空格写 `%s`；`/` 可直接输入（**不要**写成 `%2F`——那会变成普通文本被发给模型！）；
3. 发送用 `input keyevent 66`；发完必须截图 + dump 复核回执。

### Verification
`/tree`、`/import` 均能在 composer 里输入并得到回执（`op3`/`op10`/`op12` 截图）；
2026-10-10 A7 审计直接打印出上述节点属性（证据 §17）。
---

## T17 登记扩展后引擎起不来（崩溃循环）——先删登记恢复，再看 stderr 是否 `Cannot find module 'jiti'`

### Symptoms
设置里登记过扩展（`--extension` 卡或 `extensions` 路径列表）；重启引擎后 = `引擎异常（已自愈 3 次）`、`pi` 进程不存在、
聊天页显示「引擎未运行」；引擎日志 stderr 反复出现 `Failed to load extension "…": Cannot find module 'jiti'`。

### Diagnosis
1. 引擎页「导出诊断包」→ pull `/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/` 最新文件 → 搜 `Failed to load extension`；
2. 若为 `Cannot find module 'jiti'`：`tar -tzf pipocket/app/assets/engine/pi.tgz | grep jiti`
   （只有 4 个 loader 文件、无 `node_modules/jiti`）＋ 看 `pi-apk/package.json` 的依赖声明 ⇒ 即 ISSUE-098。

### Root Cause
pi 1.0.4 的扩展 loader 统一 `export { createJiti } from "jiti"`（.ts/.js 同路径）；
**历史（assetVersion 7，v1.2.36 及更早）**：`pi.tgz`/`npm.tgz` 未打包 jiti 依赖，加载失败对 pi 是**致命**的（直接退出 → App 自愈 3 次后判异常）。

### Fix
1. **先恢复可用**：设置 →「扩展（重启引擎生效）」删 `--extension` 卡；「extensions（本地扩展路径）」编辑器**清空并保存**
   —— **两处都要清**（只清一处引擎仍会崩）→ 启动引擎；
2. 真修复见 ISSUE-098（重打包带 `node_modules/jiti` + 「依赖清单 ↔ tgz 成员」对账）；修复前不要再登记扩展。

### Verification
删除两处登记后手动启动 ⇒ `引擎运行中（已自愈 0 次）`；诊断包/设置快照 `"extensions": []`。
对照实验见 `_scratch/phone-closeout-2026-10-10/README.md` §6/§9。

### 已修复（2026-10-11，v1.2.37 / 226）与该故障的操作要点

- **根治**：`pi.tgz` 补 `pi-apk/node_modules/jiti@2.7.0` + assetVersion **7 → 8**（ISSUE-098 §8）。此后登记扩展 → 引擎可正常运行（平板实测）。
- **升级后必须做的两步**（顺序不能反）：① 引擎页点「重装引擎资产」（**引擎须处于停止态**）；
  ② 判据看**「引擎资产已过期：设备已装 assetVersion N…」横幅消失**——**不要**用 KPI 卡的 `assetVersion`（那是 APK 内 manifest，恒为新值）⇒ 会假 PASS（LESSONS L62 ①）。
- **登记扩展路径时**：若输入被输入法污染（`input text` 与逐字符 `keyevent` 都可能被合成拼音），先 `adb shell ime disable <id>`，
  输入并复读确认字面一致后再保存，最后 `ime enable` + `ime set` 恢复（LESSONS L62 ②）。
- **扩展 confirm 弹层**：按钮是 **是/否**；弹层期间 rail 不在 dump 里，先关弹层再导航（LESSONS L62 ④）。

---

## T18 Flutter 因 Android Studio `.home` 缺失退出 —— 用 Gradle 等价构建并恢复镜像 buildMode

### Symptoms
`flutter build apk` 在任何实际编译前退出 1：`Flutter failed to read a file at "…\\AndroidStudio2026.1.1\\.home"`；旧 APK 仍留在输出目录。

### Diagnosis
1. 不要把旧 APK 当新候选：先记录其 sha256，构建日志没有明确 `Built` / `BUILD SUCCESSFUL` 就停止；
2. 直接重试一次仍相同后，检查镜像 `app/android/local.properties` 的 `flutter.buildMode/versionName/versionCode`；
3. 历史正式 release 路线见 `pipocket/verification/release-gate-2026-11-04/README.md:9-11`。

### Root Cause
Flutter 启动器读取已迁移的 Android Studio 配置时退出，Gradle 本身可以独立构建；直接 Gradle 不会自动修正镜像的 buildMode/version。

### Fix
1. 备份镜像 `local.properties` 原文和 sha256；仅临时把 `flutter.buildMode` 改为目标模式，版本与 pubspec 对齐；
2. 在镜像 `app/android` 前台执行 `:app:assembleDebug`（或既有 release 任务）`-Ptarget-platform=android-arm64 --no-daemon`；
3. 构建结束无论成败都逐字节恢复 `local.properties` 并复核哈希；新 APK 必须与旧包不同，再校验 badging/ZIP/ABI/证书。

### Verification
2026-11-20 debug 候选：Gradle 一次 `BUILD SUCCESSFUL in 1m 48s`，`com.pipocket.pipoc.debug / 1.4.4-debug /253`；镜像配置恢复 sha256=`BC97A9E7…4034`，APK 三方哈希一致。证据 `docs/pi-1.5-handoff/lead/takeover-stabilization-2026-11-20/`。

---

## T19 Flutter run/attach 长时间无 VM Service —— 先区分连接阻塞，不能算产品 FAIL

### Symptoms
`flutter run --use-application-binary` 部署后没有 URI，或多次 attach 只有 `Waiting for a connection…` / `Connection closed before full header was received`；日志可能主要是 MIUI 桌面等系统 Flutter 页面。

### Diagnosis
1. 先确认目标 isolate 和 library 是否实际取得；只有 URI 文件或迟到 URI 不等于 WebSocket 握手成功；
2. 多 Flutter App/系统桌面并存时，普通日志发现可能选错目标；优先用指定 APK 的 `flutter run`，不要把 attach 的 `--app-id` 当可靠过滤；
3. 在连接成功后先做最小 DDS canary，再决定是否能部署 probe；canary 未成功时 R10/R9/R12 均为零覆盖，不是产品测试失败。

### Root Cause
设备发现、端口转发、WebSocket 握手与产品生命周期是不同阶段；目标 isolate 未获得时，任何产品行为断言都缺少输入。

### Fix
1. 保留 run/attach stdout/stderr 和连接原文，不做无区分度的重复 attach；
2. 退出本轮启动的 Flutter 宿主与控制器，使用同一 Android CLI 去掉 `--debug` 恢复正常 App 页面；
3. 未写入的 probe 配置明确记零；后续需要可区分目标 App 的可用 VM service/Android MCP 路径再重跑。

### Verification
2026-11-20 本轮 DDS canary 未执行，R10/R9/R12 设备探针均 UNKNOWN；Flutter 宿主已退出、最终聊天页引擎未运行，未写入 probe 配置。原始证据在同上归档 `evidence/device/`。

---

## 规范依据（standards.txt）

模板与定位来自 `standards.txt` §2「TROUBLESHOOTING.md：具体故障怎么解决」（原文 `:66-112`）：小节名 `### Symptoms / ### Diagnosis / ### Root Cause / ### Fix / ### Verification` **逐字取自该节示例**（原文 `:74-108`）；定位是「**以后再次遇到这个错误，照着 Runbook 排查**」（原文 `:110-112`）。
`### Fix` 与 `### Root Cause` 在原文示例里丢了 `###` 标记，本项目**补全为标题**（内容口径不变）。
文末职责表中本文件一行 = 「TROUBLESHOOTING.md ｜ 具体问题怎么排查 ｜ 出故障时」（原文 `:319`）；踩坑生命周期中本文件 = 「可复现问题 → TROUBLESHOOTING（怎么解决）」（原文 `:219-248`）；三者关系树中对应「怎么解决？」分支（原文 `:150-158`）。
