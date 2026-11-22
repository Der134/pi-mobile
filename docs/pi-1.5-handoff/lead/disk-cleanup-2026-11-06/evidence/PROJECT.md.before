# PROJECT.md

> 本文件 = 项目是什么。进入项目先读这一份，再按需读 [AGENTS.md](AGENTS.md)（规则层）。
> 相关：[MEMORY.md](MEMORY.md) 长期知识 ｜ [DECISIONS.md](DECISIONS.md) 为什么这么设计 ｜
> [TODO.md](TODO.md) 下一步 ｜ [CHANGELOG.md](CHANGELOG.md) 做过哪些修改。
> 规范原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)（根目录无同名文件）。

## 1. 定位

- PiPocket = 安卓平板/手机上的 pi coding agent 图形客户端，**B1 纯本机**：ARM64 Node 26.4.0 + pi 1.3.0
  内嵌在 APK 里，不需要电脑、不需要 Termux、不依赖远程服务。（README.md:3-5,21）
- 非官方客户端，基于 MIT 开源项目 pi（`@earendil-works/pi-coding-agent`）构建，不使用官方 logo。（README.md:14,146）
- API Key 只存本 App 私有目录，永不外传、界面永不回显。（README.md:15）
- **单 App 双风格（2026-10-09 起，用户拍板合并）**：包名 `com.pipocket.pipoc`、应用标签 **PiPocket**；
  22 套主题运行时可切换（21 = PiPoC 暖白 **默认** / 22 = PiPoG 深色），**默认主题固定 21**；
  原「PiPoC / PiPoG 两个独立 App、数据各自独立」**已作废**（→ [DECISIONS.md](DECISIONS.md) D22）。
