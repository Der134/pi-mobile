# RESEARCH.md — 外部研究资料

> 记录什么：外部研究资料 ｜ AI 什么时候读：**Research 任务时**（standards.txt 职责表）
> 每条必带来源（URL 或 `file:line`），并标 **【已核实】**（本机实测/真机 PASS/官方文档+实测对照）或 **【未核实】**（推断、待补测）。未核实项不得当结论引用。
> 生成 2026-10-06 ｜ **时点基线**：pi 0.87.1 + Node 26.4.0，assetVersion 6，交付 v1.1.10/122。
> **2026-10-20 现状校正（勿混用；本节为权威「当前」锚点）**：引擎 = **pi 1.3.0 / assetVersion 12**（`pipocket/app/assets/engine/engine_manifest.json:1` = `{"assetVersion": 12, "piVersion": "1.3.0"}`），
> **当前交付 v1.4.4 / 253**（2026-10-28；`pipocket/app/pubspec.yaml:19` = `version: 1.4.4+253`、`app_version.dart:11,14`；平板已装 00:09:58、手机仍 v1.4.3/252）⇒ 本文凡称「当前」的引擎/交付口径均须按此校正。复核依据：[CHANGELOG.md](CHANGELOG.md) 代码基线节；`VS`=`_scratch/standards-reorg/VERIFY-STALE.md`；`VS-A`=`…/VERIFY-STALE-ADDENDUM.md`。
> 已更正（2026-10-20）：原锚点「**pi 1.1.0 / assetVersion 10**｜当前交付 **v1.3.8 / 248**」→「**pi 1.3.0 / assetVersion 12**｜当前交付 **v1.4.1 / 250**（双端已装）」→「**v1.4.2 / 251（双端已装）**」→「**v1.4.3 / 252（双端已装）**」→ 现「**v1.4.4 / 253（平板已装、手机仍 1.4.3/252）**」（依据 `pipocket/app/assets/engine/engine_manifest.json:1` = `{"assetVersion": 12, "piVersion": "1.3.0"}`；`pipocket/app/pubspec.yaml:19` = `version: 1.4.4+253`；[CHANGELOG.md](CHANGELOG.md) 2026-10-28 条）。
> 已更正（2026-10-11）：原「2026-10-09 现状校正：**pi 1.0.4 / assetVersion 7**｜当前交付 **v1.2.36 / 225**（2026-10-10 phase-148）」→ 现「**pi 1.1.0 / assetVersion 10**｜当前交付 **v1.3.0 / 240**」（原值为历史时点，勿再当当前值引用）。（依据：`pipocket/app/assets/engine/engine_manifest.json:1`；历史版本 `pipocket/releases/VERSIONS-v1.3.0.md:10-16`；[CHANGELOG.md](CHANGELOG.md) v1.3.0 条）


## 1. 【已核实】条目

### R1 pi 官方文档四篇
- 来源：`pi.dev/docs/latest/providers`、`/models`、`/settings`、`/rpc`（项目内登记 `.workbuddy/memory/MEMORY.md:51-53`）；行为侧对照 `pipocket/docs/rpc-probe.md`。
- 结论：凭证存 `auth.json`（`{type:'api_key',key,env?}`，0600）；自定义端点走 `models.json` 的 `providers.<id>.baseUrl`；settings 键以官方为准；RPC 命令名一致、字段有 7 处实测差异（见 R3）。
- 影响：支撑「配置写入走 `SettingsManager`」「新增供应商只改 `providers.dart`」；键名争议一律以实测为准（`rpc-probe.md:54`）。
- 状态：【已核实】（行为层）；**URL 层未核实**（本轮未联网复核可达性，见 U1）。

### R2 RPC 命令集与能力边界
- 来源：pi 0.87.1 随包资产 `chunk-JVUZSMYM.js` 的 command switch（`MEMORY.md:54`）；`rpc-probe.md`；ISSUE-026/029。
- 结论：共 **33 个命令**；**无 attach、无「设 cwd」**；`fork` 需 `entryId`（配 `get_fork_messages`）、`clone` 无参、`compact` 可带 `customInstructions`；流式中 `prompt` 必须带 `streamingBehavior`；`prompt` 只支持 `images`(base64)；`@file` 在 RPC 模式被显式拒绝。协议 = JSONL over stdin/stdout（无端口）。
- 影响：工作区切换只能靠「种 session 头行 + `switch_session`」；附件三通道（`prompt.images`/文本内联/`bash cat`）；`rpc()` 收敛在 `EngineService`。
- 状态：【已核实】（随包资产源码 + 本机实测）。

### R3 RPC 实测 vs 官方文档的 7 处差异（以实测为准）
- 来源：`rpc-probe.md:56-64`（2026-09-20；pi **0.85.1** / Node v24.21.0；原始日志 `_scratch/rpc-log.jsonl`）。
- 结论：① `get_commands` 字段实为 `sourceInfo:{path,source,scope,origin}`；② DeepSeek usage 多 `reasoning`；③ **`contextUsage.percent` 是「百分数小数」**（`0.1671`=0.1671%），非 0~1 比例；④ `--no-session` 下无 `sessionFile`；⑤ AssistantMessage 多 `responseId`/`rawStopReason`/`thinkingSignature`；⑥ thinking 档位受 `thinkingLevelMap` 限制（设 low 返回 success 但静默忽略）；⑦ 默认 `steeringMode` = `one-at-a-time`。
- 影响：7 档 thinking ≠ 所有模型都有；上下文百分比按「百分数小数」处理；会话文件字段缺失分支要兼容。
- 状态：【已核实】**但版本为 0.85.1** ⇒ 0.87.1 是否仍成立未复测（U2）。

### R4 文件进对话能力矩阵
- 来源：ISSUE-026 查证、`INDEX.md:79-90`、`rpc-probe.md`；真机证据 `acc:218`（O5）。
- 结论：图片（jpg/png/gif/webp/bmp）✅ 走 `prompt.images` base64；纯文本/代码/CSV/JSON ✅ 内联或 `read`/`bash cat`；PDF/Office/压缩包 ❌（pi 无解析器，UI 须明说）；`@file` ❌（RPC 显式拒绝）。补充：RPC `bash` 默认把输出写进上下文（`role:"bashExecution"`），故 `bash cat` 是送文件进对话的正规通道。
- 影响：附件 UI 分流与拒绝文案由此矩阵决定。
- 状态：【已核实】（图片通道真机 PASS：平板 phase-78 + 手机 phase-85）；边界：文本模型下 App 仍写「已作为视觉输入」而不提示（未修，ISSUE-028 附注）。

