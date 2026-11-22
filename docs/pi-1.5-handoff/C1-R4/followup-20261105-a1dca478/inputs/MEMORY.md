# MEMORY.md

> 本文件 = 长期稳定知识：跨会话必须记住的约定、事实与踩坑，「需要时」读。
> 相关：[AGENTS.md](AGENTS.md) 规则 ｜ [PROJECT.md](PROJECT.md) 项目是什么 ｜
> [TROUBLESHOOTING.md](TROUBLESHOOTING.md) 怎么排查 ｜ [CHANGELOG.md](CHANGELOG.md) 做过哪些修改。
> 历史来源 `.workbuddy/memory/MEMORY.md`（**已降级为历史副本**，冲突以本文件为准）。
> 规范原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。

## 1. 项目定位（一屏事实）

- PiPocket = 安卓平板/手机上的 pi coding agent 图形客户端，**B1 纯本机**（内嵌 Node 26.4.0 + pi 1.3.0，
  不需要电脑/Termux）；**单 App 双风格（2026-10-09 合并）**：包名 `com.pipocket.pipoc`、标签 PiPocket，
  22 套主题运行时可切换（21 PiPoC 暖白**默认** / 22 PiPoG 深色）。（D22）
- 代码仓库 `F:\workspace\pi-mobile\pipocket`（**git 在 `pipocket/` 下，不在工作区根**）。
- 当前交付 **v1.4.4 / 253**（**平板已装** 2026-10-29 00:09:58；**手机仍 v1.4.3 / 252**；pi 1.3.0 / assetVersion 12）。> 已更正（2026-10-28）：原「当前交付 v1.4.3 / 252（双端已装）」→「**v1.4.4 / 253（平板已装、手机仍 1.4.3/252）**」，依据：`pipocket/app/pubspec.yaml:19` = `version: 1.4.4+253`、`app_version.dart:11,14` = `v1.4.4` / `253`、平板 `dumpsys package` = `versionName=1.4.4 / versionCode=253`、平板 `base.apk` sha256 `60c6f7c4…7eca2c` = `releases/`。**v1.4.3 / 252 为上一交付**（2026-10-21，双端；FGS 合规）；**v1.4.2 / 251 更早**（2026-10-20）；**v1.3.8 / 248 更早**（2026-10-12；assetVersion 10 / pi 1.1.0 时点，测试基线 53/53）。**v1.3.0 / 240 为历史交付**（2026-10-11，**内嵌引擎 pi 1.0.4 → 1.1.0（assetVersion 9 → 10）+ 新能力接入**（`agent_settled.aborted` / `tool_execution_end.durationMs` / `defaultTools` 增量语义），平板优先交付；中间交付 v1.2.50 / 239 = 手机 02/03 遥测条竖排修复 + 手机 MCP 黄字清理、v1.2.49 / 238 = 模型选择固化）；
  **v1.4.4 / 253**：versionCode 253，APK 77,876,582 B / sha256 `60c6f7c4…7eca2c`（本版 AAB 未打）；平板覆盖装（`firstInstallTime` 未变），含会话批量多选（删除/导出 ZIP/克隆/加前缀重命名 + 全选 + 单选中「更多」；前缀保留尾空格）。**v1.4.3 / 252**：APK 77,847,794 B / `0afc0fb5…d6da97`、AAB 88,411,790 B / `9e49e56f…3164d`；双端曾装（手机 03:02:34、平板 03:42:21），FGS 通知权限 + START_NOT_STICKY + specialUse 说明。**v1.4.2 / 251**：APK 77,846,722 B / sha256 `50086eaa…a306`、AAB 123,818,556 B / `f8b63a58…901a`，为更早版。v1.4.1 / 250：release 77,854,290 B / sha256 `0a5a…a6ba`，更早。v1.4.0 / 249（assetVersion 11）为历史候选，已被取代。
  历史链（**已非当前值**）：v1.4.0 / 249（2026-10-20，pi 1.3.0 / assetVersion 11，已被 v1.4.1 取代）；v1.2.36 / 225（phase-148，2026-10-10，**A13 bento 日志块按稿（codeBg `#1E56D0`）+ A3 压缩停止键**；
  上一版 v1.2.35 / 224 = A13 色彩管线复核更正（稿直读）+ skeuo VU（v1.2.34 / 223 为中间构建）；
  再前：v1.2.33 / 222 = A8 进度反馈最终版；v1.2.31 / 220 = A13 补绘三套（**其六处取值已被 v1.2.34/35 复核更正**）；
  再前：v1.2.24 / 213 = ISSUE-097 npm 目录丢失自愈（+ ISSUE-096 陈旧 npmCommand 清理）；v1.2.22 / 211 = A9 组头连续化 + 过滤空态 + B16 诊断面扩类型；
  v1.2.20 / 209 = A9「只看当前工作区」开关（默认关）；v1.2.19 / 208 = ISSUE-095 重命名可见化 + ISSUE-094 冷启动导出修复；
  v1.2.17 / 206 = B4 中止不落兜底 + 批次 C 端到端；v1.2.16 / 205 = ISSUE-093 + 批次 B 取证；v1.2.15 / 204 = ISSUE-092；v1.2.14 / 203 = 平板端全量交付闭环；
  上一版 v1.2.13 / 202 = ISSUE-090 收口 + A10 横屏补测；v1.2.3/192 为中间构建已删除）；minSdk 24 / targetSdk 36；内嵌资产 **assetVersion 12 / pi 1.3.0**（**历史**：v1.4.0/249 = 11 / pi 1.3.0；v1.3.8/248 = 10 / pi 1.1.0；v1.2.36/225 期 = 9 / pi 1.0.4）。