- 当前装机：**平板 = v1.4.4 / 253 release；手机 = v1.4.3 / 252 release**（平板 2026-10-29 00:09:58 覆盖安装，数据保留）。
  **v1.4.4 / 253 = 当前交付 / 平板已装**（2026-10-28；资产 12 / pi 1.3.0；release APK **77,876,582 B** / sha256 `60c6f7c4…7eca2c`；
  本版 **AAB 未打**；`dart analyze` 0 / 逻辑 **56/56**；会话批量多选（长按；删除/导出 ZIP/克隆/加前缀重命名；全选与单选中「更多」；前缀保留尾空格）；
  [pipocket/releases/VERSIONS-v1.4.4.md](pipocket/releases/VERSIONS-v1.4.4.md)）；
  上一版 v1.4.3 / 252（2026-10-21；双端已装；资产 12；release **77,847,794 B** / sha256 `0afc0fb5…d6da97`；
  AAB **88,411,790 B** / sha256 `9e49e56f…3164d`；Play FGS 合规：通知权限 + START_NOT_STICKY + specialUse 说明；
  [pipocket/releases/VERSIONS-v1.4.3.md](pipocket/releases/VERSIONS-v1.4.3.md)）；
  上一版 v1.4.2 / 251（2026-10-20；双端曾装；资产 12；release **77,846,722 B** / sha256 `50086eaa…a306`；
  SAF 上架合规 + 中止「半截+提示」+ A26 工具卡语义；
  [pipocket/releases/VERSIONS-v1.4.2.md](pipocket/releases/VERSIONS-v1.4.2.md)）；
  上一版 v1.4.1 / 250（2026-10-20；双端曾装；release **77,854,290 B** / sha256 `0a5a0d5b…a6ba`；
  [pipocket/releases/VERSIONS-v1.4.1.md](pipocket/releases/VERSIONS-v1.4.1.md)）；
  上一版 v1.3.8 / 248（2026-10-12；**除 21/22 外每套主题加「主题对应装饰图案」+ 交互区安全遮罩**（用户新需求）；
  测试基线 **53/53**（v1.3.8 时点））；
  上一版 v1.3.7 / 247 = 修手机「打字时输入框离键盘太高」（IME inset 双计；114.3dp → 47.2dp）；
  更早 v1.3.6 / 246 = A25 收口（工具卡「运行中」+「已中止」，双端判据全 PASS）；**v1.3.5 / 245 与 v1.3.3 / 243 = 中间构建（非交付物）**；
  更早 v1.3.2 / 242 = UI 文案口径修正；v1.3.1 / 241 = `defaultTools` 纯增量 + 模型 `NEW` 标记 + 分类器分区只读；
  上一版 v1.3.0 / 240 = **内嵌引擎 pi 1.0.4 → 1.1.0 + 新能力接入**（`agent_settled.aborted` / `tool_execution_end.durationMs` / `defaultTools` 增量语义），平板优先交付；
  上一版 v1.2.50 / 239 = 手机 02/03 顶部遥测条竖排修复 + 手机 MCP 黄字清理（**未升引擎资产**）；
  再前 v1.2.49 / 238 = 模型选择固化 + 中止卡片保持现状；
  历史（v1.2.36 之前）：v1.2.36 / 225 = A13 bento 日志块按稿 + A3 压缩停止键；
  上一版 v1.2.35 / 224 = A13 色彩管线复核更正（稿直读）+ skeuo VU（v1.2.34 / 223 为中间构建）；
  上一版 v1.2.31 / 220 = A13 按稿补绘三套（bento/neubrutalism/skeuomorphic）+ 设备侧色彩空间更正（其六处取值**已被 v1.2.34/35 复核更正**，见 LESSONS L56）；
  上一版 v1.2.30 / 219 = A8 SAF 导入；v1.2.29 / 218 = A7 语义全补；v1.2.28 / 217 = 18 极光 + 04/15 徽标；
  v1.2.24 / 213 = ISSUE-097 npm 自愈 + ISSUE-096 陈旧 npmCommand 清理；
  上一版 v1.2.22 / 211 = A9 组头连续化 + 过滤空态 + B16 诊断面扩类型；
  上一版 v1.2.20 / 209 = A9「只看当前工作区」开关（默认关）；
  上一版 v1.2.19 / 208 = ISSUE-095 重命名可见化 + ISSUE-094 冷启动导出修复（v1.2.18 / 207）；
  上一版 v1.2.17 / 206 = B4 中止不落兜底 + 批次 C 端到端（codemode/tool_search）；
  上一版 v1.2.16 / 205 = ISSUE-093 修复（文本模型附图提示 + 一键切视觉模型）+ 批次 B 取证；
  上一版 v1.2.15 / 204 = ISSUE-092 修复（切换会话即同步工作区）；
  上一版 v1.2.14 / 203 = 平板端全量交付闭环（三处「实底强调块」按稿整改（引擎栏徽标/工具卡徽标/模型键 + PiPoG 暗单色胶囊）+ A19 残余收口 + 功能面零成本回归）；
  上一版 v1.2.13 / 202 = ISSUE-090 收口 + A10 横屏补测；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。
  （**v1.3.8 交付时** pubspec.yaml:19 = `version: 1.3.8+248`；`app/lib/app_version.dart:11,14` = `v1.3.8` / `248`；[pipocket/releases/VERSIONS-v1.3.8.md](pipocket/releases/VERSIONS-v1.3.8.md)）
- **v1.4.0 / 249 构建候选（2026-10-20，历史；已被 v1.4.1 / 250 取代）**：pubspec/app_version = **`1.4.0+249`**（三处一致）；
  内嵌 **pi 1.3.0 / assetVersion 11**；产物 `pipocket-v1.4.0-arm64-release.apk` **75,269,154 B** / sha256 `cfd3bcd7…cda9f`；
  `dart analyze` 0 / 逻辑 **54/54**；后于 2026-10-20 09:58:49 装机平板（10:48 被 v1.4.1 覆盖）⇒ 仍是历史、不计入当前交付；记录
  [pipocket/releases/VERSIONS-v1.4.0.md](pipocket/releases/VERSIONS-v1.4.0.md)。~~工作树已升 v1.4.2，`pipocket` HEAD 仍 `edc2768`（未提交）~~ ⇒ 已更正（2026-10-28）：v1.4.0→v1.4.3 工作树**已补交**；v1.4.4 已提交，HEAD = **`94c8dcc`**。