### R5 工作区 = cwd（pi 无工作区抽象）
- 来源：`INDEX.md:54-77`、`_scratch/probe-cd-switch.mjs` 实测、`MEMORY.md:57-65`。
- 结论：pi 的等价物是 cwd，sessions 按 cwd 分组存 `~/.pi/agent/sessions/`；pi 无 `/cd`（23 个内置斜杠命令）；**`switch_session` 会采用目标 session 头行的 `cwd`** 并重建 runtime（实测成功；目录不存在报 `MissingSessionCwdError` 不崩）；`new_session` 改不了 cwd。
- 影响：`/cd` 与 GUI 按钮必须共用同一个 `enter(path)`；Android 上 SAF URI 不能当 cwd ⇒ 走「所有文件访问 + 自建目录浏览器」。
- 状态：【已核实】（本机脚本 + 真机 PASS，`INDEX.md:51`）。勿误读：**pi 无 `/cd`，但 App 有 `/cd`**（见 M1）。

### R6 设备端安卓开发路线（Termux 四档）
- 来源：`pipocket/ondevice-android/README.md:1-23`；ISSUE-051/052/053/054/055。
- 结论：轻量 Java（`android-build.sh`）✅ 端到端 PASS；Kotlin 档（`kotlinc` + API36 jar + core-lambda-stubs）✅ PASS；Gradle/AGP 档（gradle 9.7.1 + 伪 SDK + AGP 9.1.0 + androidx）✅ 探针与产品化 PASS；Compose 档（Kotlin 2.2.10 + Compose UI 1.11.4 + material3 1.4.0）✅ PASS。
- 影响：PiPocket 侧依赖 `TermuxBridgeReceiver`（广播替代 `am startservice`）+ FileProvider 安装桥。
- 状态：【已核实】（各档真机 PASS，`INDEX.md:179-183`）。限制：NDK/多模块/release 签名未验证；Gradle 需 VPN 放行回环；Termux 需保持运行。

### R7 dsh（DeepSeek Harness）平板版本状态
- 来源：根 `项目记忆.md:1308-1343`（平板实测段；归档后指向 [CHANGELOG.md](CHANGELOG.md)）。
- 结论：npm `next` 0.1.7-rc.1 不可行（`node-addon-require-builtin` 无 android-arm64 产物 ⇒ `MODULE_NOT_FOUND`）；按约定回退 **0.1.5-rc.3**；rc.3 认证坑 = cookie 写死 `SameSite=Strict`（`dsh-client-connection/lib/index.js:293`），补丁 `Strict→Lax` 后正常（升级 dsh 需重跑 `~/dsh/fix-dsh-samesite.sh`）；`start_dsh.sh` 已加固（硬编码 `HOME/PREFIX/DSH_HOME` + cookie jar 探活）。
- 影响：设备端边界证据 —— **原生依赖无 android-arm64 预编译产物即不可行**（与 ISSUE-048 同族）；dsh 与 PiPocket 无代码耦合。
- 状态：【已核实】（平板实测记录）。

### R8 archify skill 的安装路径机制
- 来源：ISSUE-049:10-17,25-27,64-68（真机 PASS，2026-09-22）；ISSUE-047/048（`git:` 来源不可用）。
- 结论：archify 是 Agent Skill，pi 原生支持 `settings.json` 的 `skills` 数组指路径 ⇒ 绕开 git/npm：sparse clone → `adb push` 到 `/sdcard/pipocket-skills/archify` → 设置页填路径 → 重启引擎；产物经官方 `validate --quality showcase` **9/9 全过**。
- 影响：gap 修复（phase-80/v1.1.4）= 引擎启动写 `<support>/bash_env.sh` 并注入 `BASH_ENV` + `PIPOCKET_NODE_BIN`，用 shell 函数 `node()`（不带 `exec`、不做 PATH 垫片，因 SELinux 拒 exec 私有目录）；真机 `node -v` → `v26.4.0`。
- 状态：【已核实】。边界：只对 bash 生效；`sh -c node`/Python `execve` 仍找不到；bash 里裸 `npm`/`npx` 未验证（U6）。

### R9 移动应用工程评审的三批次路线
- 来源：`pipocket/docs/app-improvement-plan-2026-09-21.md:1-19`（基线 git `78eec28` = phase-28）；落地见 `INDEX.md:124-148`。
- 结论：**功能广度领先、工程健壮性落后** ⇒ 先停加功能，做「可信 + 底座」两批。A 批（生命周期/自愈/资产版本号）✅ phase-29/30/31；B 批（EventHandler + chat_reducer + 测试收编/拆 `chat_page.dart`/日志脱敏/图标闪屏/edge-to-edge）✅ phase-32/33/34；C 批（文件插入/复制重生成/长会话渲染/连通性自检/会话搜索）✅ phase-35，**D7 无障碍仍降级可选**。
- 影响：可复用量化事实 —— 引擎资产占解压后 ≈90%，Flutter 本体 <8MB ⇒ **Flutter 层瘦身收益 <1MB**（`:39-40`）；`targetSdk 36` ⇒ Android 15+ 强制 edge-to-edge。
- 状态：【已核实】。明确不做：Flutter 层硬砍包体（`:311`）、为 Play 上架改 SAF（`:312`）、引入 `file_picker`（`:313`）、多会话并行（`:314`）。

### R10 供应商排查与 pi CLI 的反直觉行为
- 来源：`MEMORY.md:71-74,120-134`；`INDEX.md:105-108`；ISSUE-024/047/048/078。
- 结论：**假 key 即可复现多数问题**（解 `pi.tgz` 拿真 pi → managed node 起 RPC → 读原始事件 JSON，脚本 `_scratch/probe-kimi.mjs`）；pi 失败时 `message_end.content` 是空数组，错误在 `errorMessage` + `stopReason:'error'`；`pi install <source>` **必须带前缀**（`npm:`/`git:`/`https://`/`ssh://`/`./`）；**pi 参数错误退出码仍是 0** ⇒ 判成败看文本；`--mode rpc` 下 `defaultProjectTrust=ask` ≡ `never`（需 `--approve`）；Kimi 三条产品线 key 不通用（`kimi-coding` 只认 OAuth Bearer）。
- 影响：「先本地复现，别瞎猜」的方法论来源；`npm:` 已由 phase-86 真机端到端 PASS（`acc:213`）。
- 状态：【已核实】（本机脚本复现 + 真机回归）。

### R17 Pi Packages 生态选型与安全评估（F6 / ISSUE-086，2026-10-09）
- 来源：功能书 §10.2:975-992（`pi.dev/packages` 5,415 个包的热度前列）；机制回源 pi 1.0.4 随包资产
  `dist/core/package-manager.js:71,1506-1525,1730-1741`；App 侧 `pipocket/app/lib/settings_page.dart:445-523`。
