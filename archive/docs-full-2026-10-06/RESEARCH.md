# RESEARCH.md — 外部研究资料

> **记录什么**：外部研究资料 ｜ **AI 什么时候读**：Research 任务时（`standards.txt` 职责表）
> **判定口径（本文件的硬纪律）**：每条必须带来源（URL 或 `file:line`），并显式标注 **【已核实】**（有本机实测 / 真机 PASS / 官方文档 + 实测对照）或 **【未核实】**（推断、待补测、本轮未复核）。未核实的一律不得被下游文档当作结论引用。
> 生成：2026-10-06 ｜ 素材源：`pipocket/docs/rpc-probe.md`、`pipocket/docs/install.md`、`pipocket/docs/app-improvement-plan-2026-09-21.md`、`pipocket/ondevice-android/README.md`、`pipocket/issues/*`
> 过时/矛盾复核依据：`_scratch/standards-reorg/VERIFY-STALE.md`（v1，22 条）+ `VERIFY-STALE-ADDENDUM.md`（11 条 A-15~A-24）。
> 当前事实基线（引用外部资料时的对照锚点）：内嵌引擎 **pi 0.87.1 + Node 26.4.0**，**assetVersion 6**（`pipocket/app/assets/engine/engine_manifest.json:1`）；交付 **v1.1.10 / 122**（`pipocket/app/pubspec.yaml:19`）。
> 纪律：本文件**只做外部资料索引与核实结论**，不复述项目进度（进度见 [CHANGELOG.md](CHANGELOG.md)）。

## 0. 使用说明

- **外部** = 本项目仓库之外的事实来源：pi 官方文档、随包 pi 资产源码、设备端实测、第三方方案（npm / skill / dsh）。
- 每条结构统一为：**来源 → 结论 → 对本项目的影响 → 核实状态**。
- 版本敏感：早期实测多发生在 **pi 0.85.1 / Node 24.21.0**（`pipocket/docs/rpc-probe.md:3`），当前资产为 **pi 0.87.1 / Node 26.4.0 / assetVersion 6** ⇒ 凡跨版本的结论都标了版本。

---

## 1. 【已核实】条目

### R1｜pi 官方文档四篇的核实结论
- **来源**：`pi.dev/docs/latest/providers`、`/models`、`/settings`、`/rpc` —— 项目内登记于 `.workbuddy/memory/MEMORY.md:51-53`（标注「已核实，别凭记忆改」）；行为侧与本机实测对照见 `pipocket/docs/rpc-probe.md`。
- **结论**：① **providers**：凭证存 `auth.json`，形如 `{type:'api_key',key,env?}`，权限 0600；② **models**：自定义端点走 `models.json` 的 `providers.<id>.baseUrl`；③ **settings**：`settings.json` 全量键以官方 settings 文档为准；④ **rpc**：RPC 命令名与官方一致，但**字段细节与本机实测有 7 处差异**（见 R3）。
- **影响**：本项目两条架构纪律的规范依据 —— 「配置写入必须走 `SettingsManager`」「新增供应商只改 `lib/providers.dart`」；任何 JSON 键名争议**一律以实测为准**（`pipocket/docs/rpc-probe.md:54`）。
- **核实状态**：【已核实】（行为层：随包资产 + 本机 RPC 实测）；⚠️ **URL 层未核实** —— 本轮未联网复核这四个 URL 的可达性与当前版本（见 §4-U1）。