> 已更正（2026-10-11 三次，**历史时点；现行见 §1 当前交付 v1.4.4 / 253（平板已装）**）：原「当前交付 v1.2.36 / 225（phase-148，2026-10-10）+ 内嵌资产 assetVersion 9 / pi 1.0.4」→ 现「**当前交付 v1.3.0 / 240 + 内嵌资产 assetVersion 10 / pi 1.1.0**」（中间交付 v1.2.50 / 239、v1.2.49 / 238 保留为历史链；依据回源：`pipocket/app/assets/engine/engine_manifest.json:1` = `{"assetVersion": 10, "piVersion": "1.1.0"}`；`pipocket/app/pubspec.yaml:19` = `version: 1.3.0+240`；`pipocket/app/lib/app_version.dart:11,14` = `v1.3.0` / `240`；[CHANGELOG.md](CHANGELOG.md):15-32；`pipocket/releases/VERSIONS-v1.3.0.md:10-16`）。
> 已更正（2026-10-11 二次；**已被「三次」更正取代 —— assetVersion 9 亦非当前值，当前 = 12（2026-10-20）**）：原「assetVersion 7」→「assetVersion 8」（补 jiti，v1.2.37）→ 曾「assetVersion 9」
> （补 dist 运行期依赖闭包漏项 17 包：chalk/diff/ignore/minimatch/semver/yaml/undici/highlight.js 等；v1.2.38 / 227；
> `pipocket/releases/VERSIONS-v1.2.38.md`）。
> 已更正（2026-10-10 续）：原「…→ 现 **v1.2.24 / 213**」→「v1.2.35 / 224 / `4a49c02`（代码 `dbb879c`）」→ 现「**v1.2.36 / 225**」（代码 HEAD `8ff2ff3`；v1.2.25~28 合并交付、v1.2.34/223 为中间构建，依据 [CHANGELOG.md](CHANGELOG.md) 代码基线节；`app/pubspec.yaml:19`；`app/lib/app_version.dart:11,14`）。
- 真机：平板 Xiaomi Pad 7S Pro（`25053RP5CC`，serial `02888C1205441540`）；手机 OPPO PMA110（`3B1647011PA00000`）
  ——**两机同接时所有 adb/flutter 命令必须带 `-s/-d`**。（README.md:3-12,21；pubspec.yaml:19；acceptance.md:3-4）

> 已更正：原「内嵌 pi **0.85.1**」→「**0.87.1**」→「**1.0.4**」（2026-10-08 phase-88 引擎换代，assetVersion 6→7）→「1.1.0」（v1.3.0，assetVersion 10）→ 现「**1.3.0**」（v1.4.1 起，assetVersion 12；现行 v1.4.2；2026-10-20）。（progress.md:25，commit `4cbd072`；`app/assets/engine/engine_manifest.json:1`）
> 已更正：原仓库路径「`F:\workspace\pi mobile glm53flash\pipocket`」→ 现「`F:\workspace\pi-mobile\pipocket`」。
> 已更正：原「包名 `com.pipocket.pipocket`，versionName 1.0.0」→「双 flavor 双包名 + v1.1.10 (122)」
> → 现「**单包 `com.pipocket.pipoc` + 标签 PiPocket**」（2026-10-09 合并，见 [DECISIONS.md](DECISIONS.md) D22）。（README.md:8-9）

## 2. 用户协作习惯

- 中文；**提示词要短**，偏好「先定规格、再动手」——每条 issue 开工前写全 `pipocket/issues/ISSUE-00N.md`
  （【做什么】【验收标准 checkbox】【被什么阻塞】）。
- **多给判断题少给填空题**；不喜欢空转，让做的事直接做、做完给结论。
- 坏消息要在动手前说；做不到要给可选方案。
- **拒绝接收用户 API key**（敏感凭证不进对话/日志/记忆）——用假 key 本地复现通常就够定位。
- 文档整理力度（2026-10-06 拍板）：十文档落工作区根；旧文档归档 `archive/`；`pipocket/` 零改动；`_scratch/` 只增不删。

## 3. 架构约定（改代码前必读）

> 节名逐字固定：[AGENTS.md](AGENTS.md) §0 第 1 条直接引用「`MEMORY.md` 的『架构约定（改代码前必读）』节」。

