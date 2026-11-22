# PROJECT.md

> **本文件 = 项目是什么**：进入项目先读这一份，再按需读 [AGENTS.md](AGENTS.md)（规则层）。
> 分工：长期稳定知识 → [MEMORY.md](MEMORY.md)；为什么这么设计 → [DECISIONS.md](DECISIONS.md)；
> 下一步做什么 → [TODO.md](TODO.md)；做过哪些修改 → [CHANGELOG.md](CHANGELOG.md)。
> 规范原文（standards.txt）已归档为 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)；
> 工作区根**不再**保留同名文件（T1 A-17）。

---

## 1. 一句话定位

PiPocket = **安卓平板/手机上的 pi coding agent 图形客户端**，**B1 纯本机**：ARM64 Node 26.4.0 与
pi 0.87.1 **内嵌在 APK 里**，不需要电脑、不需要 Termux、不依赖任何远程服务
（来源：`pipocket/README.md:3-5`、`:21`）。

- **非官方客户端**：基于 MIT 开源项目 pi（`@earendil-works/pi-coding-agent`）构建，不使用官方 logo
  （来源：`pipocket/README.md:14`、`:146`）。
- **API Key 只存本 App 私有目录**，永不外传、界面永不回显（来源：`pipocket/README.md:15`）。
- **v2 双风格双 App**（2026-09-26 起）：**PiPoC**（`com.pipocket.pipoc`，暖白，默认先行）与
  **PiPoG**（`com.pipocket.pipog`，深色），可同时安装、**数据各自独立**（会话/凭证/工作区不互通）
  （来源：`pipocket/README.md:7-12`、`pipocket/docs/acceptance.md:92`）。
- **当前交付 = v1.1.10 / 122**（phase-86，2026-09-29），minSdk 24 / targetSdk 36
  （来源：`pipocket/app/pubspec.yaml:19`、`pipocket/docs/acceptance.md:99`）。
- **代码基线 = HEAD `00c1932`**（phase-86 交付提交 `6718864` 之后另有 4 个提交：
  `5aa077a` / `9539fde` / `e3466d5` / `00c1932`）⇒ **HEAD 与交付产物存在已知差异**
  （v1.1.10 构建于 `9539fde` 之前，`9539fde` 含 `app/lib/engine_setup.dart` 改动）
  ——详见 [CHANGELOG.md](CHANGELOG.md)「代码基线」节、[FAILURES.md](FAILURES.md) F-020、
  [TODO.md](TODO.md) B9（来源：本次 `git -C pipocket rev-parse HEAD` 与
  `git log --oneline 6718864..HEAD` 实测；T1 A-27）。

> 已更正（2026-10-06）：v1 时代的**单包名** `com.pipocket.pipocket` 与 `versionName 1.0.0` **已作废**；
> 现为双 flavor 双包名 `com.pipocket.pipoc` / `com.pipocket.pipog`，当前版本 v1.1.10 (122)。
> （依据：T1 A-03；`pipocket/README.md:8-9`、`pipocket/app/pubspec.yaml:19`）

## 2. 架构总览（B1 纯本机）

> ⚠️ **口径警示（T1 A-07，最高价值一条）**：App 与内嵌引擎之间**不是 WS/REST 桥，也没有监听端口**。
> 真实实现是 Flutter 侧 `Process.start` 直接拉起 `libnode.so` 执行 `pi cli.js … --mode rpc`，
> **命令写子进程 stdin、事件读子进程 stdout，按行 JSONL 收发**
> （来源：`_scratch/archify-facts.md:10-12`；代码位置经本次**独立复核**：
> `pipocket/app/lib/engine_service.dart:289-291`（`Process.start` + args `['--mode','rpc']`）、
> `:321`（`_proc!.stdout` 逐行读取）、`:601`/`:617`（命令写 `stdin`）、`:1`（类注释「在 App 内常驻一个
> `pi --mode rpc` 子进程」）；**一次性 CLI 通道在 `:767`（另一处 `Process.start`）**）。
> `pipocket/README.md:59-72` 架构图里的 `UI <-- WS/REST 127.0.0.1 --> BR` 是 **v1「遥控电脑」架构的遗留**
> ——引用该图时必须标注，**不得照抄**。