- 内嵌引擎资产：**v1.4.2 / 251 = assetVersion 12 / pi 1.3.0**（`app/assets/engine/engine_manifest.json:1` =
  `{"assetVersion": 12, "piVersion": "1.3.0"}`；`pi.tgz` **14,712,812 B** / sha256 `8962943c…2b17`；
  平板 `files/pi-apk/.installed` = `assetVersion 12 / files 6291`；手机页面读数 = `assetVersion 12 / pi 1.3.0`（release 非 debuggable ⇒ marker 原文未直读））；
  历史：v1.3.8 = assetVersion 10 / pi 1.1.0（10 = 换代 pi 1.1.0 + 21 根包 / 113 闭包包重打包，v1.3.0；`_scratch/pi110-2026-10-11/closure.txt:2`；
  9 = 补 jiti + dist 运行期依赖闭包 17 包，修 ISSUE-098/099，v1.2.38；8 = 仅补 jiti 的过渡代；更早为 6 / 0.87.1）；
  v1.4.0 = assetVersion 11 / pi 1.3.0（历史，`pi.tgz` 12,136,487 B / sha256 `f2fd463a…cec9`）。
- 主题体系：22 套运行时可切换 = 令牌（D18）+ 背景特效 + **18 种组件签名**（D20，已真机验证 18/18）。
- 代码基线 = HEAD **`94c8dcc`**（2026-10-29：**v1.4.4 / 253 会话批量多选 + 前缀尾空格修复重建**）；
  上一基线 `48a59e8`（2026-10-28：v1.4.4 首批代码）；
  上一基线 `5dd0632`（2026-10-28：**补交 v1.4.0→v1.4.3** 交付工作树 + 文档漂移修正）；
  上一基线 `edc2768`（2026-10-12：v1.3.8 / 248 主题装饰图案 + 交互区安全遮罩）—— v1.4.x 曾长期「已构建交付但未提交」，已补齐；
  此前 `b665962`（v1.3.0/240 pi 1.0.4→1.1.0 + 新能力接入）、`7a82ad4`（v1.2.50/239 手机遥测条横排）、`d1924a2`（v1.2.49/238 模型选择固化）；
  历史（v1.2.36 之前）：`8ff2ff3`（2026-10-10：**v1.2.36 / 225** bento codeBg 按稿 + 压缩停止键）；
  此前 `4a49c02`（v1.2.35 收尾文档）、`dbb879c`（A13 色彩管线复核更正 + skeuo VU + v1.2.35/224）、`4453f7b`（A8 进度反馈最终版 + v1.2.33/222）、`531d766`（A13 补绘三套 + v1.2.31/220）、`f874849`（A8 SAF 导入 + v1.2.30/219）、`d66b1c4`（A7 语义全补 + v1.2.29/218）、`00abf38`（18 极光 + 04/15 徽标 + v1.2.25→28/217）、`014a9c1`（ISSUE-096/097 npm 修复 + v1.2.23/212、v1.2.24/213）；此前 `3eba5cd`（A9 余项 + B16 + v1.2.22/211）、`9f7880c`（A9 过滤开关 + v1.2.20/209）、`861a728`（ISSUE-094/095 + v1.2.18/207、v1.2.19/208）、`7618609`（B4 + 批次 C + v1.2.17/206）、`93f3db9`（ISSUE-093 + v1.2.16/205）、`2d1dc6a`（ISSUE-092 切换会话同步工作区 + v1.2.15/204）、`52368e5`（平板端全量交付闭环 + v1.2.14/203）、`c3b76e2`（ISSUE-090 收口 + A10 横屏补测）、`33ddb3e`（会话统计状态条 + 面板）、`675c859`（ISSUE-089 脱敏漏口）、`64138d3`（B15 诊断开关）、`c439849`（ISSUE-088 重复气泡）、`1c43d82`（ISSUE-087 工具卡失败态徽标）、`309a4a8`（A5 会话类 RPC 成功位）、`a2d2a26`（F6 选型+安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、`dbee316`（F3 `/import`+`/tree`）、
  `50ee57b`（合并单 App + F1 工具开关）、`8b06297`（v1.1.75 手机线首轮 P-1）、
  `83b8f3b`（v1.1.74 收尾轮）、`0e3ef273`（v1.1.16）、`21d99843`（v1.1.15）、`e006aa44`（v1.1.13）、`7d8b787`（v1.1.12 引擎 1.0.4 + MCP UI）、
  `375fee63`（v1.1.11 主题+字体）。**v1.3.0/240 构建于 `b665962` 的工作区同一份 `app/lib`**（构建先行、提交紧随）；
  旧交付见 [CHANGELOG.md](CHANGELOG.md) 代码基线节。