- `EngineService`：只管进程生命周期 + JSONL 帧拆装 + RPC 关联。**别绕过它自己 `Process.start`**。
- `SessionManager`：会话列表/切换/新建/重命名/删除/导出/分叉/克隆 + `enterWorkspace()`。
- `SettingsManager`：`settings.json`/`auth.json`/`models.json`/`engine_args.json`/**`mcp.json`（MCP 暴露配置面，ISSUE-082）**。**配置写入必须走它**。
- `WorkspaceManager`：工作区持久化 + 路径计算 + 权限桥，**刻意不 import EngineService 以免循环依赖**。
- `providers.dart`：供应商目录（**新增供应商只改这里**）；`provider_card.dart`：凭证录入 UI。
- 前台 Service：`EngineForegroundService`（specialUse），引擎启动成功后经 MethodChannel 拉起。
- **两条执行通道刻意分开**：① 常驻 `--mode rpc`（JSONL）② 一次性 CLI（`runCli`/`piVersion`，纯文本、跑完即退）。
  混用会污染帧解析。
- **工作区链路**（ISSUE-029）：`WorkspaceManager` → `EngineService.cwdOverride` → `SessionManager.enterWorkspace()`。
  **别再把 cwd 写死成 `support.path`**；两条入口（GUI 按钮 / `/cd`）**必须共用同一个 `enter(path)`**。
- **聊天框本地命令**（`local_commands.dart`）：`/cd /pwd /ws /import /tree /help`（2026-10-09 F3 新增后两条）。
  **`/` 开头的输入永不发给模型**（未命中也不发；例外：命中 pi 扩展/提示模板/技能命令表时经 `prompt` 转发，`chat_page.dart:796-813`）；
  行首加空格 = 当普通文本发。回显存 `_notices`，**渲染时与 `_msgs` 拼接**——别塞进 `_msgs`。
  `/import <会话文件.jsonl>` = 校验头行 → 按 `slug(cwd)` 落位 `<pihome>/sessions/` → `switch_session` → 跨工作区时同步
  `WorkspaceManager` + `cwdOverride`（ISSUE-083）；`/tree` = `get_tree` 只读概览（**就地切分支 `navigateTree` 只给扩展、RPC 不可达**）。
- **资源页（设置页「扩展与技能」组 → 资源，ISSUE-084/F4）只读**：技能/提示模板清单**直接取 pi 的 `get_commands`**
  （pi 自扫自校 ⇒ App 不重做目录扫描与 frontmatter 校验，避免 D19 类漂移）；主题取 `<pihome>/themes` + `settings.themes`
  显式目录的文件（`themes` 由 **TUI** 消费 ⇒ 对 RPC 宿主是否生效 **UNKNOWN**，UI 如实标注）。
  纯函数在 `resource_catalog.dart`（`resourcesFromCommands` / `themeEntriesFrom`），页面 `ui/resources_page.dart`。
  **只读定案**：写入=重做 pi 的扫描+校验、写后须重启引擎、App 无文件选择器（`dir_picker` 只能选目录、root 固定共享存储）；
  **用户等价通道 = 设置页 `skills`/`prompts`/`themes` 路径列表指向 `/sdcard`**（真机验证即用此通道）。
  ⚠️ **铁律（L34）**：条目的**路径回退值必须与数据来源同源** —— 主题可能来自多个目录，**不得**用
  `$_piHome/themes/<name>.json` 兜底（v1.2.3 因此显示假路径，真机抓到后修）；没有来源就给 null 并显示「未给出路径」。
- **图片块（ISSUE-085/F5）**：pi 的图片形状 = `{type:"image", data:<base64>, mimeType, note?}`
  （`read` 读图片文件 `tools/…/read.js:27,38,105`；用户附图被规范化进 content `core/agent-session.js:1499`；
  codemode 的 `models.generateImages()` 同形状）。App 侧：`ChatBlock.images`（`PiImagePart`）+
  `ui/chat.dart` 的 `PiImageStrip`（限高 / 失败可见 / >8 MB 只说明 / 点图放大），工具卡**折叠态也显示图片**。
  ⚠️ **`contentText()` 不得加 `[图片]` 占位**：它参与用户消息**回显去重**，加了会重复气泡（单测锁该语义）。
  **分类器 / 图像生成 = codemode 沙箱内能力**（`models.classify()` / `models.generateImages()`），
  **虚拟模型 = 扩展 API**（`pi.registerVirtualModel()`）⇒ App 侧只消费结果，不做注册。
- 聊天页渲染是**帧驱动**（ISSUE-025）：`_Blk.reveal` 记已显示字符数（-1=全显），`Ticker._onTick` 每帧揭示 +
  `_followScroll()` 每帧走 28%。**别改回事件里 setState + jumpTo**。
- **主题体系 v3（2026-10-08）**：22 套主题规格 = `app/lib/ui/theme_specs.dart`（纯 Dart；**新增/调整主题只改这里**）；
  `PiTokens` 是它的 Flutter 投影（含语义槽位：brand/nav/bubble/字体角色/特效），
  `ThemeConfig(theme.id + theme.mode)` 持久化，旧 `theme.style` 自动迁移（warm→21 PiPoC / cool→22 PiPoG）；
  **官方双套支持浅/深，其余 20 套固定亮度**；选择器 `ui/theme_picker.dart`、特效层 `ui/theme_effects.dart`。
  **别再引入 `isWarm` 风格二分**（已清零；页面只消费 token 语义槽位）。
- **引擎 1.1.0（2026-10-11 起，v1.3.0；assetVersion 10）的三处口径变化**（这三处由 pi 1.0.4 引入、1.1.0 沿用；**历史**：1.0.4 为 2026-10-08~2026-10-11 期间口径）：① `get_session_stats` **无 `contextUsage`**
  ⇒ 用 `tokens.total / get_state.model.contextWindow` 折算（`EngineService.percentFromStats`）；
  ② `prompt`/`steer`/`follow_up` 响应带 **`data.disposition`**，`handled` = 被扩展消费、**不起 run**（别等 `agent_settled`）；
  ③ `pihome/models-store.json` 是 **pi 自管的用户级商店**（首启 `{}`，目录内嵌 dist）⇒ App 只 write-if-missing。
  MCP 管理走 `pi mcp` **一次性 CLI 通道**（D19）；`switch_session` 用 `sessionPath`、`set_model` 用 `provider+modelId`。
- **MCP 暴露配置面 = 直读写 `pihome/mcp.json`（D23 修订 D19，2026-10-09/ISSUE-082）**：
  命令面（`add/remove/login/logout`）仍走 CLI；**既有服务器的 `exposure`/`toolExposure` 改动必须直写文件**
  —— `pi mcp` **无** `--tool-exposure`（`extensions/mcp/cli.js:212-225`）、`mcp add` 同名**整体替换**条目
  （`config.js:152-162`，会丢 url/env/headers）、`list --json` 的 `toolExposure` 是**从已连接工具反推**的
  （`cli.js:369-376`，连接失败即无字段）⇒ 读不回用户配置。
  写回语义**照抄** pi `updateMcpServerConfig`：`codemode` 写**非覆盖型**条目 ⇒ **删键**；`codemode-deferred` 别名归一；
  保留原缩进 + 末尾换行；非法值/未知服务器/坏 JSON ⇒ **抛错不落盘**（pi 侧非法值会让整条服务器被跳过并记 `errors`）。
  归口 `SettingsManager`（`readMcpText`/`mcpEntries`/`setMcpExposure`/`setMcpToolExposure`），**只写全局文件**，
  项目级 `.pi/mcp.json` 仍只读；有项目级覆盖（`list --json` 的 `override`）⇒ UI 禁用编辑。
  ⚠️ **pi 换代后回扫** `core/mcp-servers.js`（`MCP_EXPOSURES`/`getMcpToolExposure`）与 `extensions/mcp/config.js`
  （`updateMcpServerConfig`）——本项直接依赖其语义。
- **主题差异的三层结构（2026-10-08 v1.1.13 定型）**：① 令牌 `theme_specs.dart`（D18）；
  ② 背景/纹理/磨砂 `ui/theme_effects.dart`；③ **组件签名** `ui/theme_signature.dart`
  （18 形态 × 22 主题，`piSignatureByTheme` 映射；接入引擎栏签名板 + 手机设置页顶部）。
  **铁律：设计稿里的演示遥测（百分比升降 / 次数 / 延迟 / dB）一律不落实现**，只用真实运行态数据 +
  阈值标签（GROW/WATCH/ACT），见 D20。设计稿核对口径：`00-MASTER-INDEX` §2 结构 + §一 视觉特征列 + `renders/` 220 张。
  **18 形态已于 2026-10-08 逐套真机验证 18/18**（证据 `_scratch/signature-sweep/`）。
- **真机点按坐标会随导航项增删漂移（2026-10-08 实测）**：设置页新增「MCP 协议生态」后，平板设置左导航列
  从 x≈300 移到 x≈500–900，沿用旧坐标的 22 次点击**全部落到 rail 与导航列之间的空白**（截到设置页而非目标页）。
  纪律：**任何导航/页面结构变更后，先截图确认高亮项再批量点按**；选择器的滚动态也会变，坐标不可跨状态复用。
  已标定（v1.1.16）：平板 rail x≈80（引擎≈330 / 聊天≈540 / 设置≈640）、选择器 21≈(1218,1838)、✕≈(2326,266)；
  ⚠️ **2026-10-09 三次更正（Xiaomi Pad 7S Pro，竖屏 2136×3200，v1.2.0 实测）**：上行的 rail 坐标**已过期**——
  实测四项 rail 图标中心 y ≈ **引擎 300 / 会话 512 / 聊天 660 / 设置 813**（x≈80）；按旧值点 y=640 会**落空**（页面不变），
  按 y=585 会点到会话标签区。同轮另一次误触：设置页**工具开关行** y=1401/1531/1661/1791/**1921**（左列 x≈1330、右列 x≈1930），
  按估算值点 y=1615 结果**改到了 write 开关** ⇒ **估算坐标必须先用截图/像素扫描定位，再点**（L28 同族）。
  手机 rail 底部导航 y≈3040；
  ⚠️ **2026-10-09 二次更正（PMA110，1440×3168，v1.1.74 实测）**：手机**设置页是单列可滚列表、没有左导航列**
  ⇒ 「设置左导航『外观』」这类坐标**不成立**。实测真实路径与坐标（设置页滚动到中部）：
  **「外观」分区标题 y≈1877..1949**、**「选择主题」行 y≈2045（clickable，x 中心≈720）**、
  其上一行「App 主题（当前：…）」y≈1981（也 clickable）；底部导航四项 **x 中心 = 180/540/900/1260，y 中心≈2924**。
  主题选择器的 ✕ 坐标**尚未标定**（下轮进网格后先截图确认）。
  ⚠️ **2026-10-09 实测更正（PMA110，1440×3168）**：手机底部导航可点 bounds = y **2808..3040**
  ⇒ **点击中心应为 y≈2924**（原记「y≈3040」是下边界；沿用它点到空白，实测三次都兜回引擎页）；
  四项 x 中心 = **180（引擎）/ 540（会话）/ 900（聊天）/ 1260（设置）**。

- **工作区「单目录授权」的正确形态**（2026-10-10 A8，v1.2.30）：引擎要**真实路径**（子进程裸 FS I/O），SAF 的内容 URI 无效
  ⇒ 免「所有文件访问」的唯一可行做法是 **SAF 选目录 → 一次性拷贝进 `<appExternal>/imported/<名>/` → 设为工作区**
  （Kotlin `DocumentsContract` 递归、上限 5000、同名整目录替换；UI 必须明示「不同步」）。
- **内置 npm 的两条不变量**（2026-10-10 ISSUE-096/097，v1.2.23/24）：① `npmCommand` 只在 `<support>/npm/bin/npm-cli.js` **存在**时注入；入口缺失时**必须清掉自己写过的那条**（否则留下悬空路径，pi 会 spawn 不存在的文件）；② `extractNpm()` **幂等且必须在引擎启动前跑一次**（它原来只在用户点「安装引擎资产」时跑 ⇒ 目录丢失永不自愈）。
- **`engine_active` marker 语义**（2026-10-10 B5/B6 实测，v1.2.23）：引擎启动写入 ISO 时间戳、**用户显式停止时删除**、被系统杀时保留 ⇒ App 启动见「marker 存在 + 引擎未运行」即 `autoResumeIfNeeded()` 自动拉起；运行中被杀由退避策略自愈（引擎卡显示「已自愈 N 次」）。
- **`message_end` 的失败信息在 `message.*` 里**（2026-10-10 B16，v1.2.22）：判对话级失败要读 **`frame["message"]["stopReason"] == "error"`** 或 **`frame["message"]["errorMessage"]` 非空** —— **不是**顶层 `stopReason`（首版按顶层读 ⇒ 真机诊断帧一条没落）。纯函数 `messageEndFailed()`（`engine_log.dart`）固化该判据，与 `chat_reducer.dart` 的 UI 口径一致。
- **流式中发送 = steer / followUp 二选一**（2026-10-10 五十八期实测）：`steeringMode` = one-at-a-time 时弹层询问——
  **steer**「立即打断当前生成，把新指令并入本轮」；**followUp**「本轮完整结束后再执行」；**选完选项必须再点「确认发送」**（否则弹层不关、消息未发）。
  设置里「流式中发送（记忆）= 每次询问/记住」控制是否每次都问。
- **MCP 添加/验证口径**（2026-10-10 批次 D 实测，零成本）：入口 = 设置 → MCP 协议生态**整卡可点** → `MCP 服务器管理` →
  `＋添加 Server` → `添加 HTTP Server`（标识 / URL / 工具暴露等级 `direct`）；保存写**全局 `pihome/mcp.json`**，**重启引擎生效**。
  判「是否加载」**不要**看引擎页 `工具 ×N`（那只数内置工具开关）——要看管理页 **`已连接 … 运行态工具 ×1`** + **MCP 服务器侧握手日志**
  （`initialize` → `notifications/initialized` → `tools/list`）；项目级 `.pi/mcp.json` **只读**（诊断信息会显示「未找到」，属正常）。
  删除：点服务器行 → `删除` → 确认框（`从 mcp.json 中移除…`）。表单两字段**各聚焦后必须重新 dump**（软键盘顶偏弹层，见 L48）。
- **会话名是 pi 的一等数据**（2026-10-10 ISSUE-095，v1.2.19）：`set_session_name` 往会话文件追加 `{"type":"session_info",…,"name":…}`，`getSessionName()` **从后往前取最后一条**；`get_state` 回执里就有 `sessionName` ⇒ **列表/顶栏都必须读名字**（`sessionNameFromLines`/`sessionNameFromTail`），不能只用「首条用户消息」当标题，否则重命名看起来完全无效。
- **冷启动后要补同步会话态**（2026-10-10 ISSUE-094，v1.2.18）：`currentSessionFile` 只有 switch/new 会写；冷启动（引擎自己恢复会话）后必须由页面刷新补齐（`applyState(get_state回执)` / `syncSessionFile()`），否则导出等入口报 `Bad state`。
- **附图前先看模型能力**（2026-10-10 ISSUE-093，v1.2.16）：pi 模型目录的 `input` 决定能否读图（`modelSupportsImages`，缺字段 ⇒ 保守判不支持）；
  不支持时**必须提示 + 给一键切换**，气泡文案不得谎称「已作为视觉输入」（`chat_page._guardImageCapability`）。
- **切换会话必须同步工作区**（2026-10-10 D25，v1.2.15；用户拍板）：`SessionManager.switchSession` 内部按**目标会话头行 `cwd`**
  同步 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride`（判据 = 纯函数 `session_files.workspaceToSync`，同值不动）；
  **不要在页面里各自写工作区**（双写会分叉）；引擎页订阅 `sessionChanged` 后调 `refreshWorkspace()` 重取「工作区」卡。
- **实底强调色统一走 `PiTokens.brandBg/brandFg`**（2026-10-10 D24，v1.2.14）：
  **π logo / 模型键 / 引擎栏『运行中』徽标 / 工具卡『执行成功』徽标** 是稿里**同一套**语义
  （该套 `accent` 实底 + 对比字；官方 PiPoG = 白底 `#FFFFFF` / 黑字 `#0D0D0D`）。
  别再各处手写 `accent`/`okSoft`：非官方主题 `brandBg==accent`、`brandFg==btnText`；失败态徽标仍走 `errText/errBg`。
  **次级胶囊**（思考档位 / 上下文 / 金额 / 条数）走 `PiTokens.chipBg`：`pipog && dark ⇒ #383838`（稿值），其余 = `accentSoft`。

## 4. 外部事实依据（已核实，别凭记忆改）

- 供应商与凭证：pi.dev/docs/latest/providers —— `auth.json` `{type:'api_key',key,env?}`，权限 0600。
- baseUrl/自定义端点：pi.dev/docs/latest/models —— `models.json` `providers.<id>.baseUrl`。
- **平板横屏坐标（FACT，2026-10-10 / A10）**：横屏时**屏高只有 2136**（坐标空间 3200×2136，而 `wm size` 仍报自然尺寸 2136×3200）
  ⇒ 任何 swipe 的 y **必须 ≤ 屏高**，否则越界会被当成 **home 手势**把 App 滑到桌面，制造「页面滚不动/回不去」的假象。
  另：横屏视口实测 **2014 px**（引擎页 ListView），日志卡固定 dp（折叠内层 112 dp / 展开 380 dp）⇒ 展开态在横屏**被视口截断**，
  死区必须**两口径并列**（可见 21.1% / 内容 47.2%）。
- **会话统计口径（FACT，2026-10-10 / ISSUE-090；回源 pi TUI `footer.js`）**：用量按消息 `usage` 累加（assistant/toolResult/compaction/usage 条目同并一组）；
  **缓存命中 = cacheRead/(input+cacheRead+cacheWrite)**；**时延类只能实时观测**（pi 不落时长）：`message_start→首个 text_delta`=TTFT、
  `message_start→message_end`=模型用时、`tool_execution_start→tool_execution_end`=工具用时 ⇒ **历史/导入会话无时长样本，UI 一律 `—`**。
  实现在 `app/lib/usage_metrics.dart`（纯逻辑，与扫文件的 `session_stats.dart` 职责不同）。
- **脱敏广度（FACT，2026-10-10 / ISSUE-089）**：诊断帧与**导出的诊断包**在写入/导出时都过 `EngineLog.redactLine`，
  覆盖：JSON 凭据字段、token 前缀族（`sk|ak|pk|rk|api|key|tok|token`）、平台标识符（`org|wrk|acct|account|team|project|workspace|tenant|user|uid`）、
  `<id>` 形态、`Bearer`。**仍未覆盖**：`AKIA…`/`AIza…` 这类**无分隔符**形态 ⇒ 接新供应商时要回看这条。
  诊断包落点：`/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/`（**adb 可读**，便于自检脱敏）。
- **compact 诊断面（FACT，2026-10-10）**：开关 = `engine_args.json` 的**自定义键** `diagCompactFrames`（`engine_service.dart:268`），
  **需重启引擎生效**；v1.2.10 起在「设置 → 压缩与重试」有 UI 开关（B15）。开启后引擎日志落
  `[diag →] type=compact` / `[diag ←] compaction_start|compaction_end`（脱敏；`←` 行**不含** `elapsedMs`，只能按时间戳相减）。
  实测：~30.6k tokens 会话手动压缩 **7.2 s** 完成（首帧 12.7 ms）；**不开诊断面时 App 侧完全无痕**（400 行日志零 compact）⇒ 排障先确认观测面已开（LESSONS L39）。
- **模型能力（2026-10-10 付费轮，零成本 RPC 实测，FACT）**：三家凭证（OpenCode Go / DeepSeek / Kimi 中国站）共 **35 个模型**，
  `type` **全部是 `chat`** ⇒ **没有任何 `image` / `classifier` 类型模型** ⇒ pi 的 codemode `models.generateImages()` / `models.classify()`
  **无可用模型**（要做得先加图像类凭证：OpenAI / Google 一类）。**支持图像输入**（`input:["text","image"]`）的有
  `deepseek/deepseek-flash`、`moonshotai-cn/kimi-k2.6·k2.7-code·k3`、`opencode-go/{qwen3.7-plus,qwen3.8-flash,qwen3.8-max,glm-5.3-flash,mimo-*,gpt-5.6-luna,gpt-6-luna,grok-4.6/4.7,…}`；
  **图像输入上限** = `inputLimits.images.resize{maxWidth:2000, maxHeight:2000, maxBytes:4718592(4.5MB), jpegQuality:80}`（真机注记 1335×2000 佐证）。
  **聊天页附件入口确实可用**（`chat_page.dart` `_pickAndAttach` → `+` 按钮；设置页那句「批次3后排期」已过时）。
- **生态包装入的实际含义（F6/ISSUE-086 回源，FACT）**：用户级安装落点 = `<pihome>/npm`（**与 `auth.json` 同处私有目录**，
  `core/package-manager.js:1730-1741`）；npm 命令 **无 `--ignore-scripts`** ⇒ 依赖包的安装脚本**会在安装时执行**（`:1525`）；
  扩展包**在 pi 进程内**加载（`:1506-1509`）⇒ 与引擎同权限。**选型结论：本项目不预装任何第三方包**；
  优先级 = **skills/prompts（数据包）> extensions（代码包）**；App 侧只做**知情提示**，**不承诺**防供应链攻击；
  选型清单与判据见 [RESEARCH.md](RESEARCH.md) **R17**（待评项 **U14**）。
- `settings.json` 全量键：pi.dev/docs/latest/settings。RPC 命令：pi.dev/docs/latest/rpc。
- **RPC 共 33 个命令**（`chunk-JVUZSMYM.js` 的 switch），**没有任何 attach / 设 cwd 的命令**。
- **pi 没有「工作区」抽象**，等价物是**工作目录 cwd**；sessions 按 cwd 分组存储。
- **pi 本身没有 `/cd`**（内置斜杠命令 23 个）——聊天框里的 `/cd` 是 **App 自己的本地命令**，两者别混。
- **`switch_session` 会采用目标 session 文件的 `header.cwd`** 并重建 runtime，**实测通过**
  （`_scratch/probe-cd-switch.mjs`）；对比 `new_session` **改不了** cwd。
- 路径规则：`getDefaultSessionDirPath(cwd) = <agentDir>/sessions/--<cwd 去开头 /、把 / : \ 换成 ->--`；
  `CURRENT_SESSION_VERSION=3`。
- **文件进对话**（ISSUE-026/028）：`@file` 在 RPC 模式被**显式拒绝**；三条可用通道 = 图片 `prompt.images`
  base64 ／文本内联进 `prompt.message` ／大文件走 `bash cat`。**PDF/Office pi 无解析器**。
- `pi install <source>` **来源必须带前缀**（`npm:`/`git:`/`https://`/`ssh://`/`./`）；**pi 参数错误时退出码仍是 0**
  → 判成败看输出文本不是 exitCode。
- `--mode rpc` 属非交互模式 → `defaultProjectTrust=ask` 实际是**忽略项目级资源**（`ask` ≡ `never`，不弹框）；
  只有 `always` 才加载 `.pi/settings.json` 与项目扩展，要信任需 `--approve`。
- 实测差异清单见 `pipocket/docs/rpc-probe.md`（顶部版本号 0.85.1 属**时点记录**）。

> 已更正：`PRD.md:3,231` 与 `rpc-probe.md:3` 记「pi 0.85.1 + Node v24.21.0」——那是 **2026-09-20 闸门实测的时点事实**，
> **不是当前值**；当前为 **pi 1.1.0 + Node 26.4.0**（assetVersion **10**，2026-10-11 v1.3.0 起；**历史时点**：9 = v1.2.38 补 dist 依赖闭包、8 = v1.2.37 仅补 jiti 的过渡代、7 = 2026-10-08 起的上一代、6 = 内置 npm 代）。引用时须标时点。（engine_manifest.json:1）

- **引擎资产打包口径（FACT，2026-10-11，ISSUE-098 定格）**：pi 的扩展 loader
  （`pi-apk/dist/bundle/chunks/jiti-static-loader-*.js`）从 **pi 包自身目录**向上解析 `jiti`；npm 安装的 pi 把它
  **嵌套**在 `@earendil-works/pi-coding-agent/node_modules/jiti`。⇒ **裁剪资产（只留 `dist/`）必须手动带 `pi-apk/node_modules/jiti`**；
  漏掉即「任何扩展加载失败 → pi 退出 → App 自愈 3 次判引擎异常」（**历史时点** assetVersion ≤7 的实际后果）。
  备选修法：引擎 env 注入 `NODE_PATH=<含 jiti 的 node_modules>`（**历史时点**：本机同版 pi 1.0.4 A/B 已验证；App `engine_service.dart:294-313` 有 `extraEnv` 通道）。
  同类风险：`package.json` 里任何「声明但未打包」的依赖都会被 loader 在运行时命中 ⇒ 换代后要做「依赖清单 ↔ tgz 成员」对账（LESSONS L61）。

## 5. 构建流程（可复用）

1. **静态分析**：`F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe analyze`（flutter CLI 需 git，dart 不需要）；
   **零问题**是提交门槛。
2. **robocopy 同步到镜像** `F:\workspace\pipocket-rel-build\app`（排除 `build/ .dart_tool/ .gradle*/
   key.properties local.properties`）→ **前台** build；`robocopy` 与 `flutter build` **必须分成两条命令**
   （合一条会 `2m1s` 静默死掉）。
3. **构建前确认镜像根有 keystore**：`…\pipocket-rel-build\releases\pipocket-release.keystore`
   （缺了 `validateSigningRelease` 失败，白跑 6 分钟）。
4. **合并后单包构建（2026-10-09 起，不再带 `--flavor`）**：`flutter build apk --release --target-platform=android-arm64`；
   且**必须先钉 `JAVA_HOME=C:\Program Files\Java\jdk-22`**（PATH 上的 JDK 27 会打断 Gradle `jlink`）。
   ⚠️ 镜像首次构建需 `flutter pub get --offline`（本机 pub.dev 不可达；`--no-pub` 跳过在线检查）。
5. **同签名 `adb install -r` 保留数据**（签名 SHA-256 恒为 `450abf95…10b556`）；**重打后必须覆盖 `releases/`**。
6. **版本号三处必须同步**：`pubspec.yaml` 的 `x.y.z` 与 `+N`、`app_version.dart` 的 `kAppVersion` 与
   `kAppVersionCode`（`main.dart` 引用 `kAppVersion`）。**当前代码三处一致 = v1.4.4 / 253（2026-10-28）：`pubspec.yaml:19` = `version: 1.4.4+253`；`app_version.dart:11,14` = `v1.4.4` / `253`。当前交付 = v1.4.4 / 253（平板已装；手机仍 v1.4.3/252）。**
   > 已更正（2026-10-28）：原「当前三处一致 = v1.4.3 / 252（双端已装）」→ 现「**v1.4.4 / 253（平板已装、手机仍 1.4.3/252）**」（依据 `pubspec.yaml:19`、`app_version.dart:11,14`、平板 `dumpsys package` 1.4.4/253（装机记录见 PROJECT.md））。
7. **真机验证靠截图**（设备端 `screencap -p` 再 pull），uiautomator 只辅助取坐标。

- **keystore 有两个位置，不是两份**：① 权威/交付位置 `pipocket/releases/pipocket-release.keystore`
  （**禁删**，丢失无法覆盖升级）；② 镜像构建位置 `…\pipocket-rel-build\releases\…`——因 `key.properties`
  的 `storeFile` 相对 `android/` 解析，副本构建必须把 keystore 放到**副本根**的 `releases/` 下。（README.md:130）

## 6. 验证陷阱（已踩过，别再踩）

- **`adb shell input text` 会把英文当拼音合成成中文**（`npm:@zzz` → 「你配吗: @啸啸喷」）→ 绕过：**逐词
  `input text` + `input keyevent 62`（空格提交候选）**；数字/英文候选通常首选就是原文。
  > 时点补充（2026-10-09 F2 实测，HyperOS 16 + `font_scale 1.0`）：`f2probe`、`https://example.com/mcp`、`special_tool`
  > **全部逐字命中、未被拼音化** ⇒ 该现象**与当前 IME 状态相关，不是恒定行为**；原绕过法仍作保底，不要据此删掉它。