### R2｜RPC 命令集与能力边界
- **来源**：pi 0.87.1 随包资产 `chunk-JVUZSMYM.js` 的 command switch（`.workbuddy/memory/MEMORY.md:54`）；`pipocket/docs/rpc-probe.md`；`pipocket/issues/ISSUE-026.md`、`ISSUE-029.md`。
- **结论**：RPC 共 **33 个命令**；**没有任何 attach 或「设 cwd」的命令**；`fork` 需 `entryId`（配 `get_fork_messages`）；`clone` 无参；`compact` 可带 `customInstructions`；**流式中发 `prompt` 必须带 `streamingBehavior`（`steer`/`followUp`）**；`prompt` **只支持 `images`（base64）**，无通用 file attachment 字段；`@file` 写法在 RPC 模式被**显式拒绝**。协议本体是 **JSONL over stdin/stdout**（非 WebSocket、非 HTTP、无端口）。
- **影响**：`/cd` 与工作区切换只能靠「种 session 头行 + `switch_session`」；附件只能走 `prompt.images` / 文本内联 / `bash cat` 三通道；`rpc()` 收敛在 `EngineService` 一个函数里（未来换传输层可控）。
- **核实状态**：【已核实】（随包资产源码 + 本机实测）

### R3｜RPC 实测与官方文档的 7 处差异（以实测为准）
- **来源**：`pipocket/docs/rpc-probe.md:56-64`（实测时间 2026-09-20；pi **0.85.1** / Node v24.21.0 / Win11；原始日志 `_scratch/rpc-log.jsonl`）。
- **结论**：① `get_commands` 命令对象字段实为 `sourceInfo:{path,source,scope,origin}`（文档写顶层 `location`/`path`）；② DeepSeek usage 多出 `reasoning`（思考 token 数）；③ **`contextUsage.percent` 是「百分数单位的小数」**（`0.1671` = 0.1671%），**非 0~1 比例**（前端直接以 `%` 显示、进度条再 clamp）；④ `--no-session` 下 `get_state.data` **无** `sessionFile`；⑤ AssistantMessage 多出 `responseId`/`rawStopReason`/`thinkingSignature`；⑥ thinking 档位受 `thinkingLevelMap` 限制（`deepseek-v4-pro` 只映射 high/max，设 low 返回 success 但静默忽略）；⑦ 默认 `steeringMode` 实测为 `one-at-a-time`（文档示例 `"all"`）。
- **影响**：文档说的 7 档 thinking ≠ 所有模型都有 7 档；上下文百分比实现必须按「百分数小数」处理；会话文件字段缺失分支要兼容。
- **核实状态**：【已核实】**但版本为 pi 0.85.1** ⇒ 是否在 0.87.1 仍成立**未复测**（见 §4-U2）。

### R4｜文件进对话能力矩阵
- **来源**：`pipocket/issues/ISSUE-026.md`（查证结论）、`pipocket/issues/INDEX.md:79-90`、`pipocket/docs/rpc-probe.md`；真机证据 `pipocket/docs/acceptance.md:218`（O5）。
- **结论**：

  | 文件类型 | 能否进对话 | 通道 |
  |---|---|---|
  | 图片 jpg/png/gif/webp/bmp | ✅ 视觉输入 | `prompt.images` base64（或放工作目录让 `read` 读） |
  | 纯文本/代码/CSV/JSON | ✅ | 内联 `prompt.message` / `read` / `bash cat` |
  | PDF / Office / 压缩包 | ❌ | pi 无解析器，UI 必须明说做不到 |
  | `@file` 写法 | ❌ | RPC 模式显式拒绝（源码印证） |

- **补充**：RPC 的 `bash` 命令**默认把输出写进对话上下文**（`excludeFromContext:false`），输出落为 `role:"bashExecution"` 会话条目 ⇒ `bash cat <文件>` 是 RPC 侧「把文件内容送进对话」的正规通道；`excludeFromContext:true` 时仍写盘但加标记（= 交互式 `!!cmd`）。
- **影响**：附件 UI 的分流与拒绝文案由此矩阵决定。
- **核实状态**：【已核实】—— 图片通道已真机 PASS（平板 phase-78 + 手机 phase-85 视觉模型逐字母/三图形全对，`pipocket/docs/acceptance.md:218`）；**边界**：文本模型下 App 仍写「已作为视觉输入」而不提示该模型不支持图片（未修，见 `ISSUE-028.md` 附注）。