- 结论（**已核实**，机制层）：
  ① 用户级安装落点 = **`<agentDir>/npm`**（App 内即 `pihome/npm`，**与 `auth.json` 同处私有目录**）；
  ② npm 调用 **无 `--ignore-scripts`** ⇒ 依赖包的 `preinstall/install/postinstall` **会在安装时执行**；
  ③ 扩展包**在 pi 进程内**加载并解析 pi API（源码注释原文）⇒ 与引擎同权限：文件（含凭证）、网络、工具；
  ④ 包类型分 `extensions`/`skills`/`prompts`/`themes` —— **前两者可执行/可注入，后两者是数据**；
  ⑤ 沙盒不具备：git（`git:`/`https:`/`ssh:` 来源不可用）、外部 CLI、LSP server ⇒ 依赖这些的包**装不了/跑不起来**。
- 选型判据：① 是否本项目/移动端真实缺口 ② 数据包 vs 代码包 ③ token 增量（D12） ④ 是否触碰 D16 四项 ⑤ 是否依赖沙盒不具备之物。
- 选型结论（**本批不预装任何第三方包**）：`pi-mcp-adapter`/`pi-mcp-extension`（与内置 MCP 重复且会接管内置实现）、
  `billion-context`（pi 已内置 compaction）、`pi-subagents`/`pi-background-tasks`（D16 ③）、
  `@langfuse/…`（要把 prompt 发第三方 ⇒ D8）、`pi-lens`（无 LSP）、`pi-claude-bridge`（无外部 CLI）、
  `pi-powerline-footer`（TUI 专有）**均不装**；`pi-web-access`、`@juicesharp/rpiv-ask-user-question`、`rpiv-todo` 列**待评**（不预装）；
  `bigpowers`/`ponytail` 等 **skill（数据包）** 作为「优先数据包、慎装代码包」的样板。
- 影响：App 安装确认框加**安全提示**（ISSUE-086 §2.2）；**不能**声称已防住供应链攻击 —— npm 生态无签名/来源校验是上游事实。
- 状态：【已核实】（机制与判据）；「待评」三项的**实际可用性未验证**（见 **U14**）。

### R18 pi-subagents 团队协作可行性（2026-10-11，用户提问「能否实现真正的团队协作」）
- 来源：本机安装 `C:\Users\12648\.pi\agent\npm\node_modules\pi-subagents`（**v0.77.0**，MIT，11.4 MB，pi 扩展包：
  `pi.extensions=["./index.js"]` + skills/prompts；依赖含 `jiti@2.7.0`）；<https://pi.dev/packages/pi-subagents>（抓取 HTTP 200，
  0.77.0 / Oct 10 2026 / 622.1K 月下载）；上游 `docs/standalone-background.md:3`（**支持边界 = official Pi 0.86.1, Linux x64**，
  其余 OS「outside the fully validated support target」，全文无 Android）；**本轮零 token RPC 实测**（`_scratch/pi-subagents-recon-2026-10-11/`）。
- 结论（**已核实**，机制层）：
  ① 前台子代理 = **同进程内** `AgentSession`（`src/runs/shared/child-session.js:9-17`）⇒ 不需要新进程/git；
     后台异步 = 另起 runner（`async-execution.js:440,521`，`spawn("node"/binaryHost)`）且要求宿主包 `node_modules` 下 6 个 peer 包（`:429-432`）。
  ② **RPC 通道实测可用**：`--mode rpc` + `--extension pi-subagents/index.js` 下 `get_commands` 返回 **19 条命令、17 条 subagent 命令**；
     `/subagents-doctor` 经 `prompt` 帧执行 **success=true、零模型调用**，帧序列含 `extension_ui_request(setWidget widgetKey=subagent-async)`。
  ③ App 侧现成面：`get_commands` 命令转发（ISSUE-056 E17）、`extension_ui.dart:165-192` 已解析 `setWidget/widgetLines`（进度可上屏）。
  ④ **硬前置 = ISSUE-098**（pi 1.0.4 资产缺 jiti ⇒ 任何扩展加载即崩溃循环）；引擎版本 1.0.4 vs 本机 1.1.0 的 API 兼容性未测。
  ⑤ **不可行项（Android）**：后台异步（无 `node` 可执行 + 私有目录 SELinux 拒 exec〔`engine_service.dart:199-205`〕+ peer 包缺失 + 上游不覆盖 Android）；
     worktree 隔离（沙盒无 git，ISSUE-047）；外部 CLI 代理/FleetView/tmux（终端/桌面能力）。
- 影响：**L1（前台委派）有条件可行**，L2（App 团队页）属新功能需拍板，L3 当前不可行；
  ⚠️ **政策冲突**：R17 曾据 **D16 ③「多会话并行明确不做」** 判 `pi-subagents` 不装 —— L1 是否属于 D16 ③ 需用户拍板（本报告 §6 给 A/B/C 选项）。
- 状态：【已核实】（机制 + RPC 实测）；**「pi 1.0.4 上能否完整加载/真实跑通一次子代理」已由阶段 0 验证**：
  修 ISSUE-098 后（v1.2.37 / 226，assetVersion 8）本机预演显示**同一 pi 1.0.4 直接加载 `pi-subagents@0.77.0` ⇒ 19 条命令、stderr 空**
  （`probe_staged.mjs` 输出「新资产 + pi-subagents（无 NODE_PATH）⇒ success=true total=19」）；真机上扩展（`uidemo2.ts`）加载、
  引擎稳定运行、`/uidemo2` 执行成功。**用户 2026-10-11 拍板 B**（L1+L2；L3 不做）⇒ `DECISIONS.md` **D26**；
  下一步 = 设备内 `pi install npm:pi-subagents` + 零成本 `/subagents-doctor` + 1 次真实 `scout`。详见 `_scratch/pi-subagents-recon-2026-10-11/README.md`。
- **阶段 1 已落地（2026-10-11，v1.2.38 / 227 / assetVersion 9 —— 该三项均为历史时点）**：装包 PASS；扩展加载 `扩展命令 ×21`；`/subagents-doctor` 零成本执行；
  **真实 scout 前台委派成功**（工具卡 `执行成功` + 子会话 `subagent-scout-5133c329-…-1` + 三标记命中，`$0.01 / 7.4k tok`）。
  途中新增并修掉 **ISSUE-099**（资产依赖闭包漏项：`chalk` 等 17 包；修法 = 静态引用集 + 传递闭包补齐，tgz 9.21→11.48MB）。
  **实测边界（补充 R18）**：① `subagent` 工具 **默认 async**（Android 必败：`spawn node EACCES`），前台须调用方显式 `async:false`；
  ② **pi 1.0.4 的 RPC 不回吐扩展命令的报告文本**（本机 1.1.0 有）⇒ App 侧只弹「已由扩展处理」，L2 团队页需自建展示面。
  证据 `_scratch/pi-subagents-stage1-2026-10-11/`；验收 §57。