> 已更正（2026-10-11，**历史时点；现行见上方 2026-10-20 更正**）：原「当前交付 = **v1.2.36 / 225**（phase-148）」→ 现「**v1.3.0 / 240**」；代码基线原「`8ff2ff3`」→ 现「**`b665962`**」；内嵌资产原「assetVersion 9 / pi 1.0.4」→ 现「**assetVersion 10 / pi 1.1.0**」；测试基线原「46/46」→ 现「**50/50**」。（`pipocket/app/assets/engine/engine_manifest.json:1`；`pipocket/app/pubspec.yaml:19`；[CHANGELOG.md](CHANGELOG.md):15-29；`pipocket/releases/VERSIONS-v1.3.0.md:14`；`pipocket` HEAD `b665962`）
> 已更正（2026-10-20）：原「当前交付 v1.3.0 / 240、代码基线 `b665962`、pubspec `1.3.0+240`」→ 现「**v1.3.8 / 248、HEAD `edc2768`、pubspec `1.3.8+248`**」（依据 `pipocket/app/pubspec.yaml:19`、`pipocket/app/lib/app_version.dart:11,14`、`pipocket` HEAD `edc2768`；引擎资产仍 assetVersion 10 / pi 1.1.0）。
> 已更正（2026-10-20 二次，**历史时点；当日 11:21 起手机已装 v1.4.1 / 250；现行见 §1：平板 v1.4.2 / 251、手机 v1.4.1 / 250**）：原「当前交付 v1.3.8 / 248、引擎 assetVersion 10 / pi 1.1.0」→ 现「**正式候选 v1.4.1 / 250、assetVersion 12 / pi 1.3.0**；当时当前交付仍 v1.3.8 / 248、手机在装」（依据 `pipocket/app/pubspec.yaml:19` = `version: 1.4.1+250`；`pipocket/app/assets/engine/engine_manifest.json:1` = `{"assetVersion": 12, "piVersion": "1.3.0"}`；[CHANGELOG.md](CHANGELOG.md) 2026-10-20 条）。
> 已更正（2026-10-10 续）：上一行的「现 v1.2.14 / 203 / `52368e5`」→ 现「**v1.2.36 / 225 / `8ff2ff3`**」（**历史**；v1.2.15→v1.2.36 逐版见 [CHANGELOG.md](CHANGELOG.md) 版本总表）。
> 已更正（2026-10-10）：原「当前交付 v1.1.16 / 128」→「v1.1.75 / 187」→「v1.2.0 / 189」→「v1.2.1 / 190」→「v1.2.2 / 191」→「v1.2.4 / 193」→「v1.2.5 / 194」→「v1.2.6 / 195」→「v1.2.7 / 196」→「v1.2.8 / 197」→「v1.2.9 / 198」→「v1.2.10 / 199」→「v1.2.11 / 200」→「v1.2.12 / 201」→「v1.2.13 / 202」→「**v1.2.14 / 203**」（历史链，止于该行）；代码基线「`1c43d82`」→「`c439849`」→「`64138d3`」→「`675c859`」→「`33ddb3e`」→「`c3b76e2`」→「**`52368e5`**」（历史链，止于该行）。

> 已更正（2026-10-09）：原「v2 双风格双 App（两个独立包、数据各自独立）」→ 现「**单 App 双风格**（合并，见 D22）」；
> 更早的「单包名 `com.pipocket.pipocket` + versionName 1.0.0」为 v1 时代事实。（README.md:8-9；`DECISIONS.md` D22）

## 2. 架构总览（B1 纯本机）

- App 与内嵌引擎之间**不是 WS/REST 桥，也没有监听端口**：Flutter 侧 `Process.start` 拉起 `libnode.so`
  执行 `pi cli.js … --mode rpc`，**命令写子进程 stdin、事件读子进程 stdout，按行 JSONL 收发**。
  （engine_service.dart:289-291,321,601,617；archify-facts.md:10-12）