### R5｜工作区 = cwd（pi 没有工作区抽象）
- **来源**：`pipocket/issues/INDEX.md:54-77`（实测结论汇总）、`_scratch/probe-cd-switch.mjs` 实测、`.workbuddy/memory/MEMORY.md:57-65`。
- **结论**：① pi **没有「工作区」抽象**，等价物是**工作目录 cwd**；sessions 按 cwd 分组存储在 `~/.pi/agent/sessions/`；② **pi 没有 `/cd`**（内置斜杠命令 23 个），终端里换目录靠 `cd /path && pi`（cwd 进程启动时定死）；③ **`switch_session` 会采用目标 session 文件头行的 `cwd`** 并重建 runtime —— 实测：种最小 session 头行 → `switch_session` → `success`，新会话也落在该目录的 sessions 下；目标目录不存在报 `MissingSessionCwdError` 且不崩；④ `new_session` **改不了** cwd。
- **Android 拦路虎**：引擎做**裸文件系统 I/O**，SAF 选出的 URI **不能当 cwd**；要支持任意文件夹必须 `MANAGE_EXTERNAL_STORAGE`（权限引导已验证可直达 `Settings$AppManageExternalStorageActivity`）⇒ 实现路线改为「所有文件访问 + 自建目录浏览器」（`Directory(path).listSync()`，无需原生代码）。
- **影响**：`/cd` 与 GUI 按钮**共用同一个 `enter(path)`**；引擎页写死的 `/storage/emulated/0/Documents` 卡片不补权限即便接线也不可用。
- **核实状态**：【已核实】（本机脚本实测 + 真机工作区切换 PASS，`pipocket/issues/INDEX.md:51`）。⚠️ 勿误读为矛盾：**pi 无 `/cd`，但 App 有 `/cd`**（App 侧本地命令，零模型调用，见 §3-M1）。

### R6｜设备端安卓开发路线（Termux + 四档探针）
- **来源**：`pipocket/ondevice-android/README.md:1-23`；`pipocket/issues/ISSUE-051/052/053/054/055.md`。
- **结论**（全部真机验证）：

  | 档 | 内容 | 结论 |
  |---|---|---|
  | 轻量 Java | `android-build.sh`（aapt→javac→d8→zipalign→apksigner） | ✅ 端到端 PASS（AI 写的 App 装机运行） |
  | 档 1 Kotlin | `kotlinc` + API36 `android.jar` + `core-lambda-stubs` | ✅ PASS（Kotlin/Java 双回归） |
  | 档 3 Gradle/AGP | gradle 9.7.1 + 伪 SDK + AGP 9.1.0 + androidx | ✅ 探针与产品化 PASS（`setup-gradle-sdk.sh` + `gradle-build.sh` + `template-gradle`） |
  | Compose | AGP 内置 Kotlin 2.2.10 + compose 插件 2.2.10 + UI 1.11.4 + material3 1.4.0 | ✅ 探针与 `template-compose` PASS |

- **限制（如实）**：Gradle 路线 **NDK / 多模块 / release 签名未验证**；Gradle 需 VPN 放行回环；Termux 需保持运行；安装需用户点确认；设备上读不到别的 App 的 logcat。
- **影响**：PiPocket 侧依赖 `TermuxBridgeReceiver`（广播替代 `am startservice`）+ FileProvider 安装桥。
- **核实状态**：【已核实】（`pipocket/issues/INDEX.md:179-183` 各档真机 PASS）

