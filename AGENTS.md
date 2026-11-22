# AGENTS.md

> **规则层**：记录「以后绝对不能再犯什么」，每次任务必读。
> 经验 → [LESSONS.md](LESSONS.md)｜排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)｜失败复盘 → [FAILURES.md](FAILURES.md)
> 决策 → [DECISIONS.md](DECISIONS.md)｜项目 → [PROJECT.md](PROJECT.md)｜长期知识 → [MEMORY.md](MEMORY.md)
> 下一步 → [TODO.md](TODO.md)｜研究 → [RESEARCH.md](RESEARCH.md)｜变更 → [CHANGELOG.md](CHANGELOG.md)
> 规范来源：用户提供的 `standards.txt`（原件在工作区外），原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。⚠️ 工作区根没有 `standards.txt`。
>
> **一句话**：LESSONS.md 是「我学到了什么」，AGENTS.md 是「以后绝对不能再犯什么」。教训被证明会重复时，必须从 LESSONS 升级为本文件的规则。
>
> **回答格式（用户要求 2026-10-06）**：每条实质陈述必须标注 **FACT 事实 ／ INFERENCE 推断 ／ ASSUMPTION 假设 ／ UNKNOWN 未知** —— 完整纪律见 §5.7。

---

## 0. Before modifying existing code（MUST — standards.txt §4）

The agent MUST:

1. Read the relevant source files.
2. Identify existing architecture.
3. Search for existing implementations.
4. Explain the planned change.
5. Avoid unnecessary refactoring.
6. Run tests after modification.

落地解释：① 改 `pipocket/app/lib/**` 前先读该文件与 [MEMORY.md](MEMORY.md)「架构约定（改代码前必读）」；
② 架构边界见 [PROJECT.md](PROJECT.md) 组件表；③ 新增能力前先 grep 现有实现与 `pipocket/issues/`；
④ 多步任务先给计划；⑤ 外科手术式改动，不顺手重构；⑥ `dart analyze` 零问题 + `pipocket/tools/run-logic-tests.ps1` + 真机证据——**没有证据不得写 PASS**。

---

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

- 显式声明假设；不确定就问。
- 多种解释并存时全部列出，不要静默选一个。
- 有更简方案就说；该反驳就反驳。
- 不清楚就停下，指出困惑点再问。

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- 不做没要求的功能、抽象、「可配置性」。
- 不为不可能发生的场景写错误处理。
- 200 行能压到 50 行就重写。

## 2.1 Coding & Execution Principles

- **Fail fast**：错误应直接抛出或失败；禁止宽泛捕获后吞错，也禁止用 `|| {}`、`|| []`、`|| null` 等默认值掩盖错误。
- **信任内部契约与类型**：在外部 API、用户输入和文件读取等系统边界校验数据；内部调用默认信任上游类型，避免冗余判空、类型检查和过度可选链。
- **先写核心流程**：只处理任务要求和已知情况，不自行扩展到未要求的极端边缘情况。
- **只做当前任务**：不输出整体规划、分阶段路线图、未来扩展建议或未要求的后续 TODO。
- **遵循 YAGNI 与最小改动**：不提前添加抽象层、接口、工厂、通用工具或配置项；只实现明确要求，不顺手重构或生成周边模块、测试桩。
- **适用范围**：这些原则不取消本文件 §0、§5 的项目硬性验证、安全和数据边界要求；遇到冲突时按项目硬性要求执行。

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

- 不「改进」相邻代码/注释/格式；不重构没坏的东西；风格随现有代码。
- 发现无关死代码只提不删。
- 自己的改动产生的孤儿 import/变量/函数要清掉。
- 判据：**每一行改动都能直接追溯到用户请求**。

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

- 「加校验」→「先写非法输入的测试，再让它通过」
- 「修 bug」→「先写能复现的测试，再让它通过」
- 「重构 X」→「保证前后测试都过」
- 多步任务先列步骤 + 每步 verify 判据。