- **`keyevent 4`（BACK）不能用来收软键盘**——根页面无 dialog 时会把 App 整体退出，**且会杀掉 `pi` 子进程**（ISSUE-027）。
- **点按坐标一律从 uiautomator 取，不要目测截图**（截图是缩放后的 720 宽）；**每次点击前必须重新 dump**
  （设备会旋转/进自由窗口，坐标空间随时变）。
  ⚠️ **补充（2026-10-09 F2 实测，LESSONS L32）**：**有软键盘（IME）参与时，dump 坐标与截图会错位**（本次差 ≈320px，
  按 dump 点「添加」连点两次无效）⇒ **dump 与截图必须互校，以截图量测为准**（预览缩放比 = 真机宽 ÷ 预览宽），
  点完再截一张确认状态变化。**「每次点击前重新 dump」不足以覆盖这一条。**
- **uiautomator 对部分 Flutter Text（小字号/行内）不给 `content-desc`** → **截图才是可靠 oracle**。
- **`input text` 的空格必须写成 `%s`**（2026-10-09 F3 实测）：`adb shell input text '/import /sdcard/x.jsonl'` 会被 shell
  按空格拆参 ⇒ **只打进第一个词**（回执表现为「参数为空」）。分多次 `input text` 拼、或空格写 `%s`。