### R7｜dsh（DeepSeek Harness）平板版本状态
- **来源**：根 `项目记忆.md:1308-1343`（2026-09-2x 平板实测段；该文件归档后指向 [CHANGELOG.md](CHANGELOG.md)）。
- **结论**：① npm `next` **0.1.7-rc.1 不可行** —— 新增原生依赖 `node-addon-require-builtin` 在 npm 上**无 android-arm64 产物**（可选平台包只覆盖 darwin/linux/win），包内无源码可编译 ⇒ `dsh web` 启动即 `MODULE_NOT_FOUND`；② 按用户约定**回退 npm latest `0.1.5-rc.3`**，FunnelCakes `setup.sh` 原样重跑通过；③ **rc.3 认证坑**：dsh web cookie 写死 `SameSite=Strict`（`dsh-client-connection/lib/index.js:293`），从外部 App 打开 token URL 时顶层跨站导航不带 cookie ⇒ 永远 "authentication required"；打补丁 `Strict→Lax` 后正常（**升级 dsh 后需重跑** `~/dsh/fix-dsh-samesite.sh`）；④ 现状：`dsh --version` = 0.1.5-rc.3，服务 `127.0.0.1:3080`；⑤ `start_dsh.sh` 已加固（硬编码 `HOME/PREFIX/DSH_HOME` + cookie jar 探活）以修「3080 上跑的是另一个 DSH_HOME 实例 ⇒ token 对不上」。
- **影响**：设备端「能跑什么 Node 应用」的边界证据 —— **原生依赖无 android-arm64 预编译产物即不可行**（与 ISSUE-048「真二进制进不了 jniLibs」同族教训）；dsh 是平板上的独立服务，与 PiPocket 无代码耦合。
- **核实状态**：【已核实】（平板实测记录）

### R8｜archify skill 的安装路径机制
- **来源**：`pipocket/issues/ISSUE-049.md:10-17,25-27,64-68`（真机验收 PASS，2026-09-22，小米平板）；`ISSUE-047/048`（`pi install git:…` 不可用）。
- **结论**：archify 本来就是 **Agent Skill**，pi 原生支持 `settings.json` 的 **`skills` 数组直接指路径**，于是**绕开 git 与 npm**：① 本机 `git clone --depth 1 --filter=blob:none --sparse` + `sparse-checkout set archify`（只取 skill 子目录）；② `adb push` 到 `/sdcard/pipocket-skills/archify`；③ 设置页「扩展与技能 → skills（本地技能路径）」填该路径并保存；④ 重启引擎。真机结果：模型能复述 skill 名与 description、按 SKILL.md 流程执行、产物经官方 `validate --quality showcase` **9/9 全过（0 errors / 0 warnings）**。
- **发现的 gap 及其修复**：设备 bash 环境里**没有 `node`** ⇒ 依赖 node 的 skill 工具链跑不了。**修法（已实施，phase-80/v1.1.4）**：启动引擎时写 `<support>/bash_env.sh` 并注入 `BASH_ENV` + `PIPOCKET_NODE_BIN=<nativeLibraryDir>/libnode.so`，脚本内定义 shell 函数 `node() { "$PIPOCKET_NODE_BIN" "$@"; }`（**不带 `exec`**；**不做 `which`/PATH 垫片** —— App 私有目录文件被 SELinux 拒 exec）。真机判据：bash 里 `node -v` → `v26.4.0`。
- **已知边界**：只对 bash（含嵌套 bash）生效；`sh -c node …` 或 Python `subprocess` 直接 `execve("node")` 仍找不到；**bash 里的裸 `npm`/`npx` 是否可用未验证**（`npm:` 走的是 pi 的 `npmCommand` 注入，不是 PATH 垫片，见 `pipocket/docs/acceptance.md:137-140`）。
- **核实状态**：【已核实】（真机加载 + 官方 9/9 校验 + `node -v` 真机判据）