---

## 5. 本项目硬规则（PiPocket）

### 5.1 架构纪律（改代码前必读，细则见 [MEMORY.md](MEMORY.md)）

- **引擎进程只由 `EngineService` 管**：别绕过它自己 `Process.start`；它同时负责 JSONL 帧拆装与 RPC 关联。
- **配置写入必须走 `SettingsManager`**：settings.json / auth.json / models.json / engine_args.json / **mcp.json（MCP 暴露配置面）** 统一入口。
  - ⚠️ **MCP 暴露例外（D23，2026-10-09）**：`exposure`/`toolExposure` **不能走 `pi mcp` CLI** —— 无 `--tool-exposure` 选项，
    且 `mcp add` 同名**整体替换**条目（会丢 url/env/headers），`list --json` 也读不回用户配置 ⇒ 只能**直读写全局 `<pihome>/mcp.json`**；
    写前必须过 pi 的四值校验、写回语义照抄 `updateMcpServerConfig`（`codemode` 写非覆盖项 ⇒ 删键）、解析失败即拒绝；
    **项目级 `.pi/mcp.json` 仍只读**。
- **工作区链路不可漂移**：`WorkspaceManager` → `EngineService.cwdOverride` → `SessionManager.enterWorkspace()`；别把 cwd 写死成 `support.path`；GUI 按钮与 `/cd` 共用同一个 `enter(path)`。
- **两条执行通道刻意分开**：① 常驻 `--mode rpc`（JSONL 帧）② 一次性 CLI（`runCli`/`piVersion`）。混用会污染帧解析。
- **本地命令永不出网**：`/` 开头的输入永不发给模型；回显存 `_notices`，渲染时与 `_msgs` 拼接。
- **新增供应商只改 `lib/providers.dart`**；凭证录入 UI 在 `provider_card.dart`。

### 5.2 构建与交付纪律（细则见 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)）

- **构建必须前台跑**：后台任务被 ~2 分钟看门狗静默掐掉；失败先直接重试一次。
- **用镜像目录构建**：robocopy 同步到 `F:\workspace\pipocket-rel-build\app`（排除 build/.dart_tool/.gradle*/key.properties/local.properties）；robocopy 与 flutter build **分两条命令**。
- **构建前确认镜像根有 keystore**：`F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`（缺了白跑 6 分钟）。
- **重打 APK 后必须覆盖 `releases/`**（历史事故：APK 落后代码 3 个 phase，见 [FAILURES.md](FAILURES.md)）；新命名先查 `.gitignore` 再 `git add -A`。
- **`dart analyze` 零问题**是提交门槛。

- **禁止在高度无界的父级内用 `CrossAxisAlignment.stretch`**（ListView / 可滚动 Column / 未定高 Stack 子项）：
  会触发布局异常并让 **release 下整页空白**。需要等高分栏用 `IntrinsicHeight` 或给定高度。
  该坑已两次致整页空白：v1.1.14（[LESSONS.md](LESSONS.md) L24）与 **v1.1.39**（引擎/设置页空白，用户实测发现）。
  **改完必须真机截图验页**（非白像素比 + 目视），不得只凭 `dart analyze` 通过就交付。

- **构建失败会留下上一版旧产物 → 复制前三校验**：`flutter build` 失败时 `build/app/outputs/flutter-apk/*.apk` **仍是旧文件**，
  静默 `Copy-Item` 会产出「名字新、内容旧」的**误标包**（v1.1.43 事故：新包哈希与上一版完全相同 `7253CBD5…`）。
  规则：① `dart analyze` 必须 `No issues found` ② 构建输出必须匹配 `Built build`，否则**停止、不复制**
  ③ 复制前比对源产物 sha256 与上一版**不同**，相同即停止。（v1.1.44 / v1.1.45 已按此执行并留下哈希对照）
