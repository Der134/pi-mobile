# DS1-after-lead16-R1：证据更正与宿主测试超时隔离

**一句话**：本轮不重跑慢套件、不改产品、不改共享文件，只做三件事——(1) 用原始机器事件把上一轮报告的关键数字与时间基重新算一遍并逐条更正；(2) 用真实测试框架 + 受控缝证明「单用例超时不会取消未完成 Future，同进程下一项会读到同一安装状态」，并给出逐用例独立进程入口；(3) 把 182 成员封存清单之外的清单自身与 checks/SHA256-VERIFY.json 补成完整哈希。任何能力或性能状态都不因本轮提升。

**FACT 事实｜本轮没有做**：没有改 `app/lib/**`（无产品补丁）；没有改任何测试断言/门限；没有改原封存交付；没有写共享 `pipocket/`；没有设备命令；没有读用户 auth.json / 真实凭证；没有模型请求或计费。

---

## 0. 结论摘要（先看这 8 条）

| # | 结论 | 证据 |
|---|---|---|
| 1 | leader FINAL16 34 例整套：**30 success / 2 failure / 2 error**，visible 34、hidden 15、事件跨度 **464,856 ms**、进程墙钟 **467.535 s**、exit 1 | `checks/HOST-EVENTS.json`；`FINAL16/host-COMMAND.json` |
| 2 | 上一轮 §2 的 17/18 与 46/47 **四个数字本身正确**，但同一张表**混用两个时间基**（17/18 行以 17 开始为基准，46/47 行以整套开始为基准） | `checks/RECOMPUTE-1718-4647.json` |
| 3 | 上一轮写的「墙钟 467.545 秒」**与源不符**，源为 **467.535 s** | `FINAL16/host-COMMAND.json:seconds` |
| 4 | 上一轮自己的 `checks/raw/host.stdout.jsonl` **不是 34 例那次的原始流**：它只有 61 个可解析事件、17 个可见用例、最后一条是 testStart(testID 30)，即 attempt-2 的截断流；34 例 attempt-1 的**原始流已被覆盖**，只剩派生物 `host-PARSED.json` | `checks/RECOMPUTE-1718-4647.json` → attempt1_parse_only |
| 5 | 「解码 533 ms 只占 0.5%」**两处不成立**：精确比例 **0.5917%**（不是 <0.5%），且 533 与 90,087 来自**两次不同的探针运行**，只是跨运行比值 | `checks/RATIO-CACHE.json` |
| 6 | 冷/热缓存归因**没有任何采集**：无页缓存指标、无受控冷热交替；81.8–120.1 s 的离散是 FACT，归因是 UNKNOWN | `checks/RATIO-CACHE.json` → cacheState |
| 7 | 「外部进程删了夹具」**无当时证据**；EXTERNAL-DELETION.json 只证明 03:29:29 那一刻没有缺件（before==after，rebuildNeeded=false）；授权清理记录 0 命中且发生在该轮结束之后 | `checks/DELETION-ATTRIBUTION.json` |
| 8 | 超时隔离：同进程下一项确实读到同一安装状态（1 ms 后开始、守卫仍持有）；**逐用例独立进程**下该污染不存在；真实入口 + 真实资产在 **2 s 预算**下复现了 leader 日志里 47 的原文错误，5 秒完成 | `checks/TIMEOUT-ISOLATION.json` |

---

## 1. 环境、身份与所有权（FACT）

| 项 | 值 | 证据 |
|---|---|---|
| 入口 | 每条命令经 `D:\PiAndroidDispatch\pi-1.5-final-20261106\Run-DS1.cmd`（内部调用 F 盘 `Use-ProjectTemp.cmd`） | `checks/ops/*`；`scripts/invoke-op.ps1` |
| TEMP/TMP/TMPDIR 实际落点 | `D:\PiAndroidTemp\temp`（当前进程 + python/node/pwsh 子进程均为该值，PASS） | `checks/ENV-VERIFY.json` |
| 自有任务根 | `D:\PiAndroidTemp\workspaces\DS1-after-lead16-R1-20261106-045537`（唯一，无其他 worker 目录） | `checks/ops/*` 的 cwd 字段 |
| 工具链 | Flutter 3.47.5 / Dart 3.13.4（`F:\flutter-sdk`）；git 2.55.0.windows.5；Python 3.14；Node `D:\Programs\nodejs` | `checks/ops/raw-flutter-version.txt`、`checks/ops/pub-get-offline.*` |
| 模型/思考 | 运行标签 `magpie/auto/deepseek-v4.1-flash`；**思考开关与档位不可见 → UNKNOWN**（不虚构 high） | 本会话运行上下文 |
| 派工边界 | 未另派 worker（派发文件明禁）；未自批交付 | 本报告 |
| 只读输入 | 共享源码 `F:/workspace/pi-mobile/pipocket`、已封存 handoff、`D:/PiAndroidDispatch/...`、FINAL16 | `INPUTS.json` |