### R9｜移动应用工程评审的三批次路线（外部评审输入 → 已落地）
- **来源**：`pipocket/docs/app-improvement-plan-2026-09-21.md:1-19`（基线 git `78eec28` = phase-28；数据 = release APK 实际解包统计 + 真机实测 + 源码通读）；落地情况见 `pipocket/issues/INDEX.md:124-148`。
- **一句话结论**：**功能广度已经领先，工程健壮性明显落后** ⇒ 先停止加功能，做「可信 + 底座」两批，再回头补体验缺口。
- **三批次与落地**：A「可信」P0（生命周期止血 / 自愈对账 / 资产版本号）✅ phase-29/30/31；B「底座 + 观感」P1（EventHandler + chat_reducer + 测试收编 / 拆 `chat_page.dart` / 日志落盘脱敏 / 图标闪屏 / edge-to-edge）✅ phase-32/33/34；C「功能缺口」（文件插入 / 复制重新生成 / 长会话渲染 / 连通性自检 / 会话搜索）✅ phase-35，**D7 无障碍仍为降级可选**。
- **可复用量化事实**：APK 解压中**引擎资产（node + ICU + pi + 依赖库）占 ≈90%**，Flutter 本体 <8MB ⇒ **在 Flutter 层做瘦身收益 <1MB，性价比极低**（来源：`pipocket/docs/app-improvement-plan-2026-09-21.md:39-40`）；`chat_page.dart` 当时 49KB/~1400 行已到拆分临界点；`targetSdk 36` ⇒ Android 15+ **强制 edge-to-edge**。
- **明确不做（及理由）**：Flutter 层硬砍包体（`:311`）；**为 Play 上架改 SAF 单目录授权**（当前自签名侧载，`MANAGE_EXTERNAL_STORAGE` 合法且已在用，`:312`）；引入 `file_picker` 等第三方插件（保持自写 MethodChannel 风格，`:313`）；现做多会话并行（pi 单 runtime 不支持，`:314`）；大改主题系统（来源：`pipocket/docs/app-improvement-plan-2026-09-21.md:311-315`）。
- **核实状态**：【已核实】（评审为外部输入，落地结论已由后续 phase 真机验证）

### R10｜供应商/凭证排查与 pi CLI 的反直觉行为
- **来源**：`.workbuddy/memory/MEMORY.md:71-74,120-134`；`pipocket/issues/INDEX.md:105-108`；`ISSUE-024/047/048/078`。
- **结论**：① **假 key 即可复现绝大多数问题**（会拿到规范错误 JSON），不需要用户提供真 key —— 步骤：解 APK 内 `pi.tgz` 拿到真 pi → 用 managed node 起 RPC（`PI_CODING_AGENT_DIR=<临时home>` + `auth.json`）→ 发 `get_state`/`get_available_models`/`set_model`/`prompt` 读原始事件 JSON（脚本 `_scratch/probe-kimi.mjs` 可复用）；② pi 失败时 `message_end` 的 `content` 是**空数组**，错误在 `errorMessage` + `stopReason:'error'` ⇒ App 必须专门处理，否则错误被静默丢弃；③ `pi install <source>` **来源必须带前缀**（`npm:` / `git:` / `https://` / `ssh://` / `./`），裸名字报 `Path does not exist`；④ **pi 参数错误时退出码仍是 0** ⇒ 判成败看输出文本而不是 exitCode；⑤ `--mode rpc` 属非交互模式 ⇒ `defaultProjectTrust=ask` 的实际行为是**忽略项目级资源**（`ask` ≡ `never`，不弹框），只有 `always` 才加载 `.pi/settings.json` 与项目扩展，要信任需 `--approve`；⑥ Kimi 三条产品线 key 不通用：ID 必须含 `moonshotai-cn`（中国站）/ `moonshotai`（国际站），`kimi-coding` 是**会员订阅专用**（只认 OAuth Bearer），填开放平台 key 必然 401。
- **影响**：「先本地复现，别瞎猜」的方法论来源；③④ 是 ISSUE-047/066 的记录依据。
- **核实状态**：【已核实】（本机脚本复现 + 真机回归；`npm:` 一项已由 phase-86 真机端到端 PASS，`pipocket/docs/acceptance.md:213`）

