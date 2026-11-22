# 红队核查：pi 1.5.0 升级计划与 W0–W6 worker 提示词的「可执行性 / 结构 / 依赖 / 验收」

- 核查员：prompt-redteam（独立上下文，lead 派出的只读证据核查员）
- 核查时间：2026-11-04 17:19–17:31 +08:00；现场在核查期间有并发写活动（见 §1.4）
- 核查对象（哈希固定，供 lead 复核）：
  - 计划 `docs/pi-1.5-upgrade-worker-plan-2026-11-04.md`：16,423 B，sha256 `effc70e70b91c9a87701406e3dc51e59eaa98054161357fc5c85944fb6af7ff9`，mtime 15:55:20
  - 根 `AGENTS.md`：18,551 B，sha256 `a7794bf502800038d392a126788e98cdf392e863f96f8fe13d74c3f7ea1c42f1`
  - W0 审计 `docs/pi-1.3-to-1.5-audit-2026-11-04.md`：核查开始时 720 行（旧 hash 与审查记录一致：93c0565e…）；17:27 被另一并发 worker 按 R1–R4 修订为 801 行，当前 sha256 `e6ce837b0711fcfec33900e3fd3c3b8f49e0cc784444873dac3b5099a1c0ca4a`
  - 独立审查 `docs/pi-1.3-to-1.5-audit-review-2026-11-04.md`：20,160 B，sha256 `888bb34a7e7df99b9082e32f72b96807b0395e522ce666bad16e968275d4f803`（未变）
- 基线（只读命令）：根 HEAD `69ec483`（master）、pipocket HEAD `7182ed9`（main）；两仓库已跟踪文件 0 修改；根未跟踪状态行 2,266（`--porcelain -uall` 为 6,006 个文件）、pipocket 52/128。
- 路径说明：本文件内 Windows 路径统一用正斜杠（等价于反斜杠），避免转义歧义；命令语义不变。
- 约束遵守：除本文件外未写入任何路径；未改 docs/、pipocket/、C:/Users/12648/.pi；未安装/升级包；未构建；未跑测试；未操作设备；未发起模型调用；未使用网络。所有结论来源为 read/grep/glob/pwsh 只读命令或 file:line 原文。

---

## 1. 结论摘要

### 1.1 计数

**FACT**：P0 = 4 条、P1 = 12 条、P2 = 8 条。P0 指「按现文本派发会直接产出错误交付或无法完成」，P1 指「会导致返工、验收不可判定或违反硬规则」，P2 指「歧义/口径不一致」。

### 1.2 四条 P0（先看）

| ID | 计划行号 | 一句话 |
|---|---|---|
| P0-1 | L27、L90、L102、L113、L124 | W4 与 W5 的文件写冲突没有任何作用域/合并顺序定义，两者都要动 `app/lib/chat_page.dart`（2,901 行），而计划称「文件不冲突的隔离副本并行、W6 最后整合」 |
| P0-2 | L44、L60、L71、L83、L94、L106、L113、L27 | W0–W5 产出物没有指定路径/文件名，W1–W5 完全没写「产出写到哪里」；W6 却要求「读取 W0-W5 交付及证据」；隔离副本与共享交接目录互相矛盾 |
| P0-3 | L11、L44、L49、L78、L90、L126 | W0 已实际完成（377 项矩阵 + 独立审查 + 17:27 的 R1–R4 补正），但计划全文 0 处引用这两份现成交付，仍要求 W0 从零重做；审查明确「W4 正式验收清单需先完成 R1–R4 补正」（review:99），计划 W4 也未引用 |
| P0-4 | L36、L82、L105、L107、L116、L118 | 共用提示词禁止「覆盖安装」除非本工作包明确授权，但 W3/W5/W6 的设备验证必须安装新 APK 才能看到新功能；没有任何 W 给出该授权，W5 又同时写「设备不可用即未验证」（L105）与验收「手机与平板均有截图」（L107） |

### 1.3 建议 lead 先做的 3 个决定

1. 把 W0 从「执行任务」改成「核对并采用 docs/pi-1.3-to-1.5-audit-2026-11-04.md + docs/pi-1.3-to-1.5-audit-review-2026-11-04.md（固定哈希），并把 W4 输入改为其 §6a/§12 补正后的探针」；否则 W0 重做、W4 漏 R1–R4。
2. 指定唯一共享交接目录（建议 `_scratch/pi-1.5-plan-review-2026-11-04/<worker>/` 或 docs/ 固定文件名）+ 每个 W 的产出文件名，明确隔离副本只用于代码、不用于交付。
3. 明确设备与安装授权：哪台设备在哪个 W 被谁覆盖安装、失败如何回退；设备不可用时的「不装机交付定义」（否则 W5 验收无法判定）。

### 1.4 核查期间发现的并发写活动（提醒，不是对计划的指控）

**FACT**：核查开始时（17:19）W0 审计为 720 行；17:27:25 该文件被改写为 801 行，新增「6a. R1–R4 补正」「12. R1–R4补正回应」，文件同时引用旧哈希 93c0565e…、尾部以 e6ce837b… 结束；审查文件未变（sha256 仍 888bb34a…）。审计尾部自述「根新增未跟踪路径计数已增至55，表明状态在并发变化」。
**INFERENCE**：有另一个 worker 正在执行审查 §3 给出的「W0 补正提示词」（review:103–138）。后果：计划里作为「未来 W0 输入」的矩阵事实上已是「已交付+已修订」文档，计划若不固定哈希就会引用漂移版本。
**UNKNOWN**：该并发 worker 是否被 lead 授权写 docs/；从本会话看不到其任务定义。判定所需：team 任务板与 lead 的派发记录。

---

## 2. 逐节：共用提示词 §三 + W0–W6 的输入/产出/验收/不可执行点

**FACT（计划原文行号）**：共用提示词 L29–37；W0 L41–50；W1 L52–61；W2 L63–73；W3 L75–85；W4 L87–96；W5 L98–108；W6 L110–120。