**FACT｜固定输入自核**：candidate-source.zip sha256 `7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`、427,334,154 B、622 成员；我本轮自行解包到任务根：622 文件 / 546,271,380 B / 1.11 s（`checks/EXTRACT-R1.json`）。pi.tgz `0b38ddf1…b3c505` 与 npm.tgz `cb7359b4…052866` 由夹具脚本 assert 实际校验通过（`checks/fixtures-prep-r1.json`、`checks/FIXTURE-SCRIPT-COPY.json`）。engine_manifest.json 本轮另做独立校验，见 `checks/INPUT-HASHES.json`。

---

## 2. 原始事件重算：17/18 与 46/47（FACT）

数据源：leader `FINAL16/host.stdout.jsonl`（34 例全套，sha256 记在 `checks/HOST-EVENTS.json`），事件帧 `dart test --machine`，`--concurrency=1`。

| testID | 用例 | 结果 | 相对整套开始 | 用例耗时 | 结束（相对整套） |
|---|---|---|---|---|---|
| 17 | fresh case fresh keeps the common settings lock contract | error（TimeoutException 120 s） | **66,267 ms** | **120,018 ms** | 186,285 ms |
| 18 | fresh case fresh-bad-manifest keeps… | failure（StateError） | **186,286 ms**（= 17 结束后 **1 ms**） | **272 ms** | 186,558 ms |
| 46 | first save prepares bundled runtime then takes the common lock | error（TimeoutException 120 s） | **324,515 ms** | **120,008 ms** | 444,523 ms |
| 47 | first save fails closed if bundled runtime cannot be prepared | failure（RpcException 安装正在进行） | **444,525 ms**（= 46 结束后 **2 ms**） | **292 ms** | 444,817 ms |

**FACT｜更正**：上一轮 §2 表格里那些数字（66,267 / 120,018 / 120,019 / 120,291 / 324,515 / 444,523 / 444,525 / 444,817）都与原始事件吻合，但 **17/18 那四行是以 17 的开始时刻为基准**，而 **46/47 那四行是以整套开始为基准**——同一张表混了两套基准，读者会把 46 的「+444,523」当成 46 自己的耗时。正确写法应显式分「相对整套」与「用例自身耗时」两列（上表）。

**FACT｜观测 vs 因果**：
- 观测：17 的 testDone 在 186,285，18 的 testStart 在 186,286；46 的 testDone 在 444,523，47 的 testStart 在 444,525。
- 观测：17/46 的错误文本都是 `TimeoutException after 0:02:00.000000: Test timed out after 2 minutes.`
- 观测：18 的错误是 `Expected: 'EngineAssetsNotInstalledException'`；47 的错误含 `Bad state: 引擎资产安装正在进行`。
- 因果（上一轮的 INFERENCE，本轮用受控实验支持）：18/47 是**被前一条未完成安装污染的受害者**，不是独立锁缺陷。推翻条件：单独在新进程跑它们仍失败。**本轮实测**：47 的真实用例单独新进程 **success 161 ms**（`checks/SUITE-STATUS.json`）；上一轮 per-file 日志里 18 的同类用例单独跑 **success 211 ms**。

**FACT｜上一轮自己的整套日志归属（重要更正）**：交付的 `checks/raw/host.stdout.jsonl` 只有 **61 个可解析事件 / 17 个可见用例 / 末尾是 testStart(testID 30)**、跨度 288,797 ms、没有 `done` 事件——它是 **attempt-2 被中止时的截断流**（`checks/ABORTED-RUN-attempt2.json` 也自述「停在 test 30」）。而 `checks/raw/host-PARSED.json` 声称源是同一路径、可见 34 例、计数 29 success/3 error/2 failure、最后事件 424,082 ms——说明 **attempt-1 的原始流在 attempt-2 写同一路径时被覆盖**，34 例整套的逐例原始数据已不可复算，只剩派生物。