---

## 2. 文档 vs 实测差异（**引用前必校正** —— 研究副产品）

> 这些是「文档里的外部/引擎事实已落后于实测」的条目，供后续任何文档引用时校正。完整清单见 `_scratch/standards-reorg/VERIFY-STALE.md` 与 `VERIFY-STALE-ADDENDUM.md`。

| # | 位置 | 文档现记录 | 实测（当前） | 依据 |
|---|---|---|---|---|
| D1 | `pipocket/docs/acceptance.md:35` | 「当前资产 = **5**（pi 0.87.1）」 | **assetVersion 6** —— **同一文件 `:101` 已写「assetVersion 5→6」⇒ 文件内自相矛盾** | `pipocket/app/assets/engine/engine_manifest.json:1`；`VERIFY-STALE-ADDENDUM.md:97-105`（A-23） |
| D2 | `pipocket/docs/PRD.md:25` | mermaid 节点 `minSdk 26` | **minSdk 24** / targetSdk 36 / compileSdk 36 | `pipocket/docs/acceptance.md:99`；`VERIFY-STALE-ADDENDUM.md:79-86`（A-21） |
| D3 | `pipocket/docs/rpc-probe.md:3` | 实测版本 pi **0.85.1** / Node **v24.21.0**；`:66-74` 仍标 7 项「尚未实测」 | 当前 **pi 0.87.1 / Node 26.4.0**（assetVersion 6）；7 项多数已由后续 phase 补齐但文档未回填 | `pipocket/app/assets/engine/engine_manifest.json:1`；`VERIFY-STALE.md:48-55`（S2）、`:178-185`（A-08） |
| D4 | `pipocket/docs/PRD.md:3,231` | `版本 v1.0 ｜ 依据：docs/rpc-probe.md 实测（pi 0.85.1）` | 同上；PRD 的功能映射结论不变，**引用版本号时须标注差异** | `VERIFY-STALE.md:178-185`（A-08） |
| D5 | `pipocket/README.md:59-72` | mermaid 图写 `UI <-- WS/REST 127.0.0.1 --> BR` | B1 纯本机实现**没有网络端口**：Dart `Process.start` 拉起 `libnode.so` 跑 pi `cli.js … --mode rpc`，按行 JSONL 收发 —— 该图是 v1 遥控电脑架构遗留 | `_scratch/archify-facts.md:10-12`；`VERIFY-STALE.md:169-176`（A-07） |
| D6 | `pipocket/app/README.md:40` | 产物「约 67MB」 | v1.1.10 实测 **73,747,214 B ≈ 70.3MiB**（v1.1.8 为 70,357,349 B） | `pipocket/README.md:39-40`；`VERIFY-STALE.md:160-167`（A-06） |
| D7 | 根 `项目记忆.md:40-41` | OPPO PMA110「未装 pipocket，**不是本项目目标机**」 | OPPO PMA110 已是**第二真机目标机**（phase-76/81/82/83/85/86 手机侧主战场） | `pipocket/docs/acceptance.md:4`；`pipocket/docs/progress.md:322`；`VERIFY-STALE-ADDENDUM.md:88-95`（A-22） |
| D8 | `pipocket/issues/INDEX.md:137` | ISSUE-034「错误行落盘」口径**待拍板** | **已拍板（phase-86）**：改验收口径、不改代码 | `pipocket/docs/progress.md:2237-2238`；`VERIFY-STALE-ADDENDUM.md:64-67`（A-20-1） |

## 3. 易误读（**不是矛盾，勿顺手改**）

> 本节条目本身是对的，登记目的是防止写作者「顺手改错」或复核者误判为矛盾（`VERIFY-STALE-ADDENDUM.md:107-136` A-24）。