```mermaid
flowchart LR
    subgraph APK["PiPocket 双风格 APK（PiPoC / PiPoG）"]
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

- `PI_CODING_AGENT_DIR` 指向 App 私有目录，配置/会话/凭证全在沙盒里（来源：`pipocket/README.md:74`）。
- 8 个内置工具中的 bash 由 App 内置 shell 提供（ISSUE-021，来源：`pipocket/README.md:75`）。
- 远程桥接（二维码/配对）**已移除**，降级为可选迭代；架构决策见 `pipocket/docs/PRD.md` §9
  （来源：`pipocket/README.md:76`、`pipocket/docs/PRD.md:207-230`）。
- 历史沿革：v1「App ↔ 电脑桥接 ↔ pi」已作废，PRD §1 保留作决策溯源
  （来源：`pipocket/docs/PRD.md:19-20`）。
- **两条执行通道刻意分开**（混用会污染帧解析）：① 常驻 `--mode rpc`（JSONL 帧，走 stdin/stdout）
  ② 一次性 CLI（`runCli` / `piVersion`，纯文本、跑完即退）
  （来源：`.workbuddy/memory/MEMORY.md:36-37`；代码位置 `pipocket/app/lib/engine_service.dart:657`
  注释「与上面的 RPC 通道**刻意分开**」、`:767` 一次性 CLI 的 `Process.start`；[AGENTS.md](AGENTS.md) §5.1）。

## 3. 组件边界（改代码前先认这张表）

| 组件 | 文件 | 职责（边界） | 不许做什么 |
|---|---|---|---|
| `EngineService` | `pipocket/app/lib/engine_service.dart` | 引擎进程生命周期（启动/停止/崩溃检测）+ JSONL 帧拆装 + RPC 关联 + `cwdOverride` | 别绕过它自己 `Process.start`（来源：[AGENTS.md](AGENTS.md) §5.1） |
| `SessionManager` | `pipocket/app/lib/session_manager.dart` | 会话列表/切换/新建/重命名/删除/导出/分叉/克隆 + `enterWorkspace()` | 别把 cwd 写死成 `support.path`（来源：`.workbuddy/memory/MEMORY.md:32`、`:38-41`；`pipocket/app/README.md:12`） |
| `SettingsManager` | `pipocket/app/lib/settings_manager.dart` | `settings.json` / `auth.json` / `models.json` / `engine_args.json` 统一读写 + RPC `set_*` | 配置写入不许绕过它（来源：`.workbuddy/memory/MEMORY.md:33`） |
| `WorkspaceManager` | `pipocket/app/lib/workspace_manager.dart` | 工作区持久化 + 路径计算 + 权限桥；**刻意不 import EngineService 以免循环依赖** | 不直接管进程（来源：`.workbuddy/memory/MEMORY.md:38-41`，ISSUE-029） |
| `EngineForegroundService` | `pipocket/app/android/…/EngineForegroundService.kt` | 前台 Service 保活（specialUse），引擎启动成功后经 MethodChannel 拉起 | 不负责引擎逻辑（来源：`.workbuddy/memory/MEMORY.md:35`） |
| `providers.dart` / `provider_card.dart` | `pipocket/app/lib/providers.dart` | 供应商目录（**新增供应商只改这里**）/ 凭证录入 UI | —（来源：`.workbuddy/memory/MEMORY.md:34`） |
| `local_commands.dart` | `pipocket/app/lib/local_commands.dart` | 聊天框本地命令 `/cd /pwd /ws /help`（`/` 开头**永不发给模型**） | 回显不许塞进 `_msgs`（来源：`.workbuddy/memory/MEMORY.md:42-45`） |
| `engine_setup.dart` | `pipocket/app/lib/engine_setup.dart` | 引擎资产落盘（pi / npm / so）、`nativeLibraryDir`、pihome 路径 | —（来源：`pipocket/app/README.md:11`） |

**工作区链路（不可漂移）**：`WorkspaceManager`（持久化 + 路径 + 权限桥）→ `EngineService.cwdOverride`
→ `SessionManager.enterWorkspace()`；GUI 按钮与 `/cd` **必须共用同一个 `enter(path)`**，否则会漂移成
「按钮能进、命令进不去」（来源：`.workbuddy/memory/MEMORY.md:38-41`；ISSUE-029）。

## 4. 目录与文档体系

```text
F:\workspace\pi-mobile\                 ← 工作区根（⚠️ 本身不是 git 仓库）= standards.txt 的 PROJECT/
├── AGENTS.md PROJECT.md MEMORY.md CHANGELOG.md TODO.md
├── DECISIONS.md LESSONS.md TROUBLESHOOTING.md FAILURES.md RESEARCH.md
│                                       ← 十文档（★权威，standards.txt 规定；见 §7 职责表）
├── archive/                            ← 归档区：B1 历史文档 + B2 一次性遗留物；README.md 有「来源 → 去向」映射
├── docs/                               ← 项目级文档与产物（**非** standards 规范文档）
│   └── architecture/                   ← 架构图产物（原 `archify-out/`，2 HTML + 2 JSON，≈1.6MB）
├── .tools/                             ← 第三方工具数据（非项目资产）
│   └── qoder-credits/                  ← 原 `.qoder-credits/`（17 文件，≈2.2MB）
├── _scratch/                           ← 一次性证据区（30,029 文件 / ≈2.1GB）；只增不删；README.md 是目录地图
├── .workbuddy/memory/                  ← WorkBuddy 工具记忆；已降级为历史副本（banner 指向根 MEMORY.md）
├── .pi/pi-agent-ide/                   ← pi-agent-ide 工具配置（4 个 JSON）
├── .zcodeignore                        ← ZCode 工作区搜索忽略规则（语法同 .gitignore；工具配置，原地）
└── pipocket/                           ← 代码仓库（独立 git 仓库，≈6.9GB）；git 根在 pipocket/ 下
    ├── app/                            ← Flutter 应用（UI + 引擎服务 + 内嵌资产）
    ├── docs/                           ← PRD / ui-spec / 安装 / 验收 / 进度 / RPC 实测（过程明细）
    ├── issues/                         ← 本地 issue 列表与依赖（非 GitHub）
    ├── ondevice-android/               ← 设备端安卓开发资产（模板/脚本/skill）
    └── releases/                       ← 签名 release APK（keystore 与 APK 均 gitignore）