- **阶段 2 已落地（2026-10-11，无版本变更）**：移动端口径固化 = **工作区项目作用域文件**
  （`.pi/agents/*.md` = builtin + `async: false`；`AGENTS.md` = 激活步骤 + 成本护栏；`.pi/settings.json` = `thinking=false` + `modelScope` 继承限制）。
  **实测（FACT）**：提示词不提 async 也能委派成功（`subagent 执行成功`，`$0.01 / 3 步 / 13.7k tok`）；
  反例：跳过装载器 `subagents_enable` 自己干 ⇒ `$0.06 / 377.5k tok / 31 步` 且零委派。
  **边界（FACT）**：`asyncByDefault`/`toolActivation`/spawn caps 在**私有扩展 config**（`<agentDir>/extensions/subagent/config.json`），
  设备侧不可写 ⇒ 全局上限只能靠指令护栏。证据 `_scratch/pi-subagents-stage2-2026-10-11/`；验收 §58。
- **阶段 3 已落地（2026-10-11，v1.2.39 / 228）**：团队页 = **委派运行 / 结果 / 成本**三面；数据面取证结论：
  **`subagent` 工具卡可用**（args 是完整 JSON，含 `agent`/`task`/`async`）；扩展命令文本仍不可用、run artifacts 在私有路径 ⇒ 不采用。
  实现 = `app/lib/team_runs.dart`（纯逻辑）+ `team_runs_test.dart`（23 断言）+ 既有面板增量；**steer/per-run 费用拆分不做**（有据）。
  证据 `_scratch/pi-subagents-stage3-2026-10-11/`；交付 `pipocket/releases/VERSIONS-v1.2.39.md`；验收 §59。
- **R19 后台/异步子代理解禁（2026-10-11，v1.2.43 / 232）——「L3 不做」被事实推翻**：
  **FACT**：① `spawn('node')` 的 `EACCES` 根因是上游 `node-executable.js:16-20` 的**名字回退**逻辑
  （`process.execPath` 是 `libnode.so` ⇒ 回退字面量 `node` 走 PATH，而 PATH 里没有 node）；
  ② **符号链接** `node` → `/data/app/…/lib/arm64/libnode.so` **可被 app 域 exec**（拷贝到私有目录则 `EACCES`——
  SELinux 按**目标 inode 标签**判权；实测 `node -e`/`node <script.js>`/走 PATH 全通）；
  ③ `piPackageRoot` 解析到 **App 自带的 `<support>/pi-apk`**，peer 别名 missing=0，`isAsyncAvailable()=true`
  ⇒ **无需 96MB npm 安装**；④ run 产物在 **App 私有 cache**（`async-subagent-runs/<id>/`），App 可直接读（状态/时长/任务/输出）。
  **实现**：App 建垫片 + 注入 PATH（`engine_service.dart::_ensureNodeShim`）；团队页「后台运行」区（停止/steer 走斜杠命令，零模型调用）。
  **真机**：后台 scout + `bg_wait` 成功回收标记；团队页 `后台运行 · 1 运行中 · 4 已完成`；停止/steer 按钮可达并已点击。
  **残余**：停止/steer 的**效果**未按 runId 逐份取证（下一轮）；App 未做完成主动通知。
  证据 `_scratch/pi-subagents-async-2026-10-11/`；交付 `pipocket/releases/VERSIONS-v1.2.43.md`；验收 §60；决策 D27；教训 L65。

### R19 pi 1.1.0「分类器 / 决策模型」到底怎么选（C2 探索，2026-10-11，用户指令「先探索 C2」）

**问题**：用户想在 App 里「选一个分类器/决策模型」；C1 只做了只读分区。C2 = 查清 pi 侧的选择机制与落点。

**FACT（逐条回源，全部本地源码只读）**
1. **模型类型是一等公民**：`pi-ai/dist/types.d.ts:966-972` `ModelTypeMap = { chat, image, classifier }`，
   `ModelType = keyof ModelTypeMap`；`ClassifierModel`（`:961-964`）= `BaseModel & { type: "classifier"; contextWindow: number }`。
   ⇒ **不存在 `type:"decision"`**（「决策」是分类器的一种 API：`openai-decisions`，见下条）。
2. **分类器 API 枚举**：`types.d.ts:19-20` `KnownClassifierApi = "typesafe-system-one" | "cloudflare-workers-ai-system-one" | "llama-cpp-classify" | "openai-decisions"`。
3. **调用必须显式传模型**：`pi-ai/dist/models.d.ts:192` `classify(model: ClassifierModel<ClassifierApi>, context, options)`；
   `pi-coding-agent/dist/core/model-runtime.js:553-561` `classify(model, …)` 先 `assertClassifierModel(model)` 再 `provider.classify(prepared.model, …)`。
4. **类型化访问器存在但只在库/codemode 面**：`getModelsOfType / getModelOfType / getAvailableOfType`（`models.d.ts:144-160`），
   透传到 `model-registry.js:81-89` → `model-runtime.js:290-300`；**codemode 脚本可以调** `models.getAvailableOfType("classifier")` /
   `models.getModelOfType("classifier", provider, id)`（`dist/extensions/codemode/execute.js:568-580` 的错误提示与解析路径）。
5. **没有全局「默认分类器」设置**：`dist/core/settings-manager.js` 全文 grep `classifier|Classifier` = **0 命中**。
6. **RPC 面没有类型化入口**：`dist/modes/rpc/rpc-mode.js` 的 `case` 标签共 **33 条**（abort…switch_session），
   其中模型相关只有 `get_available_models`（chat-only）与 `set_model`（chat）/`cycle_model`；**无** `get_available_of_type` 之类命令。
7. **本地决策模型来自 llama.cpp 扩展**：`dist/extensions/llama/provider.js:73-90` —— System One 端点 `/v1/systemone`，
   chat 模型回退到 `llama-cpp-classify`，按 `decision ? "typesafe-system-one" : "llama-cpp-classify"` 生成分类器模型。

**INFERENCE（依据 + 可推翻条件）**
- 「选分类器」在 pi 1.1.0 里是 **codemode 脚本内的逐次决策**（脚本自己列出/取用分类器模型再 `classify(model…)`），
  **不是**用户级全局设置。⇒ App 侧若做「选择器」，**没有可写的配置面、也没有能影响的行为**（写了也没人读）。
  *推翻条件*：pi 新增 settings 键（如 `classifierModel`）或 RPC 命令（如 `get_available_of_type`）。