- **M1｜pi 无 `/cd` ≠ App 无 `/cd`**：pi 侧确实没有（23 个内置斜杠命令无 cd/cwd/directory）；**App 侧有** —— `/cd` 是 PiPocket 在 `local_commands.dart` 实现的本地命令（`/cd /pwd /ws /help`），零模型调用，靠「种 session 文件 + `switch_session` 采用目标 session 的 `header.cwd`」实现（`.workbuddy/memory/MEMORY.md:42-45,57-63`）。
- **M2｜`adb shell input text` 把英文合成拼音中文**：属**设备输入法行为**，非记录错误；同段已给绕过法（逐词输入 + `keyevent 62` 空格提交候选），发消息类验证更推荐走本地 RPC 脚本（`.workbuddy/memory/MEMORY.md:100-102`）。
- **M3｜旧 WorkBuddy 工具环境记录 = 环境时点事实**：`.workbuddy/memory/MEMORY.md:124-127` 记「Bash 工具 coreutils 缺失 / PowerShell 不回传 stdout」，那是**旧 WorkBuddy 环境**；DSH harness 下 `bash`/`pwsh` 可用且正常回传。⚠️ **两种「shell 不可用」必须区分**：DSH 下若 `bash` 报 `ctx.shell.execute is not a function`，成因是**渐进披露阶段未解锁**，**不是** coreutils 缺失。
- **M4｜版本归属有「观测版 vs 交付版」两口径**：`v1.1.9/121` 是同 phase 中间产物、从未交付；交付为 `v1.1.10/122`。凡引用 ISSUE-069/075 的版本号须写明两口径，否则会被误读为矛盾（`VERIFY-STALE.md:234-241` A-14）。
- **M5｜keystore 两个路径不是两份文件**：权威/交付位置 = `pipocket/releases/pipocket-release.keystore`（禁删）；镜像构建位置 = `F:\workspace\pipocket-rel-build\releases\…`（因 `storeFile` 相对 `android/` 解析）。同一文件的两个位置（`VERIFY-STALE-ADDENDUM.md:36-43` A-18）。

## 4. 【未核实】/ 待补（**不得**被当作结论引用）

| # | 项 | 现状 | 待补动作 | 来源 |
|---|---|---|---|---|
| U1 | pi 官方文档四个 URL 的可达性与当前版本 | 项目内登记为「已核实」；**本轮未联网复核**（联网检索被策略拒绝，未取得外部快照） | 下次 Research 任务联网复核；或明确「以随包资产实测为准，不依赖线上文档」 | `.workbuddy/memory/MEMORY.md:51-53` |
| U2 | R3 的 7 处差异是否在 pi **0.87.1** 仍成立 | 实测发生在 **0.85.1**；当前资产 0.87.1 / assetVersion 6 | 用 `_scratch/probe-*.mjs` 对 0.87.1 重跑对照 | `pipocket/docs/rpc-probe.md:3`；`pipocket/app/assets/engine/engine_manifest.json:1` |
| U3 | `rpc-probe.md` §三「尚未实测」7 项 | 文档仍标 ⚠️；多数已由后续 phase 补齐（工具调用链、`extension_ui`、`switch_session`/`fork`/`clone`/`get_entries`/`export_html`、会话文件格式、`bash` 直连、`prompt.images`） | 回填文档或标注「历史留档」（已登记 [TODO.md](TODO.md) §5-E5） | `pipocket/docs/rpc-probe.md:66-74` |
| U4 | compact 跨供应商 stall 对照 | **不可判定**（大会话复现未执行；3 次 abort 无 logcat/诊断包痕迹） | 见 [TODO.md](TODO.md) §1-A3 | `pipocket/issues/ISSUE-061.md:17-21`；`pipocket/docs/acceptance.md:212`（O12） |
| U5 | `pi install git:` / `https:` / `ssh:` 来源 | 仍不可用（沙盒无 git；ISSUE-048 方案 A 全量回滚） | 无排期（已判 NO-GO） | `pipocket/issues/INDEX.md:165-166` |
| U6 | bash 环境里裸 `npm`/`npx` 是否可用 | **未验证**（`npm:` 可用走的是 `npmCommand` 注入，非 PATH 垫片） | 真机 bash 跑 `npm -v` 取证 | `pipocket/docs/acceptance.md:137-140` |
| U7 | npm 落盘后权限/可写性；修正后的降级路径 | 未验证（需构造「漏打 npm.tgz 的包」） | 见 [TODO.md](TODO.md) §1-A4 | `pipocket/issues/INDEX.md:211` |
| U8 | 0.87.1 资产目录里各模型的**网关可用性** | 只证 `opencode-go` 侧 `kimi-k2.6` 被 410 下架、`deepseek-v4-flash-vision-exp` 可用；其余 28 项**未逐项探活** | 逐项探活（有 token 成本，需拍板） | `pipocket/issues/ISSUE-068.md:154-156` |