- **平板与手机的导航布局不同，坐标不可互用**（2026-10-09 F3 实测）：平板竖屏是**左侧 rail**（x≈95；引擎 322 / 会话 472 /
  聊天 622 / 设置 772），手机才是**底部导航**（x 中心 180/540/900/1260，y≈2924）。按手机坐标点「聊天」在平板上无效（停在原页）。
- **`input keyevent 66`（Enter）可当发送键**：与聊天页提示「Enter 发送」一致，省去找发送按钮坐标（2026-10-09 F3 实测）。
- **平板锁屏/唤醒竞态会截到全黑图** → 先 HOME→重进 App 再截，别急着判渲染 bug。
- **`adb exec-out screencap` 经 PowerShell `>` 会转 UTF-16 损坏 PNG** → 设备端 `screencap -p /sdcard/x.png` 再 pull。
- **`flutter test` 在本机起不来**（`Unable to connect to flutter_tester process`）→ 需断言的逻辑抽成
  **无 flutter 依赖**的纯 dart 文件，走 `tools/run-logic-tests.ps1`。
- **引擎子进程名是 `pi` 不是 `node`** → `ps | grep node` 抓不到 ≠ 引擎没起来；正确判据
  `ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '`，**PPID 应等于 App 主进程 PID**。
- **release 包 `run-as` 不可用**（not debuggable）→ 设备端私有目录只能靠 UI 观察。
- **MethodChannel 取来的路径必须显式判空**：`nativeLibraryDir` 返回空串会拼成 `/libnode.so`，报
  `OS Error: Read-only file system, errno = 30`——错跟病因毫无关系。