- C1 的只读分区因此**不会误伤**：它按 `type` 兜底，pi 放开 chat-only 过滤或 App 换用类型化数据源时才渲染。

**UNKNOWN → ✅ 已闭（2026-10-11 23:2x；本地零成本探针 + 平板只读取证）**
1. **`llama.cpp` 是内置扩展、无需 opt-in**（FACT）：`dist/extensions/index.js` 的 `builtInExtensions` =
   `llama.cpp`（`builtin: true`）、`codemode`、`tool-search`、`mcp`；它注册 provider（`LLAMA_PROVIDER_ID`）与 `/llama` 命令，
   但 `configuredClient()` 先读 `getProviderAuth(LLAMA_PROVIDER_ID)`，缺失即提示 `Configure llama.cpp with /login llama`
   ⇒ 需要的是**配置本地 llama.cpp 服务（base URL + key）**，不是「打开某个扩展开关」。
2. **App 侧没有任何 llama/分类器入口**（FACT，平板只读）：引擎页卡 `扩展 ×0 / 扩展命令 ×21 / 技能 ×2 / 工具 ×10`；
   设置→扩展与技能页只有「extensions（本地扩展路径）0 项」与 MCP 卡，无 llama.cpp / 分类器开关或列表
   （证据 `_scratch/c2-2026-10-11/t_ext_page.txt`）。
3. **分类器不会因「配了 key」而进任何用户可见列表**（FACT，机制探针）：自建 `chat + classifier` 混装 provider 后
   `getModelsOfType('classifier')` 能取到分类器（1 条），而**非限定** `getModels()` 只剩 chat、`getModel(…, 分类器 id)` 返回 `undefined`
   ⇒ 过滤在**访问器**而非 auth；再叠加 `cli/list-models.js:29` 用 `getAvailable()`、RPC 用 `getAvailableSnapshot()`
   ⇒ 两个用户可见入口都是 chat-only（实证：`--list-models` 62 行、**0 条分类器**，`gpt-6-luna` 以 **chat 变体**出现）。
   证据 `_scratch/c2-2026-10-11/{probe_typed.txt,list-models.txt,probe_types.txt}`。
   *剩余 UNKNOWN（对 App 无影响）*：真实云端分类器在「配真 key + 联网」下 `getAvailableOfType('classifier')` 的可用性 —— 需联网探针；
   本轮不做（App 无入口，做了也不改变结论）。

**附带发现（已改代码，待下次构建生效）**：App 内 3 处 pi 版本文案陈旧 —— `settings_page.dart:1128`「MCP 服务器（pi 1.0.4 内建）」、
`:1134`「内嵌 pi 1.0.4 的 `pi mcp` 命令」、`:1402` MCP 组徽标 `(1.0.4)`；已按「只改口径不改语义」改为
「（pi 内建）」「内嵌 pi 的…」「自 1.0.4」（v1.3.1 已装设备仍显示旧文案，需下一版构建才到设备）。

**结论（建议）**：C2 的 App 侧「可选」**今天无落点**，不做；把 C1 的只读兜底保留为唯一形态，
把「让 App 能选分类器」转为**上游特性请求**（pi 需先给 RPC/设置面）。若用户仍要可视化，可选的最小形态 =
App 只读展示「分类器型模型（含本地 llama.cpp 决策端点）」+ 说明，但**数据源缺失**（RPC 无类型化命令）⇒ 需上游支持。

**证据**：本文各条 `file:line` 均为 2026-10-11 现场 grep/read 原文（`F:\Pi\node_modules\@earendil-works\…`）；相关代码 `pipocket/app/lib/model_picker.dart`（C1 兜底）。

**上游特性请求（本结论的落地物）**：[docs/pi-upstream-request-typed-models.md](docs/pi-upstream-request-typed-models.md) —— 请 pi 把类型化目录暴露到 RPC
（`get_available_models` 加 `type` 参数或新增 `get_available_of_type`）与 CLI（`--list-models --type`），并在「默认分类器」上二选一给面或明确声明「设计上只由脚本按次选择」。

### R20 pi 1.1.0 → 1.3.0 升级兼容性（2026-10-20，**本地已核实；构建候选，未装机**）

- **来源（本地 1.3.0 包）**：`F:\Pi\node_modules\@earendil-works\pi-coding-agent` 的 `CHANGELOG.md`（1.2.0 = 2026-10-12、1.3.0 = 2026-10-15）、`package.json`、
  `dist/modes/rpc/rpc-mode.js`、`dist/core/agent-session.js:3468`、`dist/core/settings-manager.js:35`、`dist/extensions/mcp/cli.js:378`、
  `dist/modes/interactive/session-share.js`；干净安装树 `_scratch/pi130-2026-10-20/clean/`。
- **FACT（兼容面）**：RPC 仍 **33 条**；`CURRENT_SESSION_VERSION=3`；`agent_settled.aborted` 与 `tool_execution_end.durationMs` 保留；
  `DEFAULT_TOOL_NAMES` 仍 `read/bash/edit/write`；1.3.0 依赖集与 1.1.0 基本一致（内部包精确钉版，移除 `@earendil-works/chord`），Node 要求 `>=22.19.0`（内嵌 26.4.0 满足）。
- **FACT（新增/变化）**：`get_session_stats` 重新返回 `contextUsage`（`tokens/contextWindow/percent`；压缩后可为 `{tokens:null,percent:null}`）；
  `pi mcp list --json` 用 `resources:true` 表示服务器提供 resources（增量字段，`tools` 仍在）；`kimi-coding` 端点改为 `https://api.kimi.com/coding/v1`；
  OpenCode Zen/Go 改用 `opencode.ai/inference`；`/share` 仅在 TUI（`session-share.js`），RPC/CLI 无入口。
- **INFERENCE**：升级不需要重写 App 的 33 条 RPC 集成面；主要风险是资产闭包、contextUsage 空值语义、恢复会话 active tools、第三方扩展兼容与主题 schema。
- **验证状态**：PC 冒烟与 x86_64 模拟器（仅测试变体）已通过；真机（平板/手机）未连接，装机/真实 scout 待办。详见 `pipocket/releases/VERSIONS-v1.4.0.md`。
- **UNKNOWN**：`pi-subagents` 在 1.3.0 下的真实委派（零成本 doctor 已通过，真实 scout 待凭证）；1.2.0 主题 schema breaking 对用户自定义 pi TUI 主题的影响；恢复会话 active tools 与 App 全局 `defaultTools` 的交互（需 A/B）。