- **收尾必须复核交付物本身（2026-10-09 v1.2.4 事故立规）**：复制当时正确 ≠ 交付时正确。
  本轮 `releases/pipocket-v1.2.4-…apk` **在复制后被损坏**（尾部起于 48 MiB 处非 zip；构建镜像与设备实装均完好），
  靠「收尾复核」才发现。规则：**每轮收尾（提交文档前）对 `releases/` 的本次交付物做三项复核** ——
  ① `sha256` 与交付记录一致 ② `zipfile.testzip()` 通过（APK 是 zip）③ 与**构建镜像产物**、且（装机时）与设备
  `pm path` 拉回的 `base.apk` **三处哈希一致**；不一致即重拷并**双次读取复核**（见 [LESSONS.md](LESSONS.md) L35）。

### 5.3 验证纪律（细则见 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)）

- **截图才是可靠 oracle**；但点按坐标一律从 uiautomator 取，且**每次点击前重新 dump**。
- **`flutter test` 本机起不来** → 需要断言的逻辑抽成无 flutter 依赖的纯 dart + 断言脚本。
- **没有证据不得写 PASS**：不可复现/不可达的如实写「未验证 / 不可判定」，并在 [TODO.md](TODO.md) 登记。
- **现象为真 ≠ 归因成立**：判据本身也可能是错的（ISSUE-075/076）。
- **转引的证据必须回源验证**：行号/commit/数值一律回原始文件复核（[LESSONS.md](LESSONS.md) L22）——**结论可以转引，证据必须回源**。
- **真机自动化纪律（2026-10-10 立规，[LESSONS.md](LESSONS.md) L41/L43、[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T14–T16）**：
  ① **禁用系统返回键**（`input keyevent 4`）——设置页/推入子页按 BACK 会**直接退出 App**；页间切换走应用内导航，
  需要干净状态用 `am force-stop <pkg>` + 重新拉起；
  ② 每个阶段必须**断言前台包名**（`mCurrentFocus` 含目标包）**与截图尺寸**（方向只信截图，`wm size` 不随旋转变化），
  不满足即 FAIL、**不得继续跑**；
  ③ 设置页开关**先枚举再拨**（列出卡内全部点击开关按 y 排序、逐个读 `checked`），写操作后**复读状态**，
  验证结束**逐项还原并复读**——「按关键字取最小节点」会命中吞并整卡的容器，曾把相邻开关拨错；
  ④ 聊天输入框（composer）**在语义树里，但没有 `text`/`content-desc`** —— 它是 `android.widget.EditText`，
  只有 `hint="输入消息，或继续输入命令名…"`（2026-10-10 A7 审计实测，证据 §17）⇒ **按文本匹配一律找不到**，
  定位方式：按 `class=EditText`/`hint` 属性匹配，或直接用标定坐标聚焦（横 `(1735,1970)` / 竖 `(1163,3017)`）；
  `input text` 的空格写 `%s`，**绝不写 `%2F` 代替 `/`**（会被当普通文本发给模型 ⇒ 真实计费调用）。
  （历史误述「composer 不在 uiautomator 语义树里」已于 2026-10-10 更正，见 T16。）
  ⑤ **切换主题必须「先读分段可点性、再按序操作」**（2026-10-10 A13 抽样立规）：亮度分段「浅色/深色/跟随系统」在
  **当前主题不支持该变体时会 `clickable="false"`**（实测：当前 = 20 号暗-only 时「浅色」不可点）⇒ 只判「节点找到」就点会
  **静默无效**（本轮因此让 22 pipog 与 21 pipoc 各出一张错图：覆盖率 66%/8% 的伪值，修正后均 100%）。
  正确做法：① dump 分段节点读 `clickable`/`selected`；② **官方主题（21/22）必须先选亮度再点卡片**，或**先选卡片再选亮度**并复读；
  ③ 截图后**用已知画布像素自证**（21 亮 ≈ `(250,249,245)`、22 暗 ≈ `(33,33,33)`、20 暗 ≈ `(58,35,18)`），不符即重试。
  ⑥ **共享设备（手机/平板在用户手里）必须先过「前台包名安全门」再动手**（2026-10-11 立规；用户指令「手机端暂停一下」）：
  真机脚本**第一步**断言 `mCurrentFocus` 含目标包名；**不是**目标 App（例如前台是 `com.android.vending`、`com.anthropic.claude`）
  ⇒ **立即退出、零输入**，把「设备被占用」写进日志与 TODO，绝不为了推进目标去抢屏/唤醒/点按。
  实测：`_scratch/phone-todo-2026-10-11/tools/resume.py` 的安全门在前台为 Google Play 时拒绝执行（零输入退出）。
  ⑦ **真机测试写入的用户可见配置必须「同一轮删除 + 空态复读」，跨轮收尾复核基线**（2026-10-11 立规；
  手机遗留 `probe-oauth-phone` ⇒ 用户侧持续黄字，见 [LESSONS.md](LESSONS.md) L71）：测试新增 MCP server / 扩展登记 /
  设备夹具等**用户可见配置**时，收尾必须 ① 删除 ② **复读列表空态**（不能只看「点了删除」）；跨轮接手先复核设备配置回到基线。
  测试物命名统一带 `probe-` 前缀便于识别。**测试残留造成的用户可见告警按 P0 处理**。
- **稿↔真机比色固化管线（2026-10-10 立规，[LESSONS.md](LESSONS.md) L56；同类根因第四次复发）：稿一律直读、只转真机**。
  ① `UI-Design-Gemini/renders/*.png` 是 **sRGB**（无 ICC；判据 = 稿原像素与规格 hex 逐字节相同，如 bento hero `#1E56D0`、
  skeuomorphic 皮革 `#3A2312`）⇒ **禁止对稿做 P3→sRGB**；② `adb screencap` 是 **Display-P3** ⇒ 只把真机图 P3→sRGB；
  ③ 验证“改码是否命中稿”时，目标值**只能来自稿/规格直读**，不得来自任何转换后的中间量——
  v1.2.31 曾「两侧同转」并用同一转换自证，把六处取值改错（bento accent / neubrutalism 三格 / skeuomorphic 条带 /
  04·15 徽标 / aurora 主晕）⇒ 假 PASS；2026-10-10 已全部按稿直读回填（v1.2.34）。
- **归档/交付的判据是逐字节哈希**，不是「看着一样」：工具写入会静默改行尾与末尾换行（[LESSONS.md](LESSONS.md) L23）。
- **无 shell 时的只读证据**：`pipocket/.git/logs/HEAD`（reflog）。

### 5.4 安全与隐私

- **拒绝接收用户 API key**（敏感凭证不进对话/日志/记忆）；用**假 key 本地 RPC 复现**通常就够定位。
- **诊断包必须三层脱敏**（`sk-` token / Bearer / JSON 凭证字段）。

### 5.5 文档维护纪律（standards.txt 职责表 + 踩坑生命周期）

| 文档 | 记录什么 | AI 什么时候读 |
|---|---|---|
| [AGENTS.md](AGENTS.md) | 必须遵守的规则 | 每次任务 |
| [PROJECT.md](PROJECT.md) | 项目是什么 | 每次进入项目 |
| [MEMORY.md](MEMORY.md) | 长期稳定知识 | 需要时 |
| [DECISIONS.md](DECISIONS.md) | 为什么这么设计 | 修改架构时 |
| [LESSONS.md](LESSONS.md) | 踩坑后得到的经验 | 相关任务时 |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | 具体问题怎么排查 | 出故障时 |
| [FAILURES.md](FAILURES.md) | AI 以前失败过什么 | Agent 复盘时 |
| [TODO.md](TODO.md) | 下一步做什么 | 开始任务时 |
| [RESEARCH.md](RESEARCH.md) | 外部研究资料 | Research 任务时 |
| [CHANGELOG.md](CHANGELOG.md) | 做过哪些修改 | 版本回顾 |

**踩坑生命周期**：

```
Task → 执行 → 遇到问题
                 ├── 一次性问题 → 解决掉（记 CHANGELOG）
                 └── 可复现问题 → TROUBLESHOOTING（怎么解决）
                                  → LESSONS（学到什么）
                                  → 会不会再次发生？
                                      ├── NO  → 完毕（登记 TODO 残余）
                                      └── YES → AGENTS.md（变成永久规则）
```

**收尾必做**：`"Review this task for reusable lessons. Identify failures, root causes, and rules that should be promoted into AGENTS.md."`

- 别把踩坑全塞一个文档：怎么解决→TROUBLESHOOTING；学到什么→LESSONS；长期决策→DECISIONS；该成规则→AGENTS。
- **不虚构** commit/issue/行号；每条事实带来源短标。
- **单一权威源**：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 过程明细）。
- **升版 / 引擎换代 / 大重构后必须回扫「当前值」断言**（2026-10-09 立规；同一根因**第三次**复发：LESSONS L16 → FAILURES F-013 → LESSONS L31）：
  逐份 `grep` 十文档里「当前交付 / 当前资产 / 当前基线 / 当前版 / 测试基线 N/N / 当前 = N」类断言并**逐条回填**（每处带 `file:line` 依据）；
  **判据 = 复扫 0 残留**，历史值必须显式标「历史」；只改口径、不改语义，改动以 `> 已更正：原「…」→ 现「…」（依据）` 留痕。

### 5.6 子目录、git 边界与禁删清单

- **根目录是 git 仓库**（2026-10-06 起，用户拍板 D5=B）：只跟踪十文档 + `archive/` + `docs/` + `_scratch/` 小文本；`.gitignore` 已排除 `pipocket/`、`_scratch/archives/*.zip`（1.28 GiB）、`.tools/`、`.workbuddy/`、`.pi/`。**提交前必须确认 `pipocket/` 一个路径都没被纳入**（它有自己的 `.git`，是独立仓库）。
- 进 `pipocket/ondevice-android/` 前必读其 `AGENTS.md`。
- **禁删**：`pipocket/releases/pipocket-release.keystore`（丢失无法覆盖升级）、`F:\workspace\.gradle-home-b`、Termux 侧 `~/.gradle` / `~/android-sdk` / `~/bin` / `~/.android/debug.keystore`。
- **禁改（只读参考物，用户 2026-10-09 指令）**：根 `pi-agent-feature-book.md` —— **任何情况不得修改**
  （禁止任何 AI／agent／脚本／构建流程写入、改写、格式化、移动或删除；只允许**引用**且须带章节号）。
  封存校验：**删除文件顶部 5 行标注后**重算 sha256 应 = `99124E627C41DEAE71BB1B1EF50E2DF8C9AD2888558251FAA17835582C9F98A0`（71,633 B，LF）。
  该文件**已按用户指令纳入 git 跟踪**（2026-10-09 提交）⇒ 误改可用 `git restore pi-agent-feature-book.md` 回滚，
  但**回滚不等于允许修改**：本规则仍是「任何情况不得修改」，git 只是多一层可审计的恢复网。
  该文件是根仓库跟踪范围的**经用户批准的例外**（不属「十文档 + archive/ + docs/ + _scratch/」）。
  另加 **`.gitattributes` 规则 `pi-agent-feature-book.md -text`**：根仓库 `core.autocrlf=true`，
  不做例外会在下次检出时把 LF 换成 CRLF、**改变逐字节哈希**（LESSONS L23）⇒ 该规则保证文件字节长期不变。
- `_scratch/` 是一次性证据区，**只增不删**；纪律见 `_scratch/README.md`，打包后寻址见 `_scratch/PARTITION-MAP.md`。

### 5.7 回答格式纪律（FACT / INFERENCE / ASSUMPTION / UNKNOWN —— 用户要求 2026-10-06）

**每条实质陈述必须归入四类之一并显式标注**（纯操作步骤、格式说明可豁免）：

| 标记 | 含义 | 必须附带 |
|---|---|---|
| **FACT　事实** | 已实测或已复核、可指出来源的陈述 | 来源（命令输出 / `file:line` / commit / issue） |
| **INFERENCE　推断** | 由 FACT 推导出的结论 | 推导依据 + 可能被什么推翻 |
| **ASSUMPTION　假设** | 为推进而暂时采纳、未验证的前提 | 影响面 + 被证伪后要回滚什么 |
| **UNKNOWN　未知** | 当前无法判定 | **缺什么证据才能判定**（不得留空） |

**铁律**：

- **禁止把推断/假设写成事实** —— 这是本条存在的唯一理由。本项目已踩过三次同类坑：转引未回源的行号（L22）、审计脚本低估丢失量 71%、`_scratch` 计数被当成实测值。
- 不能归入 FACT 的，**不许用确定语气**（「已确认 / 已证明 / 就是」等）；不确定就写 `INFERENCE` 或 `UNKNOWN`。
- **UNKNOWN 不是退缩**：写清判据后仍要给「下一步怎么拿证据」。
- 与前文口径冲突时，**以本分类为准**。

### 5.8 项目临时空间（2026-11-06 用户授权）

- **Pi Android 新工作使用 D 盘专属临时目录**：通过 `docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd` 启动实际命令；每次新建 shell／工具进程都要调用入口。该入口只设置当前进程及新子进程的 `TEMP/TMP/TMPDIR=D:\PiAndroidTemp\temp`，并提供 `PI_ANDROID_WORKSPACE_ROOT=D:\PiAndroidTemp\workspaces`；不修改用户或系统全局环境变量。
- **隔离副本逐任务独立**：在 `PI_ANDROID_WORKSPACE_ROOT` 下新建唯一目录；构建镜像、专用模拟器及解包树放在该任务目录中。旧任务说明中的“系统临时隔离副本”在新任务中按本条落实，不继续硬编码 C 盘 Temp；历史脚本和证据原文保留。
- **必须验证实际子进程落点**：不能把一次 shell 设置当成所有后续进程都已生效；新 Python/Node/PowerShell 子进程和实际临时目录创建的已验证范例见同目录 `ENV-VERIFY.json`。既有常驻进程不会自动迁移，不擅自停止共享进程。
- **PowerShell 只使用 7（2026-11-20 用户指令）**：Leader 与所有子 Agent 的新命令统一使用 `pwsh.exe`，不得再调用 `powershell.exe`／Windows PowerShell 5；派发提示词必须显式写明。历史证据保留原样，需作为当前最终验收依据的 PowerShell 命令用 7 重跑并记录 `$PSVersionTable.PSVersion`。
- **收尾核验与清理**：源码、补丁和唯一证据归档并校核后，只按已确认归属的绝对路径清理本任务目录，复读目录消失并记录空间变化；不可按前缀批删、删除其他 worker 的未交接目录，或把逻辑大小当作可释放量。遇到当前审批拒绝或占用异常，记录并停止对应操作，不更换方式绕过。
- **FACT（本条依据）**：本次空间诊断、用户实施授权及逐路径清理证据保存在 `docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/`；原 C1/C3/C3-R4 历史报告与清理拒绝记录不覆盖。


---

## 规范依据（standards.txt）

结构来自 `standards.txt`：§4「如果这个坑应该变成『以后 AI 必须遵守的规则』」（MUST 6 条 + 「踩坑 → Lessons → 发现会重复发生 → 升级为规则 → AGENTS.md」闭环）、§5「踩坑生命周期」、文末职责表中 `AGENTS.md = 必须遵守的规则 / 每次任务`。