- **桥接功能的失败原因必须透出到 UI**（`piVersion()` 原实现失败返回 null → UI 只显示「探测中…」）。
- **现象为真 ≠ 归因成立**：判据本身也可能是错的（ISSUE-075/076 教训）。
- **否定判定必须交叉验证**：判断「某文件不存在」时不要用会被截断的复合 glob 下结论——工具会提示
  「Showing 100 of N paths」，**截断 ≠ 不存在**；必须换窄路径 glob / grep / 直接 read 复核。
- `pm clear <pkg>` 可模拟全新安装（会连凭证一起清掉）。
- **逐像素比对设计稿前，必须先把平板 `font_scale` 钉到 1.0**（2026-10-08 踩到）：本机
  `settings get system font_scale` 出厂为 **1.25**，而 `UI-Design-Gemini/renders/**` 全部按 **1.0** 出图
  ⇒ 真机所有文字比稿大 25%，会制造**假缺陷**（「模型键被省略」「页头标题偏大」），并诱导改错代码。
  正确姿势：`adb shell settings put system font_scale 1.0` → 重启 App → 再抓图；
  结论里注明基线。（**固定 dp 的差异**如 `chipHeight` 不受影响，仍是真实差异。）
- **同一元素在稿与真机的 y 位置可能差十几到几十 dp**（页头行高/卡片高度不同）⇒ 定点采样（固定 x,y）
  会把「取到别的元素」误判成「颜色不对」；**先用局部放大图确认位置，再采样**。