## 2. 文档 vs 实测差异（**引用前必校正**）

- **D1 `acc:35`**：写「当前资产 = 5」，同文件 `:101` 已写「5→6」⇒ 文件内自相矛盾，**2026-10-09 复核值 = 7**（`engine_manifest.json:1`）。（VS-A:97-105）
  > 已更正（2026-10-11）：原「**实际 7**」→ 现「**当前实际 = 10**（pi 1.1.0，v1.3.0；7 为 2026-10-08~v1.2.50 期间的历史时点值）」。（依据：`engine_manifest.json:1`；`pipocket/releases/VERSIONS-v1.3.0.md:16,28`）
- **D2 `PRD.md:25`**：mermaid 写 `minSdk 26`，**实际 24**（targetSdk/compileSdk 36）。（`acc:99`；VS-A:79-86）
- **D3 `rpc-probe.md:3`**：写 pi 0.85.1 / Node 24.21.0；**2026-10-09 复核值 1.0.4 / 26.4.0**，**当前 = 1.1.0 / 26.4.0**（2026-10-11 v1.3.0 起）；`:66-74` 仍标 7 项「尚未实测」（多数已补齐未回填）。（VS:48-55,178-185）
- **D4 `PRD.md:3,231`**：版本依据停在 pi 0.85.1；功能映射结论不变，**引用版本号须标注差异**。（VS:178-185）
- **D5 `pipocket/README.md:59-72`**：架构图画 `UI <-- WS/REST 127.0.0.1 --> BR`；B1 实为 `Process.start` 拉 `libnode.so` 跑 `--mode rpc`、按行 JSONL，**无端口** ⇒ 该图是 v1 遥控电脑遗留。（`_scratch/archify-facts.md:10-12`；VS:169-176）
- **D6 `app/README.md:40`**：产物「约 67MB」；v1.1.10 实测 **73,747,214 B ≈ 70.3MiB**。（`pipocket/README.md:39-40`；VS:160-167）
- **D7 `项目记忆.md:40-41`**：OPPO PMA110「不是本项目目标机」；**已是第二真机目标机**（phase-76~86 手机侧主战场）。（`acc:4`；`prog:322`；VS-A:88-95）
- **D8 `INDEX.md:137`**：ISSUE-034 口径「待拍板」；**已拍板**（phase-86，改口径不改代码）。（`prog:2237-2238`；VS-A:64-67）

## 3. 易误读（**不是矛盾，勿顺手改**）