**INFERENCE｜影响**：上一轮 §7「一体化整套 attempt 1：29/2/3」的**计数**与其派生物一致（`host-PARSED.json` counts 相同、attempt-1 墙钟 426.036 s 与 lastEventRelMs 424,082 自洽），但**逐例原始证据已丢失**；任何需要逐例时间戳的复核只能引用 §2 的 leader 日志。

---

## 3. 533/90087 比例与冷热缓存（FACT / UNKNOWN）

**FACT｜精确值**：decode 探针 pi 129 ms + npm 404 ms = **533 ms**；无门整套首存探针 total = **90,087 ms**（`checks/raw/probe1.json` 的 `totalMs` 与 phase 时间线 03:01:43→03:03:13）。比值 = **0.591650%**（不是「<0.5%」；若真要 <0.5%，533 ms 对应的总量需 ≥106,600 ms）。

**FACT｜两者不同轮**：90,087 ms 出现在 `probe-budget-probe3-budget`（runnerStartedAt 03:01:33、processSeconds 103.5）；decode 129/404 出现在 `flush-attribution-probe3-attrib`（runnerStartedAt 03:03:17、processSeconds 35.6）。**这是跨两次进程运行的比值，不是同一次事务内的占比**。

**UNKNOWN｜冷/热缓存**：上一轮 17 处 cache 相关文字全部是叙述（warm file cache / colder cache / cache-noise band），**没有任何缓存状态采集**：没有页缓存或文件缓存指标、没有 drop caches、没有受控冷热交替。可复算的只有 17 的观测量散：

| 来源 | 结果 | 用例耗时 |
|---|---|---|
| leader 34 例整套（testID 17） | error | 120,018 ms |
| 上一轮 attempt-1（仅派生物） | success | 81,756 ms |
| 上一轮 attempt-2（保留日志） | error | 120,070 ms |
| 上一轮单例新进程 | success | 118,249 ms |

**INFERENCE**：同一用例在本机 81.8–120.1 s 之间离散是 FACT；把离散归因于冷/热缓存 **UNKNOWN**（缺：每轮缓存指标或受控冷热分组实验）。补证者：下一轮 DS1 或 leader 指定宿主。

---

## 4. 外部删除 / 重建：分别列证据（FACT / UNKNOWN）

**FACT｜三份源码快照的实际差异**（`checks/DELETION-ATTRIBUTION.json`）：

| 快照 | 条目 | sha256 |
|---|---|---|
| SOURCE-BEFORE.json | 252 | `7892b2b6699d…bec172` |
| SOURCE-CHECK-after-deletion.json | **255** | `45960ecd5474…598023cb` |
| SOURCE-CHECK-final.json | 252 | `7892b2b6699d…bec172`（与 BEFORE **逐字节相同**） |

- 差异只有 **3 个新增 worker 自建探针文件**（`app/test/probe/ds1_budget_probe_test.dart` 等）；**移除 0、内容变化 0**。
- 因此 **文件名 after-deletion 不能当作删除证据**：候选源码一个文件都没少，最终字节回到 BEFORE。

**FACT｜EXTERNAL-DELETION.json 实际证明什么**：`at=03:29:29`，before 与 after 的 pristine pi 6,422 文件、npm 3 文件、native 1、marker true 全部相同，`rebuildNeeded=false`、`ok=true`。它只证明**那一刻**该 worker 自有 fixtures 根里没有缺件、无需重建；**不能**证明曾经发生删除，也不能识别是谁。

**FACT｜「外部进程」归因没有当时证据**：该说法只出现在 `ensure-fixtures.py` 的 docstring 与 `OPEN-ITEMS.json` 的 CSOURCE-EXTERNAL-DELETION 条目里，都是 worker 事后自述；没有当时的目录清单、日志行或进程记录。

**FACT｜已排除的候选**：授权清理目录 `lead/disk-cleanup-2026-11-06/` 的 4 次删除窗口为 04:03:03 / 04:10:24 / 04:13:22 / 04:17:38，**均在上一轮 03:42 结束之后**，且**0 个文件引用** `pipocket-ds1-after-lead16-20261106-023458`；`TARGETS-14.json` 也不含该路径。

**FACT｜该 TEMP 根现已不存在**（删除时间与执行者未记录）。