- **平板逻辑视口 = 稿 canvas，1 稿像素 = 1dp**（2026-10-08 实测，FACT）：`wm size` = **3200×2136**、
  `wm density` = **400**（DPR 2.5）⇒ 逻辑视口 **1280×854**，与 `UI-Design-Gemini/renders/*_tablet_wide_*.png`
  的 canvas **完全一致**。因此**稿里量到的像素数可直接当 dp 用**（例：05 巨型数字高 18 稿像素 = 18dp）；
  真机截图的像素数 ÷ 2.5 即为 dp。逐字形比对（ink 宽/高比）时用这把尺子最省事。
- **多轴可变字体：PIL `set_variation_by_axes` 必须按轴序传值**（2026-10-08 踩到）：`Inter-VF.ttf` 的轴序是
  `[Optical size, Weight]`，传 `[800]` 会把 800 写进 **opsz**（Weight 留默认 400）⇒ 标定出来的字形其实是
  **w400**，整轮「候选字体宽高比」结论错位。取轴序：`font.get_variation_axes()` 先打印再传。
- **反查真机实际渲染字重的办法**：同一字串按各权重本地渲染，与真机 ink **宽度**比对
  （Syne `0.56`：w400 = 115px / w800 = 225px / 真机 = 219px ⇒ 判定 Flutter 把 `fontWeight` 落到了 `wght` 轴）。