- `pipocket/README.md:59-72` 架构图里的 `UI <-- WS/REST 127.0.0.1 --> BR` 是 **v1「遥控电脑」架构的遗留**
  ——引用该图必须标注，不得照抄。
- 两条执行通道**刻意分开**（混用会污染帧解析）：① 常驻 `--mode rpc`（JSONL 帧，走 stdin/stdout）
  ② 一次性 CLI（`runCli`/`piVersion`，纯文本、跑完即退）。（engine_service.dart:657,767）

```mermaid
flowchart LR
    subgraph APK["PiPocket 单 App（22 套主题运行时可切换：21 PiPoC 默认 / 22 PiPoG）"]
        UI["Flutter UI（Dart）"]
        ES["EngineService<br/>Process.start + 逐行 JSONL"]
        NODE["libnode.so（ARM64 Node 26.4.0）"]
        PI["pi cli.js --mode rpc（子进程）"]
        KEY["凭证：auth.json + models.json（App 私有目录）"]
        ES -->|"stdin 写命令"| NODE --> PI
        PI -->|"stdout 读事件（逐行 JSONL）"| ES
        ES <--> UI
        KEY -.-> PI
    end
    PI -->|API Key| LLM["供应商 API"]
```

- `PI_CODING_AGENT_DIR` 指向 App 私有目录，配置/会话/凭证全在沙盒里。（README.md:74）
- 8 个内置工具中的 bash 由 App 内置 shell 提供。（ISSUE-021；README.md:75）
- 远程桥接（二维码/配对）**已移除**，降级为可选迭代；决策见 PRD §9。（README.md:76；PRD.md:207-230）
- 历史沿革：v1「App ↔ 电脑桥接 ↔ pi」已作废，PRD §1 保留作决策溯源。（PRD.md:19-20）

## 3. 组件边界（改代码前先认这些）

- `EngineService`（engine_service.dart）：引擎进程生命周期（启动/停止/崩溃检测）+ JSONL 帧拆装 +
  RPC 关联 + `cwdOverride`。**别绕过它自己 `Process.start`**。
- `SessionManager`（session_manager.dart）：会话列表/切换/新建/重命名/删除/导出/分叉/克隆 +
  `enterWorkspace()`。**别把 cwd 写死成 `support.path`**。