```

（来源：`pipocket/README.md:91-110`、Lead 2026-10-06 实测目录清单与移动实测、T1 A-09、T1 A-12；
2026-10-06 结构整理批次 B2 见 [archive/README.md](archive/README.md)）

> **结构原则（standards.txt 的推广）**：`standards.txt` **只规定十文档布局，不规定代码/证据/工具目录**；
> 本结构是把它的「**按未来怎么被使用来分类**」原则推广到文件系统——
> 权威文档（根）／历史（`archive/`）／项目级产物（`docs/`）／第三方工具（`.tools/`）／
> 一次性证据（`_scratch/`）／代码（`pipocket/`）各自成区，**分类依据是「以后怎么被利用」，不是文件类型**。

> 已更正（2026-10-06）：原记录「`.workbuddy\memory\项目记忆.md` 是同内容副本，可忽略/删除」
> → 现「**该文件不存在**；该目录实为 `MEMORY.md`（长期记忆，已降级为历史副本）
> + `2026-09-20.md` / `2026-09-21.md`（两份当日日志），共 3 个文件」
> （依据：T1 S3；`archive/项目记忆-2026-09-20_2026-09-29.md:111-112` 为旧记；本次
> `.workbuddy/**/*.md` glob 实测 3 命中）。

**三条体系纪律**：

1. **git 边界**：工作区根**不是** git 仓库；只有 `pipocket/` 是
   （`git -C pipocket rev-parse --show-toplevel` → `F:/workspace/pi-mobile/pipocket`）。
   根目录十文档**不受版本控制**——这是刻意的（用户拍板「`pipocket/` 零改动」）
   （来源：Lead 2026-10-06 实测；`项目记忆.md:9`）。
2. **三层文档权威**：根十文档（**权威**）→ `pipocket/docs/`（代码仓库内过程明细）→
   `archive/`（历史，不再维护）。**冲突时以根十文档为准**
   （来源：[AGENTS.md](AGENTS.md) §5.5；`archive/README.md`）。
3. **`_scratch/` 是证据不是文档**：只增不删；结论必须外迁到十文档，不能在 `_scratch/` 里留结论
   （来源：[AGENTS.md](AGENTS.md) §5.6、`_scratch/README.md`）。

> **已办（2026-10-06，结构整理批次 B2）**：孤儿 `node_modules/` 与无归属遗留输出 `ui-out.txt`
> 已按用户拍板「**移入 `archive/`，不删**」归位——
> `ui-out.txt` → `archive/ui-out-2026-09-20.txt`（6,578 B，守恒，映射 A5）；
> `node_modules/` → `archive/node_modules-orphan-2026-10-06/`（1 文件 / 62 B，守恒，映射 A6）。
> 同批归位：`archify-out/` → `docs/architecture/`（4 文件 / 1,648,523 B）、
> `.qoder-credits/` → `.tools/qoder-credits/`（17 文件 / 2,307,592 B）；旧位置 `Test-Path` 全部 False。
> 完整映射见 [archive/README.md](archive/README.md)（来源：Lead 2026-10-06 移动实测，字节/文件数守恒；
> 原登记依据 T1 A-12）。

**归档映射表在 [archive/README.md](archive/README.md)**（含「来源 → 去向」与「反向权威声明作废表」），
本文件**不重复维护**同一份映射（避免双源漂移）。

## 5. 技术栈

| 层 | 内容 | 来源 |
|---|---|---|
| UI | Flutter / Dart；v2 起自绘 token 主题四套（warmLight/warmDark/coolDark/coolLight）+ 四档自适应断点 | `pipocket/README.md:16`、`pipocket/docs/progress.md:1070-1074` |
| 静态分析 | SDK 自带 `dart.exe analyze`（不需要 git）；**零问题**是提交门槛 | `.workbuddy/memory/MEMORY.md:78`；[AGENTS.md](AGENTS.md) §5.2 |
| 引擎 | 内嵌 ARM64 **Node 26.4.0**（`libnode.so`）+ **pi 0.87.1**（RPC 模式） | `pipocket/README.md:21` |
| 引擎资产 | `app/assets/engine/pi.tgz` + `npm.tgz`（内置 npm 11.19.0）+ 内置 bash（`libbash.so`）；**assetVersion 6** | `pipocket/docs/progress.md:2323`、`pipocket/README.md:22` |
| **执行通道 ①** | 常驻 `--mode rpc`（JSONL 帧），由 `EngineService` 独占管理 | `.workbuddy/memory/MEMORY.md:36-37` |
| **执行通道 ②** | 一次性 CLI（`runCli` / `piVersion`，纯文本、跑完即退） | `.workbuddy/memory/MEMORY.md:36-37` |
| 供应商 | 38 家 API Key 类（`providers.dart`）；不支持 OAuth 订阅类（需浏览器登录） | `pipocket/README.md:80-89` |
| 构建 | Flutter + Gradle；**必须先钉 `JAVA_HOME=C:\Program Files\Java\jdk-22`**，双 flavor `--flavor pipoc\|pipog` | `pipocket/README.md:114-124` |
| 测试 | `pipocket/tools/run-logic-tests.ps1`（纯 dart 逻辑测试，当前基线 **24/24**）+ `tools/check-engine-libs.dart` | `pipocket/docs/acceptance.md:99`、`:70` |

> **assetVersion 演进链（勿混用，T1 A-05 / A-23）**：2（phase-31 引入）→ 3（phase-44）→ **4（phase-56 升 pi 当时）**
> → 5（phase-61~85）→ **6（phase-86 当前，npm 资产入库时 5→6）**
> （来源：`pipocket/docs/progress.md:66`、`:98`、`:25`、`:647`、`:2259`；`pipocket/app/assets/engine/engine_manifest.json:1`
> = `{"assetVersion": 6, "piVersion": "0.87.1"}`）。
>
> 已更正（2026-10-06）：`pipocket/docs/acceptance.md:35` 记「当前资产 = **5**（pi 0.87.1）」——**该行过时**，
> 同文件 `:101` 已写「assetVersion 5→6」⇒ **文件内自相矛盾，实际为 6**（依据：T1 A-23；
> `pipocket/app/assets/engine/engine_manifest.json:1`、`pipocket/issues/ISSUE-078.md:30`）。

> 已更正（2026-10-06）：`pipocket/app/README.md:40` 记「产物约 67MB」是 **v1.1.8 及以前**的口径；
> 当前 v1.1.10 实测 **73,747,214 B ≈ 70.3MiB / 73.7MB**（pipog 73,735,398 B）
> （依据：T1 A-06；`pipocket/README.md:39-40`、`pipocket/docs/acceptance.md:99`）。
>
> 已更正（2026-10-06）：`pipocket/docs/PRD.md:25` 架构图注记写 `minSdk 26` → **实际 minSdk 24**
> （依据：T1 A-21；`pipocket/docs/acceptance.md:99` 的 `aapt2` 校验：minSdk 24 / targetSdk 36）。

## 6. 真机设备

| 设备 | 型号 / 代号 | serial | 屏幕与布局档 | 来源 |
|---|---|---|---|---|
| 平板 | Xiaomi Pad 7S Pro / `25053RP5CC`（Android 16 / HyperOS） | `02888C1205441540` | 2136×3200 @400dpi ⇒ 竖 854×1280dp（`tablet`）/ 横 1280×854dp（`wide`，四栏） | `pipocket/docs/acceptance.md:3`、`pipocket/docs/progress.md:1850` |
| 手机 | OPPO `PMA110`（Android 16 / ColorOS 16） | `3B1647011PA00000` | 1440×3168 @640dpi ⇒ **360×792dp**（窄屏，底部导航） | `pipocket/docs/acceptance.md:4`、`pipocket/docs/progress.md:1563` |

- **两台同接时所有 adb/flutter 命令必须带 `-s` / `-d`**（来源：`.workbuddy/memory/MEMORY.md:20`、`项目记忆.md:42-43`）。
- 当前交付 **v1.1.10 / 122 只装了平板**；手机侧实测档位是**同 phase 中间产物 v1.1.9 / 121**
  （**从未交付**，产物已删除、未入库）（来源：`pipocket/releases/VERSIONS-v1.1.10.md:58`、`pipocket/docs/acceptance.md:98-100`）。

> 已更正（2026-10-06）：原记录「另一台 OPPO PMA110 … **未装 pipocket**，不是本项目目标机」
> → 现「OPPO PMA110 已是**第二真机目标**（phase-36 起移植，之后每轮双机复验）」
> （依据：`项目记忆.md:40-41` 为早期记录；`pipocket/docs/acceptance.md:4`、`pipocket/docs/progress.md:322`）。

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

（逐字对齐来源：[archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt) `:312-323`）

**踩坑生命周期**：Task → 执行 → 遇到问题 → 一次性（解决掉，记 [CHANGELOG.md](CHANGELOG.md)）／
可复现（[TROUBLESHOOTING.md](TROUBLESHOOTING.md) → [LESSONS.md](LESSONS.md) → 会不会再发生？
→ 是则升级 [AGENTS.md](AGENTS.md)）（来源：同归档文件 `:215-248`）。

**设计规格有两代（非重复文档，T1 A-10）**：v1 = `pipocket/docs/ui-spec.md`（A2 v1.0，已被取代，
保留为历史参考）；v2 = `pipocket/pipocket-ui-redesign/`（双风格规格书 + 交互结构详解，2026-09-26 起现行）
（来源：`pipocket/docs/ui-spec.md:3-5`、`pipocket/README.md:107`）。

## 规范依据（standards.txt）

本文件对应 `standards.txt` 文末职责表中 `PROJECT.md = 项目是什么 / 每次进入项目` 一行
（原文 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt) `:315`），
并落实原文开头的目录结构建议（同文件 `:5-14`，本项目按用户拍板把十文档落在工作区根）。
引用规范原文一律使用上述**归档路径**——工作区根没有 `standards.txt`（T1 A-17）。