- **真机 `adb screencap` 的色彩空间随设备而变（FACT，2026-10-11 更正口径）**：
  - **平板 Xiaomi Pad 7S Pro = Display-P3**（2026-10-08 逐字节实测）：spec 的 sRGB 令牌做 sRGB→P3 换算可得同值 —— accent `#1E88E5→#4286DE`、
    ok `#43A047→#5D9E52`、error `#E53935→#D3483E`、codeBg `#1E293B→#20293A`；**中性色不变** ⇒ 平板比色前 **P3→sRGB**
    （`_scratch/ui-plan-06-2026-10-08/p3_probe.py`：正反矩阵 + 往返自检），否则饱和色出假缺陷（首轮 06「遥测块 Δ36/26/18」即假）。
  - **手机 OPPO PMA110 = sRGB**（2026-10-11 实测）：PNG 带 `srgb` 标记；锚点直读 `#1E56D0`/`#D4AF37` 均 **Δ0** ⇒ 手机**直读**，
    套 P3→sRGB 反把 `#1E56D0` 转成 `#0057D8`（假差异）。
  - ⇒ 比色前**先按设备**做色域自证（ICC/`srgb` 标记 + 已知锚点，且至少一个饱和色锚点）；台账判据见
    `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md` §1 **S5**；手机侧见 `_scratch/phone-closeout-2026-10-10/README.md` §1、LESSONS **L59**。
- **设计稿（`UI-Design-Gemini/renders/*.png`）是 sRGB，比色时一律直读、禁止做 P3→sRGB**（2026-10-10 立，LESSONS **L56**）：
  判据 = 无 ICC + 稿原像素与规格 hex 逐字节相同（bento hero `#1E56D0`、neubrutalism 三格 `#FFDE59/#5CE1E6/#FF66C4`、
  skeuomorphic 面板 `#3A2312`）。**管线 = 稿直读 + 真机 P3→sRGB**；对稿做转换会得到过度饱和目标
  （v1.2.31 曾据「两侧同转」误改六处取值，且用同一转换自证 ⇒ 假 PASS，已全部更正）。
- **彩色 `codeBg` 的容器文字必须按亮度自适应**：`t.codeBg.computeLuminance() < 0.5 ? 浅字 : 深字`
  （06/07 等浅色主题的 codeBg 是强调色实底）。改 `codeBg`/`syntax` 类令牌前先 grep **全部落点**
  （引擎日志 / 工具卡展开输出 / markdown 代码块 / 内嵌自检块 / MCP CLI 块 / 签名组件），逐处确认文字色。

## 7. 环境事实与工具链

- Flutter SDK `F:\flutter-sdk`（Dart 3.13.4）；adb `…\Android\Sdk\platform-tools\adb.exe`。
- `JAVA_HOME=C:\Program Files\Java\jdk-22`；`GRADLE_USER_HOME=F:\workspace\.gradle-home-b`。
- 构建镜像 `F:\workspace\pipocket-rel-build\app`（**构建前确认镜像根有 keystore**，见 §5）。
- **工作区根归属（2026-10-06 整理后）**：原地保留 `.pi/pi-agent-ide/`、`.workbuddy/memory/`、`.zcodeignore`；
  已归位（B2）`archify-out/`→`docs/architecture/`、`.qoder-credits/`→`.tools/qoder-credits/`、
  `ui-out.txt`→`archive/ui-out-2026-09-20.txt`、孤儿 `node_modules/`→`archive/node_modules-orphan-2026-10-06/`；
  映射见 [archive/README.md](archive/README.md) A5/A6。
- **禁删清单**（与 `pipocket/ondevice-android/AGENTS.md` 的 Termux 侧清单**同构互补**，非冲突）：
  仓库侧 2 项 = `pipocket/releases/pipocket-release.keystore`、`F:\workspace\.gradle-home-b`；
  Termux 侧 4 项 = `~/.gradle`、`~/android-sdk`、`~/bin`、`~/.android/debug.keystore`。
- 无 shell 时的只读证据：`pipocket/.git/logs/HEAD`（reflog）可读 commit 历史。

> 已更正：原「Bash 工具 coreutils 缺失／PowerShell 不回传 stdout」→ 现「本 harness 的 `bash`/`pwsh` 可用且正常回传」。
> ⚠️ **「shell 不可用」有两种成因，别混**：① 旧环境 = coreutils 缺失（命令找不到）；② 本会话 = 渐进披露未解锁
> （报 `ctx.shell.execute is not a function`，阶段 3 才解锁）——现象相似、成因完全不同，不要据此写「环境坏了」。

## 8. 文档维护纪律

- **单一权威源**：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 过程明细，
  `acceptance.md` 只记验收结论），**禁止**多处并行维护同一份进度（历史双源漂移，见 [LESSONS.md](LESSONS.md)）。
- 写文档**不虚构** commit/issue/行号；每条事实带来源标记。
- 过时记录改写格式：`> 已更正：原「…」→ 现「…」（依据）`。
- 引用规范原文一律用归档路径 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)
  （工作区根**没有** `standards.txt`）。
- 踩坑生命周期：一次性 → [CHANGELOG.md](CHANGELOG.md)；可复现 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md) →
  [LESSONS.md](LESSONS.md) → 会再发生则升级 [AGENTS.md](AGENTS.md)。

## 规范依据（standards.txt）

对应职责表 `MEMORY.md = 长期稳定知识 / 需要时` 一行（原文 `:316`）。standards.txt 未规定 MEMORY.md 的内部小节；
本文件按「跨会话必须记住」的四类填充：协作习惯 / 架构约定 / 外部事实依据 / 构建流程，并补齐验证陷阱、环境事实与文档纪律。