**Verdicts（分列）**：
- 删除**是否发生** = **UNKNOWN**（缺：02:5x 当时的目录列举/日志；或 03:29 之前那个版本的 EXTERNAL-DELETION.json，已被覆盖）。
- 归因**是否外部** = **不支持**（只有自述；授权清理按路径与时间双重排除）。
- **是否重建** = **UNKNOWN**（重建脚本会在 `rebuildSeconds` 记录耗时，但 03:29:29 这次 need=false 未写该字段，先前记录被覆盖）。

---

## 5. 封存哈希与计数口径（FACT）

源交付：`deepseek-workers/DS1-after-lead16`（182 成员清单）。

| 项 | 实测 |
|---|---|
| 清单条目 | 182；逐条重算 sha256 与字节数：**0 缺失 / 0 不一致 / 0 多余** |
| 字节合计 | 3,144,097（与清单自称一致） |
| 聚合 | 重算 `6c82e36febe3322938e188660b87c8865d5673218ebe43e7695e9361039dfbde` = 清单值 |
| 目录实际文件 | **184** = 182 + `SHA256.json` + `checks/SHA256-VERIFY.json` |
| 清单自身 | `SHA256.json`，30,842 B，sha256 **`0203b9dcfef28d3314ffd111dc717f6bf4b1894bdfbda014fee050ddf7ac0dbe`** |
| 校验文件 | `checks/SHA256-VERIFY.json`，141 B，sha256 **`df12d614cc032c2d4ce64f2f64c676f3e6eb16b71c7f1a79707039c4d9f770b3`** |
| selfSha256 语义 | 该字段 = **sha256(SHA256.json)**，实测精确复现 |
| 目录总字节 | 3,175,080 = 3,144,097 + 30,842 + 141 |

**FACT｜与 leader 独立复核一致**：`lead/ds1-ds3-review-2026-11-06/HANDOFF-VERIFY.json` 记录的 DS1-after-lead16 entries=182 / actualFiles=184 / unlisted 两个哈希，与我本轮重算**逐值相同**（`checks/SEAL-RECHECK.json` → cross_check_leader）。

**FACT**：本轮**没有修改原封存**（只读+重算），也没有把 184 说成 182。

---

## 6. 两测试候选补丁：严格核对（FACT）

对象：派发目录的 `tests-host-fresh-budget.patch`（sha256 `81a378917e88bb8d…`）与 `tests-host-first-save-budget.patch`（`5aff889d52778007…`）。

| 检查 | 结果 |
|---|---|
| 冻结目标哈希 | `ds1_r2_exception_host.dart` 15,187 B / **`2f215dc9…bdf5`**（全 CRLF）；`leader_settings_closeout_test.dart` 11,879 B / **`62fec0d6…bfe`**（全 LF）——与 TEST-PATCH-VERIFY 的 frozenTargetSha256 逐字节一致 |
| 严格内存应用（逐 hunk 精确上下文，无 fuzz） | fresh 2/2 hunk、first-save 1/1 hunk 全部 exact |
| 真实 `git -c core.autocrlf=false apply --check` | 两份均 **exit 0**；`git apply` 后文件哈希与内存结果**相同** |
| 相对 leader v1（`*-narrow.patch` / `*-fixed.patch`） | 可执行代码 sha 相同（`1e917fd1…` / `8a659cb7…`）；差异**仅注释**（8 行 / 4 行） |
| name=fresh 范围 | 保留（`final budget = name == 'fresh'`），`}, timeout: budget);` 括号正确 |
| 归一化哈希 | 声称的 `25d31545…` = 修订文件 **CRLF→LF 归一后**的原样哈希；`95f03c29…` = 该文件原样哈希。规则已复现 |
| 未做的事 | 没有把补丁应用到候选源码、没有编译或跑套件——按任务留给执行者在隔离副本完成 |

**FACT｜一处口径澄清**：上一轮自己产出的 RFC 补丁用的是 `kind == 'fresh'`（会让 fresh-bad-manifest 也拿 240 s）；leader v1/v2 都已收窄为 `name == 'fresh'`。因此「相对 v1 仅改注释」只在**以 leader 的 `*-narrow.patch` 为 v1** 时成立；以 worker 的 RFC 补丁为基线则不成立（范围条件不同）。本轮按 leader 基线核对并在此分列。

---

## 7. 超时隔离实验（真实框架 + 受控缝，FACT）