| 节 | 输入是否指定（路径/文件） | 产出写到哪 | 验收是否可观察 | 无法执行的指令 / 矛盾 |
|---|---|---|---|---|
| §三 L34–36 | 指定要读根 AGENTS/PROJECT/TODO + MEMORY + issues（L34）；未指定「W0 矩阵/审计/审查」等具体产物路径 | 仅要求汇报含「文件清单、证据路径」（L36） | 「只宣称已运行且有输出的检查通过」（L36）可判，但无统一证据格式/目录 | §三 L36 的「覆盖安装除非本工作包明确授权」与 §四 各 W 的设备验证冲突（见 P0-4）；设备纪律只写「前台包名安全门」，未写禁返回键/截图尺寸/composer/开关复读（见 P1-6） |
| W0 L44–49 | 「只读代码及官方资料」（L44），未指向已存在的审计/审查文件 | 「产出 docs 下独立报告」（L44）：无文件名、无目录约定 | L49「矩阵覆盖所有已获取版本变更」——范围由自己获取决定，循环判据 | 若按现文本派发 = 重做已完成工作（P0-3）；L46 要求「逐条查看 TODO 中 2026-11-04 最新项」但未给 TODO 行号/条目标识 |
| W1 L55–60 | 未指定已安装扩展清单从哪读：L56「可安全读取的已安装包来源」无路径；用户已告知「插件已升级很多版本」，计划未把它作为输入事实 | 无（L60 只写验收） | L60「每个实际发现的包都有状态与证据」依赖「实际发现」的清单，清单来源未定义 | L55「先只读盘点」与 L58「在临时隔离配置中运行扩展」自相矛盾（运行第三方代码不是只读）；「临时隔离配置」怎么建、放哪、如何清理未给；触碰 C:/Users/12648/.pi 的边界未定义（P1-9） |
| W2 L65–72 | 「执行共用提示词」+ 官方链接（L68）；未指定现有文件选择/预览代码的文件（L66） | 无路径；L71「交付单一推荐方案」只是内容要求 | L72「每个承诺格式有对应实际验证方法」可判，但「实际验证」在 L70 要求设备/API，设备从哪来未定义 | L70「用可公开分发的真实格式样本验证候选方案」需要写代码/跑解析器，但任务未给工作目录/依赖安装授权；与「只读调查」性质冲突（P2-4） |
| W3 L78–84 | L78「输入 W0 矩阵和项目原有资产打包脚本」——矩阵无路径、打包脚本在仓库中不存在（P1-1） | L83「输出…交 W4」无路径/文件名 | L84「版本和资产实际一致、干净启动、无缺依赖」——「干净启动」无命令/日志判据 | 「项目原有资产打包脚本」不可定位（P1-1）；换 1.5.0 资产会打挂 `asset_bundle_test.dart`（P1-2）；未提构建/装机授权（P0-4） |
| W4 L90–95 | L90「输入 W0/W1/W3」无路径；未引用审计探针规格与审查 R1–R4（P0-3/P1-10） | L94「输出逐项对照表与证据」无路径 | L95「关键事件不丢、不串请求」无事件清单/计数阈值 | L91「实测帧」需要可运行的 1.5.0 引擎与构建产物，计划只在 W6 写构建（P1-3）；L92「隔离配置加载 W1 可测试扩展」隔离机制未定义（P1-9） |
| W5 L101–107 | L101「输入 W2 的固定选型、样本和限制」——W2 不写产出路径 ⇒ 依赖不可满足 | L106「输出支持矩阵、依赖和许可…」无路径 | L107「设备截图可见有效内容」无量化判据；与 L105「设备不可用即未验证」冲突 | 必须改 `chat_page.dart`/附件入口（P0-1）；手机与平板双设备要求与共享设备安全门、未声明设备可用性冲突（P0-4/P1-12）；未提 AGENTS §5.2 的「非白像素比 + 目视」验页规则（P1-6） |
| W6 L113–119 | L113「读取 W0-W5 交付及证据，逐一回源核对」——交付无路径（P0-2） | L118「最终交付精确产物、哈希、证据、局限」无归档位置/模板 | L119「所有承诺项有证据」「任何 P0/P1 未完成时不宣称可发布」——承诺项清单与 P0/P1 定义都不存在（P1-8） | L117 构建一句带过（P1-3）；缺 releases/覆盖、版本号、VERSIONS/HASH-LEDGER/REVIEW-RISKS、verify-release.py（P1-4）；缺十文档回扫可执行判据（P1-5）；「交原 worker 修复」无返工轮次/复验规则（P1-8） |

**FACT（摘录原文）**：
- W0 L44「执行共用提示词。本任务只读代码及官方资料，产出 docs 下独立报告。」
- W3 L78「执行共用提示词。输入 W0 矩阵和项目原有资产打包脚本；任务仅升级内嵌 pi 到固定 1.5.0，不扩大到插件盲升。」
- W6 L113「执行共用提示词。读取 W0-W5 交付及证据，逐一回源核对；在隔离副本依序整合，先核对两个仓库 HEAD 和工作树，不覆盖用户现有工作。」
- §五 L124「W4/W5 在文件不冲突的隔离副本中推进，W6 最后整合。」

---

## 3. 与根 AGENTS.md 硬规则逐条对照

**FACT**：AGENTS 与计划的对照如下。「计划没提」= 计划 0 处提及；「提了但不一致」= 有措辞但缺命令/路径/阈值或与规则冲突。