## 5. 外部方案索引（采纳 / 否决 —— 避免重复调研）

| 方案 | 结论 | 理由 | 来源 |
|---|---|---|---|
| pi 原生 `skills` 路径机制（装 skill） | ✅ **采纳** | 绕开 `git:`/`npm:` 两条不可用来源；官方 `validate --quality showcase` 9/9 | `ISSUE-049.md:10-27` |
| pi 的 `npmCommand` 注入（内置 npm） | ✅ **采纳**（v1.1.10 落地） | 真机端到端 PASS；代价 +3,389,865 B | `pipocket/docs/acceptance.md:213` |
| `BASH_ENV` + `PIPOCKET_NODE_BIN` 注入 node | ✅ **采纳**（v1.1.4 落地） | 规避 SELinux 拒 exec 私有目录；不用 PATH 垫片 | `ISSUE-049.md:64-68` |
| SAF 单目录授权 | ⏸ **降级可选** | 引擎需裸路径 cwd；非 primary volume 不可靠；当前自签名侧载 | `pipocket/issues/ISSUE-029.md:435-454`；`pipocket/docs/app-improvement-plan-2026-09-21.md:312` |
| `pi install git:…` 系列 | ❌ **否决**（NO-GO） | 沙盒无 git；jniLibs 二进制与 wrapper 均被 SELinux/命名限制挡死 | `pipocket/issues/INDEX.md:165-166` |
| 引入 `file_picker` 等第三方插件 | ❌ **否决** | 保持自写 MethodChannel 风格 | `pipocket/docs/app-improvement-plan-2026-09-21.md:313` |
| Flutter 层硬砍包体 | ❌ **否决** | 引擎资产占 ≈90%，Flutter 层收益 <1MB | `pipocket/docs/app-improvement-plan-2026-09-21.md:39-40,311` |
| 多会话并行 | ❌ **否决** | pi 单 runtime 不支持，UI 应明示「同时只有一个活跃会话」 | `pipocket/docs/app-improvement-plan-2026-09-21.md:314`；`pipocket/issues/INDEX.md:213-214` |

## 规范依据（standards.txt）

本文件的职责定位来自 `standards.txt` 文末职责表：**`RESEARCH.md` = 外部研究资料 / AI 什么时候读：Research 任务时**（规范原文已归档为 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt):322；工作区根不再保留同名 `standards.txt`，见 `_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md:27-34` A-17）。「已核实 / 未核实」二分法来自同文 §4 的 MUST 精神——**先查证再动手**（原文 `:189-196`：Read the relevant source files / Search for existing implementations），以及本项目 [AGENTS.md](AGENTS.md) §5.3「没有证据不得写 PASS：不可复现/不可达的如实写『未验证 / 不可判定』」。本文件与 [TODO.md](TODO.md)（未闭环项）、[MEMORY.md](MEMORY.md)（长期稳定知识）、[DECISIONS.md](DECISIONS.md)（为什么这么设计）互链。