### 7.1 设计与边界
- 运行器：真实 `flutter test --no-pub --machine --concurrency=1`（与真实 host 套件同一 runner，package:test）。
- 受控缝：探针安装耗时与用例预算来自 env（`DS1_ISO_INSTALL_MS` / `DS1_ISO_BUDGET_MS`）；真实入口对照用 `DS1_ISO_BUDGET_SEC` 只缩短第一条用例预算。
- **红例保留**：超时那条用例故意保持失败，没有删断言、没有放宽预期。
- 边界（明确）：这是**框架时序证据**，不是真实资产耗时、不是设备结果、不是性能通过。真实入口对照使用真实 asset16 归档与真实产品路径。

### 7.2 五组运行（原始 machine 日志在 `checks/ops/` 与 `checks/iso-results/`）

| 运行 | 预算 | 工作耗时 | 结果 |
|---|---|---|---|
| 同进程探针（phase a） | 1,500 ms | 6,000 ms | 用例3 **error**（TimeoutException 1.5 s）；用例4 **success**（+1 ms 开始，8 ms 结束）→ 读到同一安装状态 |
| 对照：预算覆盖工作（phase b） | 15,000 ms | 6,000 ms | 用例3 success（6,084 ms）；**同一检测用例失败**（guard=false）→ 证明检测器有意义、污染由超时引起 |
| 新进程（对 phase a 同一目录） | — | — | success（15 ms）：`inProcessGuardHeld=false`，磁盘残留仍可见 |
| 真实入口 + 真实资产（2 s 预算） | 2,000 ms | 真实解包（>90 s） | 用例3 **error**（2,014 ms）；用例4 **failure 154 ms**：`RpcException … Bad state: 引擎资产安装正在进行`（`engine_service.dart 1574:7`）——与 leader 日志里 47 的原文一致 |
| 真实受害者单例（原门 120 s 不动） | 120,000 ms | 161 ms | **success**（plain flutter）与 **success 146 ms**（经交付入口），exit 0，无遗留进程 |

### 7.3 观测细节（FACT）
- 同进程探针的下一项记录：`inProcessGuardHeld=true`、`stagingFiles=["chunk1.bin","chunk2.bin"]`、`lockContent="held-by-a"`、`settingsNow={"sentinel":42}`、`writesDuringInstall=2`（6 块里的第 2 块）——即**超时发生时安装只完成约 1/3**，仍在继续。
- **进程退出即止**：该次运行结束后目录哈希/大小/mtime 集合在 **+8 s** 内完全不变；`flutter_tester|dart` 匹配进程数 **0**。
- 真实入口的残留：`r1pair-first-save/support` 有 **606 个 staging 条目**（`.engine-assets-staging-<id>/pi-apk/…`），**无 active marker、无锁**，+8 s 无变化——即被杀进程不再写；该残留形态需要产品侧可见拒绝（上一轮已有对应单例证据，本轮未重复验证其拒绝文本）。

### 7.4 结论
- **FACT**：package:test 在用例超时后**不取消**该用例未完成的异步工作；同一进程/isolate 的下一项**会**读到同一安装状态（本轮 1 ms 后即读到）。
- **FACT**：把用例放进**独立进程**后，该污染不存在（新进程守卫为 false；真实受害者单例两次 success）。
- **INFERENCE**：只要做到「首次超时使该进程停止且不继续下一项」或「每个需要安装的用例独立进程调度」，18/47 这类级联污染就不会发生；**这不等于**产品性能通过，也不改变「240 s 只是候选测试预算」的定位。

### 7.5 诚实披露：一次意外运行
修 `Run-IsolatedHostCase.ps1` 之前，我向 `--plain-name` 传了含空格的名字而入口没加引号，flutter 把名字拆成了多个测试路径，**结果它顺手把整个 closeout 文件按 120 s 原门跑了一遍**：`reset quarantine`（11,622 ms）→ `first save prepares…`（**78,203 ms，success**）→ `first save fails closed…`（135 ms，success），其余是被拆出来的伪路径加载错误。这条**不是通过声明**：意外调用、单次观测、缓存状态未测；原始 machine 日志在 `checks/iso-results/r1after-*.machine.jsonl`，入口的引号缺陷随后已修复并用干净单例复跑验证。

---

## 8. 原整套状态 与 单例隔离状态（分开报告）