- `SettingsManager`（settings_manager.dart）：`settings.json`/`auth.json`/`models.json`/`engine_args.json`
  /**`mcp.json`（MCP 暴露配置面，ISSUE-082/D23）** 统一读写 + RPC `set_*`。**配置写入必须走它**。
- `WorkspaceManager`（workspace_manager.dart）：工作区持久化 + 路径计算 + 权限桥；
  **刻意不 import EngineService 以免循环依赖**；不直接管进程。（ISSUE-029）
- `EngineForegroundService`（.kt）：前台 Service 保活（specialUse），引擎启动成功后经 MethodChannel 拉起。
- `providers.dart`：供应商目录（**新增供应商只改这里**）；`provider_card.dart`：凭证录入 UI。
- `local_commands.dart`：聊天框本地命令 `/cd /pwd /ws /import /tree /help`（`/` 开头**永不发给模型**，命中 pi 扩展/提示/技能命令表时例外）；
  回显不许塞进 `_msgs`。`/import` 落位与会话树纯函数在 `session_files.dart`（ISSUE-083）。
- `engine_setup.dart`：引擎资产落盘（pi / npm / so）、`nativeLibraryDir`、pihome 路径。（app/README.md:11）
- `resource_catalog.dart` + `ui/resources_page.dart`（ISSUE-084）：设置页资源页的纯函数与页面（**只读**；清单取 pi `get_commands`）。

**工作区链路不可漂移**：`WorkspaceManager` → `EngineService.cwdOverride` → `SessionManager.enterWorkspace()`；
GUI 按钮与 `/cd` **必须共用同一个 `enter(path)`**，否则漂移成「按钮能进、命令进不去」。（ISSUE-029）

## 4. 目录与文档体系

```text
F:\workspace\pi-mobile\        ← 工作区根：**本身是 git 仓库**（只跟踪十文档 + archive/ + docs/ + 审计链；pipocket/ 已排除）
├── 十文档（★权威）：AGENTS.md PROJECT.md MEMORY.md CHANGELOG.md TODO.md
│   DECISIONS.md LESSONS.md TROUBLESHOOTING.md FAILURES.md RESEARCH.md
├── archive/                   ← 归档区：B1 历史文档 + B2 一次性遗留物；README.md 有来源→去向映射
├── docs/architecture/         ← 架构图产物（原 archify-out/，2 HTML + 2 JSON，≈1.6MB）
├── .tools/qoder-credits/      ← 第三方工具数据（原 .qoder-credits/，17 文件，≈2.2MB）
├── _scratch/                  ← 一次性证据区（**21 文件 / 1.28 GiB**：9 个归档包 + PARTITION-MAP.md +
│                                 审计链；打包前为 30,029 文件 / 2.07 GiB）；只增不删；寻址见 `_scratch/PARTITION-MAP.md`
├── .workbuddy/memory/         ← WorkBuddy 工具记忆（已降级为历史副本）
├── .pi/pi-agent-ide/          ← pi-agent-ide 工具配置（4 个 JSON）
├── .zcodeignore               ← ZCode 搜索忽略规则（工具配置，原地）
└── pipocket/                  ← 代码仓库（独立 git 仓库，≈6.9GB；git 根在 pipocket/ 下）
                                 **被根仓库 `.gitignore` 排除**，根仓库不纳入它
    ├── app/ docs/ issues/ ondevice-android/ releases/
```

- **结构原则**：`standards.txt` 只规定十文档布局，不规定代码/证据/工具目录；本结构把它的
  「**按未来怎么被使用来分类**」原则推广到文件系统——权威文档／历史／项目级产物／第三方工具／
  一次性证据／代码各自成区。
- **git 边界（两层）**：① 工作区根**是** git 仓库（2026-10-06 建立，用户拍板 **D5=B**）——跟踪十文档 +
  `archive/` + `docs/` + `_scratch/` 小文本；**排除** `pipocket/`、`_scratch/archives/*.zip`（1.28 GiB）、
  `.tools/`、`.workbuddy/`、`.pi/`。② `pipocket/` 是**独立** git 仓库，根仓库不纳入它 ⇒ **`pipocket/` 仍零改动**。
- **三层文档权威**：根十文档（权威）→ `pipocket/docs/`（过程明细）→ `archive/`（历史，不再维护）；
  冲突时以根十文档为准。
- **`_scratch/` 是证据不是文档**：只增不删；结论必须外迁到十文档。
- **归档映射表在 [archive/README.md](archive/README.md)**，本文件不重复维护。
- 已办（批次 B2，用户拍板「移入 archive/，不删」）：`ui-out.txt` → `archive/ui-out-2026-09-20.txt`（6,578 B）；
  孤儿 `node_modules/` → `archive/node_modules-orphan-2026-10-06/`（62 B）；`archify-out/` → `docs/architecture/`；
  `.qoder-credits/` → `.tools/qoder-credits/`。旧位置 `Test-Path` 全部 False。（archive/README.md A5/A6）

> 已更正：原「`.workbuddy\memory\项目记忆.md` 是同内容副本」→ 现「该文件不存在；该目录实为 MEMORY.md +
> 2026-09-20/21 两份日志，共 3 个文件」。（glob 实测）

## 5. 技术栈

- UI：Flutter / Dart；v2 四档自适应断点；**v3（2026-10-08）22 套主题运行时可切换**（规格表
  `pipocket/app/lib/ui/theme_specs.dart`，官方 PiPoC/PiPoG 双亮度 + 20 套设计风格固定亮度）；
  v2 的 4 套 token 由 22 套规格投影取代。（progress.md:1070-1074；根 CHANGELOG 2026-10-08）
- 静态分析：SDK 自带 `dart.exe analyze`（不需要 git）；**零问题**是提交门槛。
- 引擎：内嵌 ARM64 **Node 26.4.0**（`libnode.so`）+ **pi 1.1.0**（RPC 模式）。（engine_manifest.json:1；**历史**：pi 1.0.4 为 v1.1.12~v1.2.50 期间口径）
- 引擎资产：`pi.tgz`（14,712,812 B / sha256 `8962943c…2b17`）+ `npm.tgz`（内置 npm 11.19.0，**本轮未动**）+ 内置 bash（`libbash.so`）；**assetVersion 12 / pi 1.3.0**
  （12 = v1.4.1 补 docs 闭包；11 = v1.4.0 换代 pi 1.3.0；10 = v1.3.0 换代 pi 1.1.0 重打包；**历史**：8 起 `pi-apk/` 内含 `node_modules/jiti@2.7.0`；9 起补齐 dist 运行期依赖闭包 ⇒ 第三方扩展与其子代理/CLI 路径可加载，见 ISSUE-098/099）。（engine_manifest.json:1；`pipocket/releases/VERSIONS-v1.4.1.md` §1）
- 供应商：38 家 API Key 类（`providers.dart`）；不支持 OAuth 订阅类（需浏览器登录）。（README.md:80-89）
- 构建：Flutter + Gradle；**必须先钉 `JAVA_HOME=…jdk-22`**；**合并后单包构建、不再带 `--flavor`**（D22）。
- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **56/56**）+ `tools/check-engine-libs.dart`。（2026-10-28 v1.4.4 闸门实跑：`逻辑测试：56/56 全部通过`，脚本按 `app/test/logic/*_test.dart` 逐文件计数；实测目录 = **56 个** `*_test.dart`；历史基线 55/55（v1.4.3）→ 54/54（v1.4.1）→ 53/53（v1.3.8）→ 52/52 → 50/50 → 46/46 → 45/45 → 40/40 → 37/37 → 36/36 → 35/35 → 34/34 → 24/24）
  > 已更正（2026-10-28 v1.4.4）：原「基线 **55/55**、实测目录 = **55 个**」→ 现「**56/56** / **56 个**」（新增 `session_selection_test`；依据 `pipocket/tools/run-logic-tests.ps1` 实跑输出；`pipocket/releases/VERSIONS-v1.4.4.md` §3.1）。
  > 已更正（2026-10-12 v1.3.8）：原「基线 **52/52**、本次实测目录 = **52 个**」→「**53/53** / **53 个**」（依据 `_scratch/v138-2026-10-12/` 实跑输出；新增文件 `app/test/logic/theme_motif_test.dart`，75 断言）。
  > 已更正（2026-10-11 v1.3.1）：原「基线 **50/50**、本次实测目录 = **50 个**」→ 现「**52/52** / **52 个**」（依据 `_scratch/tool-delta-4b-2026-10-11/run-logic-tests.txt`）。

- **assetVersion 演进链（勿混用）**：2（phase-31）→ 3（phase-44）→ 4（phase-56 升 pi 当时）→
  5（phase-61~85）→ 6（phase-86 内置 npm）→ 7（phase-88 引擎 1.0.4）→ 8（v1.2.37 补 jiti）→ 9（v1.2.38 补 dist 依赖闭包）→ 10（v1.3.0 换代 pi 1.1.0）→ 11（v1.4.0 换代 pi 1.3.0）→ **12（v1.4.1 补 docs 闭包，当前）**。（[CHANGELOG.md](CHANGELOG.md) 2026-10-20 条；engine_manifest.json:1；`pipocket/releases/VERSIONS-v1.4.1.md` §1）

> 已更正（2026-10-09；**已被后续更正取代 —— 7 亦非当前值，当前 = 12（2026-10-20）**）：原「`acceptance.md:35` 记『当前资产 = 5』→ 现『**6**』」→ 曾「**7**」（6 = phase-86~87 内置 npm 期，5 = phase-61~85 期；依据 `engine_manifest.json:1`）。
> 已更正（2026-10-09）：`app/README.md:40` 记「产物约 67MB」→ 现「**72.2MB / 68.9MiB**」（当前单包 `pipocket-v1.2.1` **72,229,526 B**；v1.2.0 曾为 72,216,786 B），67MB 是 v1.1.8 口径。
> 已更正：`PRD.md:25` 注记 `minSdk 26` → 现「**minSdk 24**」。（acceptance.md:99 aapt2 校验）

## 6. 真机设备

- 平板 **Xiaomi Pad 7S Pro** / `25053RP5CC`（Android 16 / HyperOS），serial `02888C1205441540`；
  2136×3200 @400dpi ⇒ 竖 854×1280dp（`tablet`）/ 横 1280×854dp（`wide`，四栏）。（acceptance.md:3；progress.md:1850）
- 手机 **OPPO `PMA110`**（Android 16 / ColorOS 16），serial `3B1647011PA00000`；
  1440×3168 @640dpi ⇒ **360×792dp**（窄屏，底部导航）。（acceptance.md:4；progress.md:1563）
- **两台同接时所有 adb/flutter 命令必须带 `-s` / `-d`**。（MEMORY.md:20）
- 交付装机（2026-10-28 实测）：**平板 = v1.4.4/253 release；手机 = v1.4.3/252 release**。
  **平板** `02888C1205441540`（`2026-10-29 00:09:58`；`firstInstallTime=2026-09-26 12:41:19` 未变；回拉 `base.apk` sha256 `60c6f7c4…7eca2c`；
  rail 显示 v1.4.4；批量多选四项操作真机 PASS）（`VERSIONS-v1.4.4.md` §3.2；`_scratch/batch-select-2026-10-28/`）；
  **手机** `3B1647011PA00000`（仍 v1.4.3/252：`03:02:34`；`firstInstallTime=2026-09-26 14:27:43` 未变；`POST_NOTIFICATIONS=granted`，
  通知可见；force-stop 后无 ServiceRecord、重开自动恢复 FGS；首启「旧工作区」黄条仍在，未替用户清除）
  （`VERSIONS-v1.4.3.md` §3.2；`_scratch/saf-2026-10-20/130–137-*`）；
  **平板上一版** v1.4.3/252（`2026-10-21 03:42:21`；回拉 `base.apk` sha256 `0afc…d6da97`；通知可见）
  （`VERSIONS-v1.4.3.md` §3.3；`140–141-tablet-*`）；
  上一轮平板 = v1.4.1/250 debug（`11:06:46` 同签名覆盖装）（`pipocket/releases/VERSIONS-v1.4.1.md` §3）；
  （历史：v1.3.8/248 ← v1.3.7/247 ← v1.3.6/246 ← v1.3.2/242；v1.4.1 前引擎 assetVersion 10 / pi 1.1.0）（`pipocket/releases/VERSIONS-v1.3.8.md` §4）；
  更早：平板 v1.3.6/246（2026-10-12 时点）；手机 v1.2.50/239（assetVersion 7 / pi 1.0.4 = 历史）。
  平板上的 **`com.pipocket.pipog` 仍是历史独立包 v1.1.59/171**（合并后不再交付，是否卸载由用户决定）。
  （v1.3.0 取证：`pipocket/releases/VERSIONS-v1.3.0.md` §1/§4 + `_scratch/pi110-2026-10-11/`；v1.2.50 取证：`pipocket/releases/VERSIONS-v1.2.50.md` §1；
  上一版平板装机 v1.2.13/202 的取证见 `_scratch/a10-landscape-2026-10-10/`）

> 已更正：原「OPPO PMA110 未装 pipocket、不是本项目目标机」→ 现「**已是第二真机目标**」（phase-36 起移植，之后双机复验）。（acceptance.md:4）

## 7. 文档职责表（standards.txt 逐字对齐）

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

- 逐字对齐原文 `:312-323`。**踩坑生命周期**：一次性 → [CHANGELOG.md](CHANGELOG.md)；可复现 →
  [TROUBLESHOOTING.md](TROUBLESHOOTING.md) → [LESSONS.md](LESSONS.md) → 会再发生则升级 [AGENTS.md](AGENTS.md)。（原文 `:215-248`）
- 设计规格有两代（非重复文档）：v1 = `pipocket/docs/ui-spec.md`（已被取代，留作历史）；v2 = `pipocket/pipocket-ui-redesign/`（2026-09-26 起现行）。（ui-spec.md:3-5；README.md:107）

## 规范依据（standards.txt）

对应职责表 `PROJECT.md = 项目是什么 / 每次进入项目` 一行（原文 `:315`），并落实原文开头的目录结构建议
（原文 `:5-14`）。引用规范原文一律用归档路径 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