- **M1** pi 无 `/cd` ≠ App 无 `/cd`：后者是 App 侧本地命令（`local_commands.dart`，零模型调用）。（`MEMORY.md:42-45,57-63`；VS-A:111-118）
- **M2** `adb shell input text` 把英文合成拼音中文 = **设备输入法行为**，非记录错误（同段有绕过法）。（`MEMORY.md:100-102`；VS-A:120-127）
- **M3** 旧 WorkBuddy 环境记「Bash 缺 coreutils」= **环境时点事实**；DSH 下 bash/pwsh 可用。⚠️ DSH 下 `bash` 报 `ctx.shell.execute is not a function` 是**阶段未解锁**，不是 coreutils 缺失。（`MEMORY.md:124-127`；VS-A:129-136）
- **M4** 版本归属两口径：`v1.1.9/121` 是未交付的中间产物，交付为 `v1.1.10/122`；引用 ISSUE-069/075 须写明两口径。（VS:234-241）
- **M5** keystore 两路径非两份文件：权威位置 `pipocket/releases/pipocket-release.keystore`（禁删）；镜像构建位置 `F:\workspace\pipocket-rel-build\releases\`（`storeFile` 相对 `android/` 解析）。（VS-A:36-43）

## 4. 【未核实】/ 待补（**不得**当结论引用）

- **U1 pi 官方文档四个 URL**：可达性与当前版本本轮未联网复核 ⇒ 或下次联网复核，或明确「以随包资产实测为准」。（`MEMORY.md:51-53`）
- **U2 R3 的 7 处差异在 1.0.4 / 1.1.0 是否仍成立**（原写 0.87.1；引擎已于 v1.1.12 换代 1.0.4，v1.3.0 起为 1.1.0 —— **1.0.4 为历史时点**）：用 `_scratch/probe-*.mjs` 重跑对照。（`rpc-probe.md:3`）
- **U3 `rpc-probe.md` §三 7 项「尚未实测」**：多数已补齐，待回填或标「历史留档」（见 TODO §5-E5）。（`rpc-probe.md:66-74`）
- **U4 compact 跨供应商 stall 对照**：**不可判定**（大会话复现未执行；3 次 abort 无痕）。（ISSUE-061:17-21；`acc:212`）
- **U5 `pi install git:`/`https:`/`ssh:`**：仍不可用（沙盒无 git；ISSUE-048 全量回滚）。（`INDEX.md:165-166`）
- **U6 bash 里裸 `npm`/`npx` 是否可用**：未验证（`npm:` 走 `npmCommand` 注入，非 PATH 垫片）。（`acc:137-140`）
- **U7 npm 落盘权限/可写性、修正后的降级路径**：未验证（需构造漏打 `npm.tgz` 的包）。（`INDEX.md:211`）
- **U8 `opencode-go` 目录其余 28 项网关可用性**：未逐项探活（只证 `kimi-k2.6` 被 410、vision 可用）。（ISSUE-068:154-156）
- **U14 「待评」生态包的可用性**（F6/ISSUE-086）：`pi-web-access`、`@juicesharp/rpiv-ask-user-question`、`rpiv-todo`
  三项**未安装、未联调** ⇒ 对 RPC 宿主（手机 App）是否真有用、扩展 UI 通道（现只承诺 `setTitle/setStatus/setWidget`）
  能否承载其交互，均未验证。判据：各自立项后做一次受控安装（含**卸载路径**与回归），并记录 token/网络增量。（ISSUE-086 §5）

## 5. 外部方案索引（采纳 / 否决）

- **pi 原生 `skills` 路径机制**：✅ 采纳 —— 绕开不可用来源，官方 9/9 校验。（ISSUE-049:10-27）
- **pi `npmCommand` 注入（内置 npm）**：✅ 采纳（v1.1.10）—— 真机端到端 PASS，代价 +3,389,865 B。（`acc:213`）
- **`BASH_ENV` + `PIPOCKET_NODE_BIN` 注入 node**：✅ 采纳（v1.1.4）—— 规避 SELinux 拒 exec。（ISSUE-049:64-68）
- **SAF 单目录授权**：⏸ 降级可选 —— 引擎需裸路径 cwd；非 primary volume 不可靠；当前侧载。（ISSUE-029:435-454；`app-improvement-plan:312`）
- **`pi install git:…` 系列**：❌ 否决（NO-GO）—— 沙盒无 git；jniLibs/ wrapper 被 SELinux 与命名限制挡死。（`INDEX.md:165-166`）
- **引入 `file_picker` 等第三方插件**：❌ 否决 —— 保持自写 MethodChannel 风格。（`app-improvement-plan:313`）
- **Flutter 层硬砍包体**：❌ 否决 —— 引擎资产占 ≈90%，收益 <1MB。（`app-improvement-plan:39-40,311`）
- **多会话并行**：❌ 否决 —— pi 单 runtime，UI 应明示「同时只有一个活跃会话」。（`app-improvement-plan:314`）

## 6. pi 引擎 0.87.1 → 1.0.4 升级研究（R11~R16；2026-10-06 重做，为 ISSUE-079 供证）

> **2026-10-09 状态**：升级**已执行**（v1.1.12/124，assetVersion 6→7）⇒ 本节读作**历史研究**；
> 其中 **U9（codemode 可用性）仍开放**（见 §4 与 [TODO.md](TODO.md) B12）。

> **为什么重做**：ISSUE-079/080（`pipocket/issues/ISSUE-079.md` 等，2026-10-06 22:11 创建）引用「根 `RESEARCH.md` §6 R11~R16」
> 与 `_scratch/pi-changelog.txt:50-99`，但**两者在盘上均不存在**（2026-10-06 复核：本文件及归档版 `archive/docs-full-2026-10-06/RESEARCH.md`
> 均无 §6；`_scratch/archives/FILELIST.tsv` 30,020 条无 `pi-changelog`）。本节由**本地可回源材料**重做，
> 证据 = ① 现役资产解包（`pipocket/app/assets/engine/pi.tgz` → 0.87.1）② npm 官方包
> `@earendil-works/pi-coding-agent@1.0.4` tarball（**7,487,637 B**，sha256 `04910BDAE661A6529E9D6869B04006F6AAD01186398B04A16C6D9793667B96C5`，
> 本机保留于 `F:\workspace\pi-upgrade-104\earendil-works-pi-coding-agent-1.0.4.tgz`）③ 包内自带 `CHANGELOG.md`（6,148 行，官方原文）。
> 标 **[U]** 的条目 = 本轮未复现，不得当结论引用。

### R11 版本链（0.87.1 → 1.0.4）

`CHANGELOG.md` 节标题实测（`:3,26,53,63,107,153,193,211,290`）：`0.99.0`(09-29) → `0.99.1`(09-29) → `0.99.2`(09-30)
→ `1.0.0`(10-01) → `1.0.1`(10-03) → `1.0.2`(10-04) → `1.0.3`(10-05) → `1.0.4`(10-05)；`0.87.1` 为 09-22。
节点要点（原文摘要，括号内为对本项目有影响的判断）：

- **0.99.0**：**codemode + MCP 成为内置扩展**（`builtin:mcp` / `builtin:codemode` / `builtin:tool-search`）；工具暴露五级
  `exposure`（`direct`/`model-only`/`codemode`/`deferred`/`hidden`）+ `namespace`/`outputSchema`/`ctx.executeTool()`；
  虚拟模型；分类器模型；**RPC `prompt`/`steer`/`follow_up` 响应新增 `disposition`**（R15-①）；
  `--no-extensions` 同时禁内置扩展；`defaultTools` 支持 `+name`/`-name`。
- **1.0.0**（10-01）：TUI 默认全屏；codemode prompt 瘦身 ~40%；**codemode 图像生成** `models.generateImages()`；MCP OAuth 加固。（TUI 向，不影响 RPC 宿主。）
- **1.0.1**（10-03）：`.pi/mcp.json` 项目级覆盖；MCP CIMD；`pi.registerToolRenderer()`；⚠️ **从发布包移除 `npm-shrinkwrap.json`**
  ——「npm 安装不再钉死传递依赖；用 pi.dev 安装器才钉死」⇒ **本项目资产必须自持锁文件**（R14）；`brace-expansion` 升为直接依赖。
- **1.0.2**（10-04）：`samplingParamsByThinkingLevel`（models.json 配置项）。
- **1.0.3**（10-05）：⚠️ **破坏性变更** —— Azure provider 由 `azure-openai-responses` 改名 `azure`，
  `auth.json`/`models.json`/`settings.json` 里的旧键**不自动迁移**（旧会话回落、prompt cache 不复用）。对本 App 的影响面见 R15-③。
  另：codemode `image()` 落临时文件；`Home`/`End` 改线光标（TUI）。
- **1.0.4**（10-05，目标版本）：`--tools`/`--exclude-tools` 支持 `*` 通配（如 `'mcp__radius__*'`）；新增 `--no-mcp`；
  codemode `tools.read()` 回图像块；多顶修复（含 MCP OAuth `invalid_redirect_uri`、`--tools` 误删 MCP 工具等）。

### R12 RPC 命令集差分（0.87.1 vs 1.0.4）—— **逐名完全相同**

| 口径 | 0.87.1 | 1.0.4 | 结果 |
| --- | --- | --- | --- |
| 分派标签 `case "..."`（`dist/modes/rpc/rpc-mode.js`） | 33 | 33 | **diff 为空** |
| 协议类型 `type: "..."`（`dist/modes/rpc/rpc-types.d.ts`） | 36 | 36 | diff 为空（33 命令 + `response`/`extension_ui_request`/`extension_ui_response`） |

⇒ ISSUE-079 原文「命令集逐名相同 33=33」**成立**（本轮用 case 标签回源坐实）；**不需要改任何命令名**，新增能力不通过 RPC 命令暴露。

### R13 增量分域（dist 文件清单差分 + CHANGELOG 原文）

新增非 bundle 文件（0.87.1 无 / 1.0.4 有，共 31 个）：`core/mcp-servers.js`、`core/nested-tool-calls.js`、`core/virtual-models.js`、
`utils/output-files.js`；`extensions/mcp/*`（11）、`extensions/codemode/*`（6）、`extensions/tool-search/*`（2）；
`modes/interactive/components/*`（6：auth-url / easter-egg-3d / pi-logo / radius-login-selector / themed-text 等）、`modes/interactive/theme/system-theme.js`。
删除：`modes/interactive/components/daxnuts.js`（1，彩蛋）。
移动端可达面判断：内置扩展（mcp/codemode/tool-search）+ `core/*` 三件走 RPC 宿主；TUI 新件不经由移动端 UI（但会被 bundle 带入体积）。

### R14 依赖树、裁剪与保留清单

- **直接依赖**：`0.87.1` 19 项 → `1.0.4` **23 项**（`package.json` 实测）。新增 4：`@earendil-works/pi-codemode@^1.0.4`
  （依赖 `quickjs-wasi 3.6.2`）、`@earendil-works/pi-mcp@^1.0.4`（依赖 `cross-spawn`）、`brace-expansion 5.0.12`（直接依赖化）、`quickjs-wasi 3.6.2`。
- **本机全树实测**（`npm install --omit=dev --no-audit --no-fund @earendil-works/pi-coding-agent@1.0.4`；
  npm 11.19.0 / node v24.21.0，2026-10-06）：**121 包 / 15,050 文件 / 145 MB（未裁）**；
  对照 0.87.1 资产 = 9,808 文件 / 80 MB（dist 13 + node_modules 67），pi.tgz 12,414,480 B。
- 相对 0.87.1 资产**新增顶层包恰为** `@esbuild` / `@types` / `esbuild` / `quickjs-wasi`，**无消失项**。
- **可裁证据（运行时 0 引用）**：`@earendil-works/chord`（唯一直依赖 = `esbuild 0.28.2`）——全树 `grep -rl '@earendil-works/chord' --include=*.js`
  **0 命中**，pi bundle 内 `chord`/`ChordHost`/`composition runtime` 特征串 0 命中；bundle 里唯一的 `esbuild` 字样是 undici 的
  `typeof esbuildDetection<"u"`（bundler define，非 import）⇒ `chord` + `@esbuild/*`（12 MB）+ `esbuild` + `@types/*`（3 MB）可一并裁（同 ISSUE-018 口径）。
- **不能按「未用供应商剔除」删的**：`openai`（1.0.4 升 6.40.0→7.19.0，体积 +14 MB）、`@google/genai`、`@anthropic-ai/sdk`（0.124.0→0.129.0）、
  `@aws-sdk/client-bedrock-runtime`、`@smithy/node-http-handler` —— 它们是 `pi-ai` 的**运行时依赖**（`pi-ai/package.json` 实测），
  且 0.87.1 资产也保留了同族包（先例一致）；ISSUE-018 裁剪表里的该项**对本轮不适用**。
- **锁文件（1.0.1 起上游无 shrinkwrap）**：本轮用 `npm install` 生成的 `package-lock.json` 冻结解析结果；
  实测解析版本：`openai 7.19.0` / `@anthropic-ai/sdk 0.129.0` / `@google/genai 2.21.0` / `undici 8.10.2` /
  `jiti 2.7.0` / `typebox 1.3.27` / `highlight.js 10.7.3` / `web-streams-polyfill 3.3.3`（后五项与 0.87.1 资产同版）。
- **Node 兼容**：两版 `engines.node = ">=22.19.0"`；设备内嵌 `libnode.so` = **v26.4.0**（ISSUE-078 实测）满足。
- **原生件盘点**：0.87.1 资产含 `pi-tui` 六平台 prebuilds（darwin/win32/linux，Android 不用）；1.0.4 新增 `quickjs-wasi` 为
  `quickjs.wasm` + 5 个 WASI 扩展 `.so`（`crypto/encoding/headers/structured-clone/url`），**非 Node 原生 addon**。

### R15 App 侧适配点（代码面）

1. **`disposition`（0.99.0 新增；RPC 类型面唯一增量）**：`1.0.4 dist/core/agent-session.d.ts:167-168` 原文
   `export type QueuedInputDisposition = "handled" | "queued";`、`export type PromptDisposition = QueuedInputDisposition | "started";`。
   `dist/modes/rpc/rpc-mode.js:302-317`：`prompt` 的 success 响应由 `preflightResult` 回调**提前**发出（`.catch` 只在 preflight 未成功时才回 error），
   `data.disposition`：`started`（起 run）/`queued`（排队）/`handled`（被扩展命令或输入处理器消费，**不会起 run**）；
   `steer`/`follow_up` 响应同样带 `disposition ∈ handled|queued`。
   ⇒ App 适配：**`handled` 不得死等 `agent_settled`**；`started/queued` 维持现有等待链路。待办 U12（读 `chat_page.dart` 发送链路后落地）。
2. **RPC 类型 diff 全文仅 9 行**（`diff rpc-types.d.ts` 实测）：import 行 + 上述三处 `data:{disposition}` ⇒ 其余字段**零漂移**。
   ISSUE-079 原文列的「R3 七处差异复测」（`get_commands` sourceInfo / `contextUsage.percent` / `--no-session` 无 sessionFile /
   AssistantMessage 附加字段 / `thinkingLevelMap` / `steeringMode` 默认值）**不在类型面**，属运行时行为差异 —— 已在本地探针/真机回归范围，**[U]** 本轮未逐条复测。
3. **azure 改名（1.0.3 breaking）**：若老设备 `auth.json` 里有 `azure-openai-responses` 键，1.0.4 视为无此凭证。
   本 App 出厂设置已留空（A2），影响面 = 「用户在新旧版本里自配过 azure」的设备；**[U]** 是否有此类设备/用户未取证。

### R16 待探针（升级执行时的验证项）

- **U9（codemode 可用性）**：`quickjs-wasi 3.6.2`（2 MB）在设备 `libnode.so v26.4.0` 上的加载与执行。
  证据：**全树 `grep -rl 'node:wasi' --include=*.js` = 0 命中**（纯 `WebAssembly.*` 路径）⇒ 无新增原生编译门槛的**推断**；
  仍需本地探针 + 真机跑一次 `builtin:codemode` 脚本（ISSUE-079 §6）。
- **U12（`disposition` 路径）**：`handled` 不死等（读码 + 真机扩展命令用例）——**2026-10-09 已落地**（`CHANGELOG.md:690`、`MEMORY.md:57`；残余见 [TODO.md](TODO.md) B12）。
- **[U] U10/U11、U13~**：ISSUE-079「关联」里提到的 R16-U9~U12 为**原缺失文档的编号**，U10/U11 内容本轮**不可复原**（无盘上证据），
  如执行中需要，按当时验收清单另行立号 —— 不得凭空回填。

## 规范依据（standards.txt）

职责定位取自 `standards.txt` 文末职责表：**`RESEARCH.md` = 外部研究资料 / AI 什么时候读：Research 任务时**（原文归档 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt):322；根目录无同名文件，见 VS-A A-17）。
「已核实 / 未核实」二分法来自同文 §4 MUST 精神（原文 `:189-196`：先读源文件、先搜现有实现），以及 [AGENTS.md](AGENTS.md) §5.3「没有证据不得写 PASS」。互链：[TODO.md](TODO.md)、[MEMORY.md](MEMORY.md)、[DECISIONS.md](DECISIONS.md)。