| # | AGENTS 行号 + 规则 | 计划行号 | 判定 |
|---|---|---|---|
| 1 | L86 构建必须前台跑（后台 2 分钟看门狗） | L117「前台构建纪律」 | 提了但不完整：无命令、无「失败先重试一次」、无后台禁令细节 |
| 2 | L87 镜像目录 F:/workspace/pipocket-rel-build/app + robocopy 排除项 + robocopy/build 两条命令 | L117「按项目镜像目录」 | 提了但不一致：无路径、无排除项、无两条命令要求；实测镜像目录存在（Test-Path True） |
| 3 | L88 构建前确认镜像根 keystore 路径 | L117「先检查 keystore」 | 提了但不完整：无路径（F:/workspace/pipocket-rel-build/releases/pipocket-release.keystore 实测存在；pipocket 侧 keystore 被 gitignore：.gitignore:6 releases/*.keystore） |
| 4 | L89 重打 APK 后必须覆盖 releases/；新命名先查 .gitignore 再 git add -A | 计划 0 处提 releases/ | 计划没提（P1-4） |
| 5 | L90 dart analyze 零问题提交门槛 | L82、L94、L105、L115、L117 | 提了但不一致：无 cwd/命令/判定串（AGENTS L99 要求输出 No issues found）；本会话 Get-Command dart = MISSING（P1-3） |
| 6 | L92–95 禁 CrossAxisAlignment.stretch 于无界父级；改 UI 必须真机截图验页（非白像素比 + 目视） | W5 L107「设备截图可见有效内容」 | 提了但不完整：W5 是 UI 新页/新入口，未提非白像素比、未提该禁用规则 |
| 7 | L97–100 复制前三校验：analyze No issues found / 构建输出匹配 Built build / 新旧 sha256 不同 | L117「确认构建成功和新旧哈希不同后才复制」 | 基本覆盖但缺 Built build 匹配与「analyze 先于复制」的顺序 |
| 8 | L101–105 收尾三项复核：交付 sha256、zipfile.testzip()、镜像/设备三处哈希一致、双次读取 | L117「收尾复核交付文件哈希、zip 完整性、构建镜像与装机文件一致」 | 基本覆盖但缺少方法/工具与「双次读取」 |
| 9 | L109 截图是 oracle；点按坐标从 uiautomator 取，每次点击前重新 dump | W6 L116「每次操作前 dump」 | W6 有，W3/W4/W5 无（P1-6） |
| 10 | L110 flutter test 本机起不来 → 纯 dart 逻辑测试 | L82/L115 提 tools/run-logic-tests.ps1；L94/L105 只写「逻辑测试」 | 部分：W4/W5 未给脚本路径；未写原因/替代边界 |
| 11 | L111 没有证据不得写 PASS；不可判定登记 TODO | §三 L36「不可用时记未验证及 TODO，不伪造 PASS」 | 已覆盖 |
| 12 | L113 转引证据必须回源验证 | W6 L113「逐一回源核对」 | 已覆盖 |
| 13 | L115–116 真机禁用系统返回键；干净状态用 am force-stop + 拉起 | 计划 0 处 | 计划没提（P1-6） |
| 14 | L117–118 每阶段断言前台包名 + 截图尺寸；不满足即 FAIL 不得继续 | §三 L36 只提包名；W6 L116 提包名+截图尺寸 | W3/W5 未重复；§三 缺截图尺寸（P1-6） |
| 15 | L119–120 设置页开关先枚举再拨、写后复读、收尾还原并复读 | W6 L116「测试配置同轮清理并复读」 | 提了但不一致：未提枚举/还原；W5 的设备操作未提 |
| 16 | L121–125 composer 在语义树无 text/content-desc；用 class/hint 或标定坐标；input text 空格写 %s，禁 %2F | 计划 0 处 | 计划没提；W4/W5/W6 若要发聊天消息会踩（P1-6） |
| 17 | L126–130 主题分段先读 clickable/selected，截图后已知画布像素自证 | 计划 0 处 | 计划没提（W5 可能切主题验证文档页配色；低相关，P2） |
| 18 | L131–134 共享设备先过前台包名安全门，非目标包立即退出零输入 | §三 L36 一句；W6 L116 | 已覆盖（W3/W5 依赖 §三） |
| 19 | L135–138 真机写入的用户可见配置同轮删除 + 空态复读 + probe- 前缀；残留按 P0 | W6 L116「同轮清理并复读」 | 提了但不一致：缺空态复读、probe- 前缀、残留 P0 定级（P1-6） |
| 20 | L150–151 拒绝接收 API key；诊断包三层脱敏 | §三 L35「避免打印凭证和私人文件」；W1 L56「绝不输出凭证或 env 值」 | 基本覆盖；未写「拒绝接收」与诊断包脱敏（P2） |
| 21 | L185–187 升版/引擎换代后回扫十文档「当前值」断言：逐条回填 file:line，判据=复扫 0 残留，历史显式标注 | L118「更新相关项目文档和版本当前值，按规定回扫」 | 提了但不可判定（P1-5） |
| 22 | L191 根是 git 仓库、只跟踪十文档+archive/docs/_scratch；提交前确认 pipocket/ 一个路径都没被纳入 | §三 L34「根仓库与 pipocket 是独立仓库」；L36「不要提交」 | 部分：未写提交范围复核；W6 L118「更新项目文档」若提交需该检查（P2） |
| 23 | L192 进 pipocket/ondevice-android/ 前必读其 AGENTS | §三 L34 | 已覆盖；但 W0–W6 无一明确进入该目录（低风险） |
| 24 | L193 禁删 keystore / .gradle-home-b / Termux 资产 | §三 L34「不删除 _scratch 内容及禁删资产」 | 已覆盖（未列清单，可接受） |
| 25 | L194–201 禁改 pi-agent-feature-book.md（含封存哈希/-text 规则） | §三 L34 | 已覆盖（未给哈希校验，低风险） |
| 26 | L202 _scratch 只增不删 | §三 L34「不删除 _scratch 内容」 | 已覆盖；但与「独立工作副本放哪」冲突（P2-2） |
| 27 | L73–74 引擎只由 EngineService 管、配置只走 SettingsManager | §三 L35 | 已覆盖 |
| 28 | L75–78 MCP 暴露例外（D23：不能走 pi mcp CLI，直读 <pihome>/mcp.json） | 计划 0 处提 D23；W4 L92 要「检查 MCP 工具与扩展交互」 | 计划没提（P2-6）：W4 可能按普通 CLI 面测试/修改 |
| 29 | L79 工作区链路不可漂移 | §三 L35「保持 cwd 链路」 | 已覆盖（一句） |
| 30 | L80 两条执行通道分开（RPC vs runCli） | §三 L35 | 已覆盖 |
| 31 | L82 新增供应商只改 lib/providers.dart | 计划 0 处 | 计划没提；W4 若接 1.5.0 新模型供应商会踩（P2） |
| 32 | §5.7 L204–220 每条实质陈述标 FACT/INFERENCE/ASSUMPTION/UNKNOWN | §三 L36 | 已覆盖 |

---

## 4. 「隔离副本」可落地性

**FACT（命令与输出）**：
- 根仓库：git status --short 行数 = 2,266（全部 ??）；--porcelain -uall 未跟踪 6,006 个文件；git ls-files = 2,200 个已跟踪文件。
- 三份相关文档全部未跟踪：git ls-files --error-unmatch 对 docs/pi-1.5-upgrade-worker-plan-2026-11-04.md、docs/pi-1.3-to-1.5-audit-2026-11-04.md、docs/pi-1.3-to-1.5-audit-review-2026-11-04.md 全部失败 ⇒ UNTRACKED；git ls-files docs 仅 5 个已跟踪文件、git status --porcelain docs -uall = 3 个未跟踪。
- 根 git worktree list ⇒ F:/workspace/pi-mobile 69ec483 [master] + C:/Users/12648/WorkBuddy/Worktrees/pi-mobile/master-85d4a7a5 189457c ... prunable；该路径 Test-Path = False，C:/Users/12648/WorkBuddy/Worktrees 也不存在 ⇒ 现有 worktree 记录不可用。
- pipocket：git worktree list 只有主工作树；已跟踪 576 文件、未跟踪 128 文件；keystore 被忽略（.gitignore:6 releases/*.keystore）。
- 体量：pipocket 目录 15.02 GB（其中 app/build 3.72 GB）；_scratch 5.43 GB；F: 剩余 98.1 GB。

**INFERENCE**：计划 §二 L27 的「各任务建议使用独立工作副本…没有隔离条件时串行执行」不可落地，因为：
1. 没有任何「怎么建、放哪、基线是什么」的指令（L27 全文只有一句话）；
2. git worktree 不携带 6,006 个未跟踪文件（含计划/审计/审查本身与历史证据），用 worktree 做隔离会让 worker 看不到本次输入；pipocket worktree 还会漏掉被 gitignore 的 keystore 与 15 GB 构建环境；
3. 隔离副本与「W6 读取 W0–W5 交付」(L113)、「docs 下独立报告」(L44) 互斥：交付物落在各自副本里，W6 无法读取；
4. 「没有隔离条件时串行」的判定条件（什么算隔离、谁判定）未定义，worker 可任意选择，lead 无法复核。
**反证条件**：lead 在派发时另附「副本创建脚本 + 共享 handoff 目录 + 基线 commit」并实测可读，则此条降级。

---

## 5. 「建议模型」列可执行性

**FACT**：
- 计划 §二 L19–L25 的模型列值为「ChatGPT 强推理模型 / DeepSeek 编码模型 / ChatGPT 编码模型，ChatGPT 审核」——全部是模型家族/能力描述，不是可解析的 provider/model 标识。
- 本机 C:/Users/12648/.pi/agent/settings.json（只读，仅打印两键）：defaultProvider=magpie、defaultModel=qoder-cn/dfmodel（文件存在；top-keys = packages,lastChangelogVersion,shellPath,defaultProvider,defaultModel,npmCommand,deviceId,extensionChangelogVersions）。
- 本任务环境实际运行的是 DeepSeek 系模型（lead 侧为 deepseek-flash，见会话上下文）；计划中的「ChatGPT 强推理/编码模型」在本环境是否有可用凭据/路由：UNKNOWN（缺证据：magpie 路由清单或可用模型枚举；未读取用户凭证）。
- L27 的兜底「以能读仓库、运行命令和处理长上下文者为准」没有定义谁来测、测什么、失败怎么办。

**INFERENCE**：该列按现状**不可执行**：派发者无法据此选模型；若被 worker 当作硬要求还会阻塞。应改为角色/能力要求（如「需具备仓库读写、命令执行、长上下文；由 lead 按可用 provider 指定实际模型」），或删除该列、在派发时写实际 provider/model。

---

## 6. W4 / W5 文件级写冲突（P0-1 的明细）

**FACT（证据）**：
- W4 提示词 L90：「修改之前先读相关**引擎服务、会话、设置、工具卡**与现有逻辑测试」；L91–94 要改协议/事件/工具/模型列表/codemode 回归。
- W5 提示词 L101：「输入 W2…实现应用内只读查看，按现有风格接入**实际文件入口**」；L102：「读现有**目录选择、附件、图片展示、Android 通道及权限路径**」。
- §五 L124：「W4/W5 在**文件不冲突的隔离副本**中推进，W6 最后整合」；§二 L27：「涉及同一文件不得并发写入」；W6 L113「在隔离副本**依序整合**」——但全计划 0 处给出文件清单、合并顺序或冲突判定规则。
- 现场文件（行数来自 Get-Content 计数）：
  - pipocket/app/lib/chat_page.dart：**2,901 行**。W4 面：L356（工具卡/已定稿的块不参与揭示）、L1986（kv('工具调用', ... 次)）、L2302（D26 阶段 3：委派运行视图——数据取「本会话里的 subagent 工具卡」）、L2374、L2586、L2623（工具卡渲染/委派视图）。W5 面：L119（static const _picker = MethodChannel('pipocket/picker')）、L120（final List<PendingAttachment> _pending = []）、L1149（composePrompt）、L1216（_picker.invokeMethod('pickFile')）、L1224（validateAttachment）、L1245（PendingAttachment(...)）、L1841/L2023（_pendingChip，附件入口与预览 chips）。
  - chat_reducer.dart 756 行：L678（if (type == 'tool_execution_end')，W4 面：RPC 事件/工具用时）。
  - engine_service.dart 1,680 行：L1115（else if (obj['type'] == 'extension_ui_request')）、L1137–1139（W4 面）。
  - attach.dart 157 行：L62（validateAttachment）、L78（lower.endsWith('.pdf')，W5 面：现有拒绝逻辑，W5 要保留/扩展）。
  - dir_picker.dart 601 行、MainActivity.kt 486 行（pipocket/picker 通道 L165；W5 的「Android 通道及权限路径」若走自写 MethodChannel 会动到）。
- W3 面（补充）：engine_asset_transaction.dart、engine_setup.dart、manifest、app/test/logic/asset_bundle_test.dart；与 W4 的 app/test/logic/ 新增测试不冲突（测试运行器自动发现：run-logic-tests.ps1:18 用 Get-ChildItem ... *_test.dart），但 W3 与 W5 均可能改 pubspec.yaml（W5 加依赖；W3 的 assets/engine/ 已整体登记，见 pubspec L62–63，通常无需改，属 INFERENCE 低风险）。

**INFERENCE**：W4 与 W5 至少必然共用 chat_page.dart（工具卡渲染 + 附件入口同文件）；chat_reducer.dart / engine_service.dart 为 W4 主面、W5 若重构聊天消息块也会碰。隔离副本只能避免「同时写入物理文件」，不能避免「合并冲突」；计划没有给 W6 任何合并顺序/所有权/冲突处理判据（L113 只有「依序整合」四个字）。
**反证条件**：若 W4 被限定只改 engine_service.dart / chat_reducer.dart 且 W5 明确新建独立页面、不动 chat_page.dart，则冲突可降为 P1；当前提示词没有这条限定。
**一句话改法**：给 W4/W5 各写「允许修改文件清单 + 禁止触碰清单」，把 chat_page.dart 指派给 W5 或 W4 之一，并给 W6 固定合并顺序（如 W3→W4→W5，按文件所有权逐个 apply）与冲突回退规则。

---

## 7. 遗漏工作项（对照 AGENTS/PROJECT 实际）

| ID | 遗漏项 | 依据（AGENTS/仓库事实） | 计划缺口 |
|---|---|---|---|
| M1 | APK 版本号与 app_version.dart 三联同步 | app_version.dart:1–14：「必须与 pubspec.yaml 的 version 同步：改一处要改三处（pubspec 主段、+N、本文件两个常量）」；pubspec.yaml:19 当前 1.4.4+253；build.gradle.kts:40–41 versionCode/Name 取自 Flutter | 计划从未要求 bump 版本；若继续用 1.4.4/253 产出新 APK，会与已交付 VERSIONS-v1.4.4 记录冲突 |
| M2 | 覆盖 releases/ + 命名 + HASH-LEDGER | AGENTS L89；pipocket/releases 249 个文件；HASH-LEDGER.tsv 首两行为台账格式与补登记录；VERSIONS-v1.4.4.md:1–21 是交付记录模板（APK/哈希/包版本/冻结提交/回归数/风险接受/AAB=N/A） | 计划 0 处提 releases/、VERSIONS、HASH-LEDGER（grep 仅命中上游 URL） |
| M3 | REVIEW-RISKS 更新 | TODO.md:13 指向 pipocket/releases/REVIEW-RISKS-v1.4.4.md；risks 是「使用者接受、缓解」的归档 | 计划 0 处提 REVIEW-RISKS |
| M4 | release gate / 验证归档位置 | 现场 pipocket/verification/ 有 6 个子目录（release-gate-2026-11-04/ 等）；verification/release-gate-2026-11-04/README.md:1–40 是闸门证据模板（冻结/构建/产物/校验/AVD 冒烟） | W6 L118 只说「交付证据」，无归档路径/命名/模板 |
| M5 | tools/verify-release.py 工具 | 存在且 docstring：「Fail-closed APK gate. No delivery file is written until every check passes.」（L1）；已验证来源/构建日志/新旧哈希等 | 计划 0 处引用 |
| M6 | 十文档「当前值」回扫 0 残留学 | AGENTS L185–187；先例 TODO.md:530–533（29 处回填、RESIDUAL_TOTAL=0、脚本与证据目录）；实测十文档「当前交付/资产/基线/版/值/测试基线」类断言共 78 行（AGENTS 3、PROJECT 8、MEMORY 6、DECISIONS 2、LESSONS 11、TROUBLESHOOTING 2、FAILURES 0、TODO 8、RESEARCH 6、CHANGELOG 32） | L118 一句「按规定回扫」，无清单/脚本/0 残留判据/历史标注要求 |
| M7 | 失败回滚（引擎/版本/装机） | 计划全文 0 处「回滚/回退/rollback/降级」（grep 命中 0）；W3 L81 只要求「升级事务失败能保留原数据」 | 缺「1.5.0 适配失败 → 回退到 1.3.0 资产/旧 APK/设备恢复」的定义与判据 |
| M8 | 回归基线 | VERSIONS-v1.4.4.md:19：「最近功能回归 runtime 134/134、logic 58/58、dart analyze 无问题」；实测 app/test/logic 现有 58 个 *_test.dart；TODO.md:28 仍写历史「逻辑 56/56」 | 计划全篇无基线数字与「不得下降」判据，W4/W5/W6 的「回归」无法判定 |
| M9 | 不装机/设备不可用时的交付定义 | W5 L105「设备不可用即未验证」vs L107 验收要求「手机与平板均有截图」；W6 L116 设备不可用即停；TODO.md:29 显示平板已装、手机曾落后（v1.4.3/252 历史记录） | 未定义「无设备时 W5 交付算什么状态」，也没有设备可用性声明/借用流程 |
| M10 | CHANGELOG 单一权威源 | AGENTS L184「进度只写 CHANGELOG.cs + pipocket/docs/progress.md」 | 计划 0 处提 CHANGELOG（grep 0）；W6 L118「更新相关项目文档」不含它 |
| M11 | 十文档之外的当前值文件 | AGENTS L186 列十文档；但先例 TODO L532 还回扫 pipocket/README.md、pipocket/docs/acceptance.md、UI-Design-Gemini/00-MASTER-INDEX.md | 计划未列「相关项目文档」范围 |
| M12 | 真实设备声明（当前可用性） | 计划 §一 只记「源码资产和版本声明，不代表设备当前安装状态」（L7） | 缺设备清单/当前安装版本/是否可用的开工前声明；W5 的验收依赖它 |

---

## 8. §五「Leader 接收标准」评估

**FACT（原文）**：L124 ASSUMPTION（并行与隔离）；L125 UNKNOWN（扩展/Office 未选定）；L126 FACT（本计划非全量报告，W0–W2 是必要前置）；L127 INFERENCE（无新永久规则）。
**FACT**：§五 0 处出现数字阈值/checklist/验收人/返工轮次；L119 验收句为「所有承诺项有证据；任何 P0/P1 未完成时不宣称可发布；版本和实际交付物一致」。

| 问题 | 证据 | 说明 |
|---|---|---|
| 「承诺项」没有清单 | 计划中「承诺」只出现 4 次：L12（首期范围 ASSUMPTION）、L72、L107、L119；W2 的能力矩阵才是事实来源，但 W2 无产出路径 | 「所有承诺项有证据」无法判定：没有可枚举集合 |
| P0/P1 没有定义 | 计划要求 W0「输出 P0/P1/P2」（L48），但全文无严重度定义/升级标准；W6 L119 以「P0/P1 未完成」为发布闸门 | 不同 worker 对同一缺陷可打不同级别，闸门不稳定 |
| 「有证据」没有客观判定 | §三 L36 只要求「命令/退出码/证据路径」；W6 L118 要求「哈希、证据、局限、实际设备状态」；无统一模板/必填字段/回源检查表 | 无法机器或人快速判定「有证据」 |
| 返工路径不完整 | W6 L114「交原 worker 修复」；无轮次上限、无复验命令、无「谁复核修复」、无失败升级路径 | 可能无限循环或口头关闭 |
| 无独立验收人 | W6 自审 + 整合（L113–118）；§五 是「Leader 接收标准」但没有 Leader 侧 checklist/抽查比例/签署物 | 「谁验收」缺失 |
| 并行假设未证 | L124「W0/W1/W2 可以并行…W4/W5 在文件不冲突的隔离副本中推进」——文件不冲突未验证（见 §6），设备/构建资源未编排（见 P1-12） | ASSUMPTION 未附反证条件与验证动作 |

**一句话改法**：把 L119 展开为「承诺项清单（来自 W2 能力矩阵逐行）+ 每项证据字段（命令/退出码/原始输出路径/截图/哈希）+ 可机检判据（analyze 无问题、logic 58/58、非白像素比阈值、verify-release.py PASS）+ 返工上限与复验人」，并指定 leader 的抽样复核清单。

---

## 9. 其余 P1/P2 明细（带证据）

### P1（返工/不可判定/违反硬规则）

- **P1-1 W3 的「项目原有资产打包脚本」不存在/不可定位**。FACT：pipocket/tools/ 只有 5 个文件：check-engine-libs.dart、check-engine-npm-tgz.dart、run-logic-tests.ps1、run-runtime-tests.py、verify-release.py（无打包脚本）；历史打包配方在 pipocket/docs/progress.md:2492–2497（npm install --prefix F:/workspace/pi-104/pkg ... → 依赖闭包裁剪 → tar -czf pi.tgz），暂存目录 F:/workspace/pi-104 实测 Test-Path = False；progress.md:2545 记载该目录含 assemble.js/closure.js（已不在）。计划 L78/L79 只写「项目原有资产打包脚本」，worker 无法找到入口。**改法**：写明源包获取方式（registry URL + integrity + 目标提交）、装配/闭包脚本位置或要求 W3 先重建并留证；引用现有校验器 check-engine-libs.dart / check-engine-npm-tgz.dart（后者头注释 L1–12 说明结构契约）。
- **P1-2 W3 换资产会打挂既有逻辑测试（隐藏夹具）**。FACT：app/test/logic/asset_bundle_test.dart:15–19 直接读真实 assets/engine/pi.tgz 与 npm.tgz；L33 写死 piVersion: '1.3.0'，L55/67/80/99/195/228 硬编码 '1.3.0'，L25/32 version = 12；engine_asset_transaction.dart:244 校验 staged pi package.json 的 version == piVersion，不等即抛错 ⇒ 换成 1.5.0 资产后该测试必失败。计划 W3 L81 只写「增加 assetVersion 并更新版本来源」、L82「执行测试」，未列该夹具更新。**改法**：W3 增列「同步更新 asset_bundle_test 的 version/piVersion 期望值」并写入验收。
- **P1-3 构建/analyze 指令在本环境不可直接执行**。FACT：本会话 Get-Command dart/flutter = MISSING（绝对路径存在：F:/flutter-sdk/bin/flutter.bat、F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe）；run-logic-tests.ps1:8 硬编码 F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe；根无 pubspec.yaml（Test-Path False），dart analyze 必须在 pipocket/app 下执行但计划未写 cwd。FACT：最近闸门记录 pipocket/verification/release-gate-2026-11-04/README.md:10 记载「Flutter 启动器因已迁移的 Android Studio .home 路径失效，构建前退出（build.log）；改用 gradlew.bat :app:assembleRelease -Ptarget-platform=android-arm64 --no-daemon」——计划 L117 的「按项目镜像目录及前台构建纪律」不足以让 worker 复现。**改法**：给绝对构建命令 + cwd + local.properties 版本要求 + 已知启动器故障的等价命令。
- **P1-4 发布物/版本记录工作项缺失**（见 M1–M5）。**改法**：W6 增「bump pubspec+app_version → 前台镜像构建 → 3 校验 → 覆盖 releases/ → 更新 HASH-LEDGER/VERSIONS-vX/REVIEW-RISKS → python tools/verify-release.py → 收尾三复核」步骤与判据。
- **P1-5 十文档回扫不可判定**（见 M6）。**改法**：列十文档路径 + grep 正则 + 0 残留判据 + 「已更正」留痕 + 证据路径。
- **P1-6 真机纪律未完整下发到每个 W**（AGENTS L109、L115–138、L92–95；计划仅 §三 L36 一句 + W6 L116 一句；W5 L105 的「设备验证」无任何安全门细节）。**改法**：§三 引用 AGENTS §5.3 全部子条并写「W5 必须非白像素比+目视」。
- **P1-7 模型列不可执行**（见 §5）。
- **P1-8 §五 验收不可判定/无返工定义/无独立验收人**（见 §8）。
- **P1-9 W1 只读与运行第三方扩展矛盾、隔离机制未定义**。FACT：W1 L55「先只读盘点」vs L58「在临时隔离配置中运行」；计划未给 pi 配置/home 隔离办法；用户约束禁止改 C:/Users/12648/.pi（本任务硬约束；计划亦未写该路径的处理边界）。**改法**：给出隔离 home 路径创建/清理与「不写用户配置」判据，或把 W1 降级为静态审计（不运行）。
- **P1-10 W4 未引用审计探针与 R1–R4 补正**。FACT：审查 L99「W4 的正式验收清单需先完成本次补正，并等待 W1 的实际消费证据、W3 的可运行目标」；审查 §2 列 R1–R4（L33/L49/L63/L80 起）；当前审计（801 行）已有 §6a「R1–R4 补正：实际消费者与触发操作」与 §12 回应；计划全文 0 处引用这两份文档（grep 「audit|1.3-to-1.5|审查」仅命中计划自身「审查」2 处）。**改法**：W4 输入列审计固定路径/哈希与 §6a 探针编号，验收映射 R1–R4 回应表。
- **P1-11 回归基线缺失**（见 M8）。**改法**：写死基线（analyze 无问题、logic 58/58、runtime 134/134）并规定「不得下降」。
- **P1-12 设备/构建资源未编排**。FACT：W3 L82、W4 L94、W5 L105、W6 L116 均需设备；W4/W5 被安排并行（L124）；设备是单一共享资源，AGENTS L131–134 要求前台检查+零输入退出。计划无「谁在何时用哪台设备/如何归还」；构建亦无唯一构建者安排（W6 L117 才写构建，但 W3/W4/W5 的设备验证都需新 APK）。**改法**：设备/构建串行时间表 + 构建者归属（或明确 W3 先产出可安装构建）。

### P2（歧义/口径）

- **P2-1 工具路径/命令歧义**：tools/run-logic-tests.ps1（W3 L82、W6 L115）相对路径未写 cwd；实际在 pipocket/tools/；根无 pubspec；本会话 dart/flutter 不在 PATH。
- **P2-2 隔离副本与 _scratch 只增冲突**：_scratch/README.md:4「只增不删」、L28「删除豁免：无。确需清理时由用户拍板」；当前 _scratch 5.43 GB、pipocket 15.02 GB（/build 3.72 GB）、F: 剩 98.1 GB。计划未说副本位置 ⇒ 若放 _scratch 将无法清理；四处副本成本约 30–60 GB。
- **P2-3 首期范围是 ASSUMPTION，未列为拍板项**：计划 L12 假设「本地只读预览」，W5 L101 明确「不自动上传或发送模型」；但用户原始诉求是「文档解析」，L8 自承「文档预览和把文档内容发给模型是两条不同能力」；若用户要「发给模型读取」，W5 整包方向错。**改法**：开工前请用户拍板一件事（只读预览 vs 模型可读）。
- **P2-4 W1 输入盘点对象/权限未定义**：L11 UNKNOWN「实际已安装扩展清单…」；L56「可安全读取的已安装包来源」无路径；用户已告知「插件已升级很多版本」（背景），计划未把桌面 pi 扩展清单/版本作为 W1 输入（只写「设备不可访问」）。**改法**：明确「审计对象 = 设备内置 + 项目级 + 用户桌面 .pi（只读）」或明确排除并说明理由。
- **P2-5 交付归档位置/模板未指定**（见 M4/M3）。
- **P2-6 MCP D23 例外未下发**：AGENTS L75–78 明写 exposure/toolExposure 不能走 pi mcp CLI、必须直读 <pihome>/mcp.json 且写回语义照抄；W4 L92「检查 MCP 工具与扩展交互」未提该边界（可能误改/误测）。
- **P2-7 W3「可重复构建/lockfile」无定义**：§二 L22「可重复构建」、W3 L80「固定官方 1.5.0 安装包、lockfile/完整依赖及哈希」；历史配方（progress.md:2492）是 npm install --prefix ... --omit=dev --ignore-scripts，未见 lockfile 说明。**改法**：定义「可重复」的判据（同源 tarball + integrity + 闭包清单哈希），不要写未存在的 lockfile。
- **P2-8 W6「分析零问题」措辞与命令不一致**：AGENTS L99 要求输出 No issues found；计划 L117 写「分析零问题」。**改法**：写 dart analyze 命令 + 必须匹配 No issues found。

---

## 10. UNKNOWN（缺什么证据才能判定）与需 lead 定夺

| # | UNKNOWN | 缺的证据 | 建议 |
|---|---|---|---|
| U1 | 并发写审计/review 的 worker 是否被授权写 docs/ | team 任务板 + lead 派发记录 | lead 自查；若未授权，属越界写 |
| U2 | W4/W5 各自真实要改的文件清单 | W3/W4/W5 执行前的「受影响文件清单」评审 | 派发前先让各 W 交清单，再判并行 |
| U3 | 设备当前可用性与安装状态（手机/平板/AVD） | adb devices + 前台包名 + 版本（本任务禁碰设备，未查） | lead 开工前声明；或改用 AVD 并明示边界 |
| U4 | 本环境是否有 ChatGPT 可用路由/凭据 | magpie 路由清单/模型目录（未读凭证） | 若没有，模型列必须改写或删除 |
| U5 | pi 1.5.0 资产能否在 Android 运行（Node 26.4 / jiti / 原生闭包） | W3 的构建+设备启动证据 | 计划已列 W3，但需先解决 P1-1/P1-3 |
| U6 | 用户是否要求「把文档内容发给模型」而非只读预览 | 用户一句话拍板 | 见 P2-3 |
| U7 | 发布是否包含 AAB / Play 上架 | 现有交付记录 VERSIONS-v1.4.4.md:21 写 AAB=N/A 仅侧载；本轮是否沿用 | 计划应写明「沿用 AAB=N/A」以免 worker 自行打 AAB |
| U8 | W1 的扩展清单来源与读取权限 | 用户桌面 .pi 下扩展目录/清单（未读，避免私密内容） | lead 明确授权范围与只读方式 |

---

## 11. 附：本次核查执行过的只读命令与关键输出（可复核）

以下均在 F:/workspace/pi-mobile 执行（pwsh -Command），未建文件、未改文件。

~~~text
# 1) 基线与规模
git -C F:/workspace/pi-mobile rev-parse --short HEAD                -> 69ec483
git -C F:/workspace/pi-mobile/pipocket rev-parse --short HEAD      -> 7182ed9
git -C F:/workspace/pi-mobile status --short | Measure-Object -Line -> 2266
git -C F:/workspace/pi-mobile status --porcelain -uall（?? 计数）    -> 6006 untracked, 0 modified
git -C F:/workspace/pi-mobile ls-files | Measure                    -> 2200 tracked
git -C F:/workspace/pi-mobile/pipocket status --porcelain -uall     -> 128 untracked, 0 modified
git -C F:/workspace/pi-mobile/pipocket ls-files | Measure           -> 576 tracked
git worktree list（root）-> 主树 69ec483 + prunable 的 C:/Users/12648/WorkBuddy/Worktrees/pi-mobile/master-85d4a7a5；Test-Path 该路径 = False
git worktree list（pipocket）-> 仅主树 7182ed9
Get-PSDrive F -> Free = 98.1 GB
pipocket 目录大小 -> 15.02 GB；app/build -> 3.72 GB；_scratch -> 5.43 GB

# 2) 文档与输入
git ls-files --error-unmatch docs/pi-1.5-upgrade-worker-plan-2026-11-04.md -> 失败（UNTRACKED）
同命令对 docs/pi-1.3-to-1.5-audit-2026-11-04.md、-review- 同样失败（UNTRACKED）
git ls-files docs | Measure -> 5；git status --porcelain docs -uall -> 3
docs 哈希：plan effc70e7…；audit 17:27 后 e6ce837b…（801 行）；review 888bb34a…（172 行）
audit 17:27 前旧哈希 93c0565e…（= review 第 5 行记录值）；review mtime 17:16:38，audit mtime 17:27:25

# 3) 关键文件存在性
Test-Path F:/workspace/pi-mobile/pipocket/tools/run-logic-tests.ps1          -> True
Test-Path F:/workspace/pi-mobile/pipocket/releases/pipocket-release.keystore -> True（且被 .gitignore:6 忽略）
Test-Path F:/workspace/pipocket-rel-build/app                               -> True
Test-Path F:/workspace/pipocket-rel-build/releases/pipocket-release.keystore-> True
Test-Path F:/workspace/pi-104                                               -> False（历史资产暂存目录不存在）
Test-Path C:/Users/12648/WorkBuddy/Worktrees                                -> False
Get-Command dart / flutter -> MISSING；F:/flutter-sdk/bin/flutter.bat / .../dart.exe 存在
pipocket/app/test/logic 下 *_test.dart 数量 -> 58（VERSIONS-v1.4.4.md:19 基线 = logic 58/58）

# 4) 模型与设置（只读两键，不打印凭证）
C:/Users/12648/.pi/agent/settings.json -> defaultProvider=magpie, defaultModel=qoder-cn/dfmodel
   （top keys: packages,lastChangelogVersion,shellPath,defaultProvider,defaultModel,npmCommand,deviceId,extensionChangelogVersions）

# 5) 计划/AGENTS 文本证据（grep 命中计数）
计划「回滚|回退|rollback|降级」        -> 0
计划「releases/|VERSIONS|HASH-LEDGER|REVIEW-RISKS」-> 1（仅上游 pi/releases 标签 URL，L9）
计划「app_version|pubspec|版本号|versionCode」-> 2（L7/L8 均为既有事实描述）
计划「十文档|回扫|当前值」              -> 1（L118 一句）
计划「verify-release|release-gate|verification/」-> 0
计划「CHANGELOG」                       -> 0
计划「audit|1.3-to-1.5|审查」           -> 2（均为通用词「审查」，无文件名引用）
计划 L36 禁止覆盖安装「除非本工作包明确授权」；W0–W6 无一授权句；L118「发布或装机须遵守现有授权」未定义
~~~

**FACT**：以上命令均在本次会话实际执行；输出摘录为关键行，非全部原文。
**FACT**：本文件是本次核查唯一写入物（_scratch/pi-1.5-plan-review-2026-11-04/redteam/findings.md）；未创建系统临时文件，无需清理。