**原整套（不重跑，FACT 引用 + 依据）**：
- leader FINAL16：34 例 **30/2/2**，跨度 464,856 ms，墙钟 467.535 s，exit 1（红例 17/18/46/47 原样保留在证据里）。
- 上一轮 attempt-1：34 例 29/2/3（**仅派生物**，原始流被覆盖）。
- 上一轮 attempt-2：中止于 testID 30，保留截断流。
- 上一轮 per-file：closeout 单文件单进程仍是 `first save prepares…` 撞门 120,015 ms → 下一项 384 ms failure。
- **本轮不重跑整套的依据**：派发文件「无需仅为证据更正重复解压慢测试」；本轮新增证据（§7）已由受控缝与真实入口对照独立取得，重跑整套只会新增一次约 7.8 min 的真实解包，不改变任何结论。

**单例隔离（本轮实测，FACT）**：真实受害用例在新进程 **161 ms / 146 ms success**（两次），exit 0，无遗留进程；真实入口 2 s 预算复现污染后，同一受害者单例仍 success。

**未关闭**：240 s 预算是否足以让**完整 9 文件套件**在本机通过 = **UNKNOWN**（需执行者按补丁实跑）；Android 侧首存/reset 墙钟 = **UNKNOWN**（DS6）。

---

## 9. 交付给 DS5 的隔离入口

`entry/Run-IsolatedHostCase.ps1`：**一个需要安装状态的用例 = 一个进程**。

- 参数：`-AppDir`、`-TestFile`、`-NamePattern`、`-Phase`、`-IsoRoot`、`-HardTimeoutSec`、`-ResultDir`。
- 行为：启动真实 `flutter test --machine`（可带 `--plain-name`，含空格名字已正确加引号）；到硬超时只 kill **自己启动的进程树**；结束后统计**自己新增的** `flutter_tester|dart` 进程；输出一行 JSON（argv/退出码/每用例 result+耗时/泄漏进程/日志路径）。
- 实测：真实受害者单例 `入参 → exit 0, success, 146 ms, leakedProcesses=[]`（`checks/ops/real-victim-alone-entry.json`）。
- 建议给 DS5 的用法：把两份「需要真实解包」的用例各自作为独立进程调用本入口；其余不需要安装状态的用例可继续同进程跑。这样即使 240 s 仍不够，也只会**该进程失败**，不会级联污染后续用例。

---

## 10. 残余 UNKNOWN（含补证者）

| ID | UNKNOWN | 缺什么 | 谁补 |
|---|---|---|---|
| U1 | 冷/热缓存是否解释 17/46 的 81.8–120.1 s 离散 | 每轮缓存指标或受控冷热分组实验 | 下一轮 DS1 / leader |
| U2 | 240 s 候选预算能否让完整 9 文件套件通过 | 在隔离副本按补丁 apply→编译→实跑 | 执行者（leader 接收后） |
| U3 | 外部删除是否真的发生过、谁做的 | 02:5x 当时目录列举或 03:29 前版本的 EXTERNAL-DELETION.json | leader（原 worker 交付物内无该证据） |
| U4 | 那次删除后是否真重建、耗时多少 | 被覆盖的 EXTERNAL-DELETION.json 旧版本 / ensure-fixtures 日志 | 同上 |
| U5 | 上一轮 attempt-1 的逐例原始时间戳 | 已被 attempt-2 覆盖的 host.stdout.jsonl | 无（只能引用派生物） |
| U6 | Android 首次保存/reset 墙钟与包体 | 设备实测 | DS6 |
| U7 | 本轮的思考开关/档位 | 运行入口是否暴露 | UNKNOWN（不虚构 high） |

---

## 11. 复跑与索引

- 环境：`python -X utf8 -B D:\PiAndroidDispatch\pi-1.5-final-20261106\Verify-Environment.py` 必须 PASS 后才继续。
- 我的每次实际命令：`OPERATIONS.jsonl`（argv/cwd/时间/退出码/日志路径；早期几条标注 `reconstructed:true` 并给出日志文件路径与 mtime 依据）。
- 证据：`checks/`（结论 JSON + `checks/ops/` 原始 stdout/stderr + `checks/iso-results/` 隔离运行的 machine 日志）、`probes/`（三个探针源码）、`patches/`（候选补丁与「应用后会是什么」的后像，未应用到候选源码）、`scripts/`（本轮全部分析脚本，可重算）。
- 封存：`SHA256.json`（不含自身）+ 交付后双读。

**INFERENCE｜给 leader 的建议（不自批）**：(1) 接受「逐用例独立进程」作为宿主侧隔离手段，而不是继续放大 120 s；(2) 若要保留 240 s 候选，请要求执行者同时提供「超时即停且不继续下一项」的调度证据；(3) 报告冷/热缓存时必须先有采集，否则一律 UNKNOWN。