# notes-scribe-core（T2 阶段一：只读侦察 + 预写初稿）

> 生成：2026-10-06 ｜ owner：scribe-core ｜ 阶段：**T1 未就绪，根目录文档尚未落盘**
> 本文件 = 三份文档（PROJECT.md / MEMORY.md / CHANGELOG.md）的**大纲 + 来源标注 + 初稿正文**。
> 阶段二动作 = 按 T1 `VERIFY-STALE.md` 结论改写「§3 待改写点」，再把 §2 初稿誊到工作区根目录。
> 硬约束：`pipocket/**` 零改动；不删任何文件；每条事实带 `（来源：…）`；不虚构 commit/issue/行号。

---

## 0. 侦察结论摘要（先看这 8 条）

1. **版本基线 = v1.1.10 / 122**（phase-86，2026-09-29）。`pipocket/app/pubspec.yaml:19` = `version: 1.1.10+122`；产物 `pipocket/releases/pipoc-v1.1.10-arm64-release.apk` 73,747,214 B / `pipog-…` 73,735,398 B（来源：`pipocket/docs/progress.md:2239-2240`）。
2. **内嵌引擎 = pi 0.87.1 + node 26.4.0**（来源：`pipocket/README.md:21`、`:126`）。
3. **assetVersion = 6**（当前）。演进链（已与 Lead 2026-10-06 基线互证）：
   phase-31 引入 `assetVersion=2`（`progress.md:66`）→ phase-44 `2→3`（`progress.md:98`）→
   phase-56 升 pi 时为 **4**（`progress.md:25`）→ phase-61 **5**（`progress.md:647`、`:661`）→
   phase-86 `5→6`（npm 资产入库，`progress.md:2259`、`:2323`）。**别把 phase-56 的 4 当成当前值。**
4. **两个真机设备身份已定**：小米平板 = `25053RP5CC`（Xiaomi Pad 7S Pro）/ serial `02888C1205441540`；OPPO 手机 = `PMA110` / serial `3B1647011PA00000`（来源：`pipocket/docs/acceptance.md:3-4`、`项目记忆.md:36-44`）。
5. **MEMORY.md 主源 `.workbuddy/memory/MEMORY.md` 已被 Lead 加过 2026-10-06 banner 并已就地更正 S1/S2**（来源：该文件 `:1-9`、`:16-19`）⇒ 阶段二我应把「已更正标注」**上移到根 `MEMORY.md`**，而不是复制旧值。
6. **`.workbuddy/memory/` 下三个文件都在**：`MEMORY.md`（13,543 B）、`2026-09-20.md`（39,028 B / 553 行）、`2026-09-21.md`（13,914 B / 200 行）⇒ SPEC §3 把 `2026-09-20.md` 列为 CHANGELOG 源**是正确的**（来源：Lead 2026-10-06 复核 + 本次 `.workbuddy/**/*.md` glob 实测 3 命中）。根 `项目记忆.md` 仍存在（1549 行），阶段二由 Lead 归档为 `archive/项目记忆-2026-09-20_2026-09-29.md`。

> ⚠️ **自我更正（2026-10-06）**：本 notes 初版第 6 条曾误判「`.workbuddy/memory/2026-09-20.md` 已不存在」——**错因**：我用的是
> `glob {.workbuddy/**,…}` 复合模式，结果被**截断在 100 条**（工具明确提示 "Showing 100 of 148 paths"），
> 我把「截断」误读成「不存在」。**教训（对应 [AGENTS.md](AGENTS.md) §5.3「现象为真 ≠ 归因成立」）**：
> **对「文件不存在」这类否定判定，必须换一种检索方式交叉验证**（改用窄路径 glob / grep 命中 / 直接 read）再下结论。
> 本次交叉验证：`.workbuddy/**/*.md` → 3 命中；`read .workbuddy/memory/2026-09-20.md` → 成功读回 553 行。
7. **phase-51~55 的登记状态已可定论（不必留 `[待核实]`）**：`progress.md:10` 自述「未在本表登记」属实（**主表**未登记），但同文件 `:172-312` 有这 5 个 phase 的**真机验收记录**（ISSUE-051/052/053/054/055 各自一节）⇒ 如实写「主表漏登、验收记录另有」即可（来源：`progress.md:10`、`:172`、`:204`、`:234`、`:248`、`:280`）。
8. **基线 commit 两点**：phase-84 起手基线 HEAD = `db71e79`（phase-81，v1.1.5/117，来源：`progress.md:1852`）；phase-56 引擎升级 commit = `4cbd072`（来源：`progress.md:25`）。

---

## 1. 大纲（三份文档）

### 1.1 PROJECT.md（项目是什么 / 每次进入项目读）
1. 定位与一句话（B1 纯本机、非官方客户端、双风格）
2. 架构总览（B1 数据流：Flutter UI ↔ 内嵌桥接 ↔ pi --mode rpc；凭证写 auth.json）
3. 组件边界表（EngineService / SessionManager / SettingsManager / WorkspaceManager）
4. 目录与文档体系（工作区根十文档 + `pipocket/` + `_scratch/` + `archive/` + `.workbuddy/`）
5. 技术栈（Flutter/Dart + 内嵌 pi/node + 两条执行通道 + 供应商 + 构建工具链）
6. 真机设备（两台 + 必须带 `-s/-d`）
7. 文档职责表（standards.txt 十行逐字对齐）
8. 规范依据（standards.txt）

### 1.2 MEMORY.md（长期稳定知识 / 需要时读）
1. 项目定位（一屏事实）
2. 用户协作习惯
3. **架构约定（改代码前必读）** ← 节名逐字，AGENTS.md §0 第 1 条引用
4. 外部事实依据（已核实，别凭记忆改）
5. 构建流程（可复用）
6. 验证陷阱（已踩过，别再踩）
7. 环境事实与工具链
8. 文档维护纪律
9. 规范依据（standards.txt）

### 1.3 CHANGELOG.md（做过哪些修改 / 版本回顾）
1. 权威源声明与排序方向
2. 版本总表（v1.0.0 → v1.1.10 一行一版）
3. 时间线（按日期倒序，phase + commit + 版本）
4. 发布口径与坑（assetVersion / 两个 118 / 未交付中间产物 / APK↔HEAD 对账缺口）
5. 规范依据（standards.txt）

---

## 2. 初稿正文（阶段二直接誊写 + 按 T1 改写）

### 2.1 PROJECT.md 初稿

```markdown
# PROJECT.md

> **本文件 = 项目是什么**：进入项目先读这一份，再按需读 [AGENTS.md](AGENTS.md)（规则层）。
> 相关：长期知识 → [MEMORY.md](MEMORY.md)；为什么这么设计 → [DECISIONS.md](DECISIONS.md)；
> 下一步 → [TODO.md](TODO.md)；做过哪些修改 → [CHANGELOG.md](CHANGELOG.md)。
> 规范来源：`standards.txt`，原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。

## 1. 一句话定位

PiPocket = **安卓平板/手机上的 pi coding agent 图形客户端**，**B1 纯本机**：ARM64 Node 26.4.0 与
pi 0.87.1 **内嵌在 APK 里**，不需要电脑、不需要 Termux、不依赖任何远程服务
（来源：`pipocket/README.md:3-5`、`:21`）。

- **非官方客户端**：基于 MIT 开源项目 pi（`@earendil-works/pi-coding-agent`）构建，不使用官方 logo
  （来源：`pipocket/README.md:14`、`:146`）。
- **API Key 只存本 App 私有目录**，永不外传、界面永不回显（来源：`pipocket/README.md:15`）。
- **v2 双风格双 App**（2026-09-26 起）：**PiPoC**（`com.pipocket.pipoc`，暖白）与
  **PiPoG**（`com.pipocket.pipog`，深色），可同时安装、**数据各自独立**
  （来源：`pipocket/README.md:7-12`、`pipocket/docs/acceptance.md:92`）。

## 2. 架构总览（B1 纯本机）

> ⚠️ **架构口径已按 T1 A-07 更正**：App 与内嵌引擎之间**不是 WS/REST 桥，也没有监听端口**。
> 实现是 Flutter 侧 `Process.start` 直接拉起 `libnode.so` 执行 `pi cli.js … --mode rpc`，
> **命令写子进程 stdin、事件读子进程 stdout，按行 JSONL 收发**（来源：`_scratch/archify-facts.md:10-12`
> 引 `pipocket/app/lib/engine_service.dart:262-278`、`:422-452`、`:475-488`）。
> `pipocket/README.md:59-72` 的架构图（`UI <-- WS/REST 127.0.0.1 --> BR`）是 **v1 遥控电脑架构的遗留**
> （T1 A-07 判定：证实），**PROJECT.md 不得照抄该图**。

```mermaid
flowchart LR
    subgraph APK["PiPocket 双风格 APK（PiPoC / PiPoG）"]
        UI["Flutter UI（Dart）"]
        ES["EngineService<br/>Process.start + JSONL 按行收发"]
        NODE["libnode.so（ARM64 Node 26.4.0）"]
        PI["pi cli.js --mode rpc（子进程）"]
        KEY["凭证：auth.json + models.json（App 私有目录）"]
        ES -->|"Process.start（stdin 写命令）"| NODE --> PI
        PI -->|"stdout 读事件（逐行 JSONL）"| ES
        ES <--> UI
        KEY -.-> PI
    end
    PI -->|API Key| LLM["供应商 API"]
```

- `PI_CODING_AGENT_DIR` 指向 App 私有目录，配置/会话/凭证全在沙盒里（来源：`pipocket/README.md:74`）。
- 8 个内置工具中的 bash 由 App 内置 shell 提供（ISSUE-021，来源：`pipocket/README.md:75`）。
- 远程桥接（二维码/配对）**已移除**，降级为可选迭代；架构决策见 `pipocket/docs/PRD.md` §9
  （来源：`pipocket/README.md:76`、`pipocket/docs/PRD.md:207-230`、`:32` 能力表「⬜ 可选迭代」）。
- 历史沿革：v1「App ↔ 电脑桥接 ↔ pi」已作废，PRD §1 保留作决策溯源
  （来源：`pipocket/docs/PRD.md:19-20`）。
- **两条执行通道**（架构约束，混用会污染帧解析）：① 常驻 `--mode rpc`（JSONL 帧，走 stdin/stdout）
  ② 一次性 CLI（`runCli`/`piVersion`，纯文本、跑完即退）
  （来源：`.workbuddy/memory/MEMORY.md:36-37`）。

## 3. 组件边界（改代码前先认这张表）

| 组件 | 文件 | 职责（边界） | 不许做什么 |
|---|---|---|---|
| `EngineService` | `pipocket/app/lib/engine_service.dart` | 引擎进程生命周期（启动/停止/崩溃检测）+ JSONL 帧拆装 + RPC 关联 + `cwdOverride` | 别绕过它自己 `Process.start`（来源：`MEMORY.md` 架构约定；[AGENTS.md](AGENTS.md) §5.1） |
| `SessionManager` | `pipocket/app/lib/session_manager.dart` | 会话列表/切换/新建/重命名/删除/导出/分叉/克隆 + `enterWorkspace()` | 别把 cwd 写死成 `support.path`（来源：`.workbuddy/memory/MEMORY.md:32`、`:38-41`） |
| `SettingsManager` | `pipocket/app/lib/settings_manager.dart` | `settings.json` / `auth.json` / `models.json` / `engine_args.json` 统一读写 + RPC `set_*` | 配置写入不许绕过它（来源：`.workbuddy/memory/MEMORY.md:33`） |
| `WorkspaceManager` | `pipocket/app/lib/workspace_manager.dart` | 工作区持久化 + 路径计算 + 权限桥；**刻意不 import EngineService 以免循环依赖** | 不直接管进程（来源：`.workbuddy/memory/MEMORY.md:38-41`，ISSUE-029） |
| `EngineForegroundService` | `pipocket/app/android/.../EngineForegroundService.kt` | 前台 Service 保活（specialUse），引擎启动成功后经 MethodChannel 拉起 | 不负责引擎逻辑（来源：`.workbuddy/memory/MEMORY.md:35`） |
| `providers.dart` / `provider_card.dart` | `pipocket/app/lib/providers.dart` | 供应商目录（新增供应商只改这里）/ 凭证录入 UI | —（来源：`.workbuddy/memory/MEMORY.md:34`） |
| `local_commands.dart` | `pipocket/app/lib/local_commands.dart` | 聊天框本地命令 `/cd /pwd /ws /help`（`/` 开头永不发给模型） | 回显不许塞进 `_msgs`（来源：`.workbuddy/memory/MEMORY.md:42-45`） |

**工作区链路（不可漂移）**：`WorkspaceManager`（持久化 + 路径 + 权限桥）→
`EngineService.cwdOverride` → `SessionManager.enterWorkspace()`；GUI 按钮与 `/cd`
**必须共用同一个 `enter(path)`**（来源：`.workbuddy/memory/MEMORY.md:38-41`）。

## 4. 目录与文档体系

```text
F:\workspace\pi-mobile\                 ← 工作区根（⚠️ 本身不是 git 仓库）：十文档落这里
├── AGENTS.md PROJECT.md MEMORY.md CHANGELOG.md TODO.md
├── DECISIONS.md LESSONS.md TROUBLESHOOTING.md FAILURES.md RESEARCH.md
├── archive/                            ← 归档区；README.md 有「来源 → 去向」映射表
├── _scratch/                           ← 一次性证据区（实测 30,024 个文件）；**只增不删**；README.md 是目录地图
├── pipocket/                           ← 代码仓库；⚠️ **独立 git 仓库，git 根在 pipocket/ 下**
│   ├── app/                            ← Flutter 应用（UI + 引擎服务 + 内嵌资产）
│   ├── docs/                           ← PRD / ui-spec / 安装 / 验收 / 进度 / RPC 实测（过程明细）
│   ├── issues/                         ← 本地 issue 列表与依赖（非 GitHub）
│   ├── ondevice-android/               ← 设备端安卓开发资产（模板/脚本/skill）
│   └── releases/                       ← 签名 release APK（keystore 与 APK 均 gitignore）
├── .workbuddy/memory/                  ← WorkBuddy 工具记忆；已降级为历史副本（banner 指向根 MEMORY.md）
├── .pi/pi-agent-ide/                   ← pi-agent-ide 工具配置（4 个 JSON：formatters/linters/lsp-servers/extensions）
├── .qoder-credits/                     ← Qoder 工具数据
├── archify-out/                        ← 架构图生成产物（2 HTML + 2 JSON，≈1.6MB）
├── node_modules/                       ← ⚠️ 孤儿目录：根目录没有 package.json，仅含 .bin/dart.cmd
├── .zcodeignore                        ← ZCode 工作区搜索忽略规则（语法同 .gitignore）
└── ui-out.txt                          ← ⚠️ 遗留输出转储（无归属）
```

（来源：`pipocket/README.md:91-110`、`00-SPEC.md:11-32`、Lead 2026-10-06 实测目录清单）

- **git 边界**：工作区根**不是** git 仓库；只有 `pipocket/` 是（`git -C pipocket rev-parse --show-toplevel`
  → `F:/workspace/pi-mobile/pipocket`）。根目录十文档**不受版本控制**——这是刻意的（用户拍板「pipocket 零改动」）
  （来源：Lead 2026-10-06 实测；`项目记忆.md:9`）。
- **三层文档权威**：根十文档（**权威**）→ `pipocket/docs/`（代码仓库内过程明细：
  progress / acceptance / PRD / rpc-probe / install / ui-spec / app-improvement-plan）→ `archive/`（历史，不再维护）。
  **冲突时以根十文档为准**（来源：Lead 2026-10-06 定档；[AGENTS.md](AGENTS.md) §5.5）。
- **`_scratch/` 是证据不是文档**：只增不删；结论必须外迁到十文档，不能在 `_scratch/` 里留结论
  （来源：`AGENTS.md` §5.6、Lead 2026-10-06 定档）。
- `node_modules/`（孤儿）与 `ui-out.txt`（无归属）**只如实描述现状**，处置由 [TODO.md](TODO.md) 登记（scribe-plan）
  ——本文件不替它们下「该删」的结论（来源：Lead 2026-10-06 指示）。
- `pipocket/.gitignore` 排除：`releases/*.keystore`、`releases/*.apk`、`releases/*.apk.*`、`releases/*.bak`
  ⇒ `releases/` 下**任何新命名先查 `.gitignore` 再 `git add -A`**（来源：`pipocket/.gitignore:6-11`）。

## 5. 技术栈

| 层 | 内容 | 来源 |
|---|---|---|
| UI | Flutter / Dart（Material 3 起家，v2 改为自绘 token 主题四套） | `pipocket/README.md:16`、`progress.md:1070-1071` |
| 静态分析 | SDK 自带 `dart.exe analyze`（不需要 git） | `.workbuddy/memory/MEMORY.md:78` |
| 引擎 | 内嵌 ARM64 **Node 26.4.0**（`libnode.so`）+ **pi 0.87.1**（RPC 模式，资产 assetVersion **6**） | `pipocket/README.md:21`、`progress.md:2259` |
| 资产 | `app/assets/engine/pi.tgz` + `npm.tgz`（内置 npm 11.19.0）+ 内置 bash（`libbash.so`） | `progress.md:2323`、`pipocket/README.md:22` |
| **执行通道 ①** | 常驻 `--mode rpc`（JSONL 帧），由 `EngineService` 独占管理 | `.workbuddy/memory/MEMORY.md:36-37` |
| **执行通道 ②** | 一次性 CLI（`runCli`/`piVersion`，纯文本、跑完即退） | `.workbuddy/memory/MEMORY.md:36-37` |
| 供应商 | 38 家 API Key 类（`providers.dart`） | `pipocket/README.md:80` |
| 构建 | Flutter + Gradle；**必须钉 `JAVA_HOME=…jdk-22`**，双 flavor `--flavor pipoc\|pipog` | `pipocket/README.md:114-124` |

> **两条通道刻意分开**：混用会污染帧解析（来源：`.workbuddy/memory/MEMORY.md:36-37`；[AGENTS.md](AGENTS.md) §5.1）。

## 6. 真机设备

| 设备 | 型号 / 代号 | serial | 屏幕与布局档 | 来源 |
|---|---|---|---|---|
| 平板 | Xiaomi Pad 7S Pro / `25053RP5CC`（Android 16 / HyperOS） | `02888C1205441540` | 2136×3200 @400dpi ⇒ 竖 854×1280dp（`tablet`）/ 横 1280×854dp（`wide`，四栏） | `acceptance.md:3`、`progress.md:1850` |
| 手机 | OPPO `PMA110`（Android 16 / ColorOS） | `3B1647011PA00000` | 1440×3168 @640dpi ⇒ **360×792dp**（窄屏，底部导航） | `acceptance.md:4`、`progress.md:1563` |

- **两台同接时所有 adb/flutter 命令必须带 `-s` / `-d`**（来源：`.workbuddy/memory/MEMORY.md:20`、`项目记忆.md:42-43`）。
- 当前交付 **v1.1.10 / 122 只装了平板**；手机侧实测档位是**同 phase 中间产物 v1.1.9 / 121**（从未交付，产物已删除）
  （来源：`pipocket/releases/VERSIONS-v1.1.10.md:58`、`acceptance.md:98-100`）。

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

（逐字对齐来源：`archive/standards-原文-2026-10-06.txt:312-323`）

**踩坑生命周期**：Task → 执行 → 遇到问题 → 一次性（解决掉，记 [CHANGELOG.md](CHANGELOG.md)）／
可复现（[TROUBLESHOOTING.md](TROUBLESHOOTING.md) → [LESSONS.md](LESSONS.md) → 会不会再发生？→ 是则升级 [AGENTS.md](AGENTS.md)）
（来源：`archive/standards-原文-2026-10-06.txt:215-248`）。

## 8. 规范依据（standards.txt）

本文件对应 `standards.txt` 文末职责表中 `PROJECT.md = 项目是什么 / 每次进入项目` 一行
（原文 `archive/standards-原文-2026-10-06.txt:315`），并落实原文开头的目录结构建议
（`:5-14`，本项目按用户拍板把十文档落在工作区根）。
```

### 2.2 MEMORY.md 初稿

```markdown
# MEMORY.md

> **本文件 = 长期稳定知识**：跨会话必须记住的约定、事实与踩坑；「需要时」读。
> 分工：规则 → [AGENTS.md](AGENTS.md)；项目是什么 → [PROJECT.md](PROJECT.md)；
> 怎么排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；做过哪些修改 → [CHANGELOG.md](CHANGELOG.md)。
> 历史来源：`.workbuddy/memory/MEMORY.md`（已降级为历史副本，冲突时以本文件为准）。

## 1. 项目定位（一屏事实）

- PiPocket = 安卓平板/手机上的 pi coding agent 图形客户端，**B1 纯本机**（内嵌 node 26.4.0 + pi 0.87.1，
  不需要电脑/Termux）；双风格双 App：`com.pipocket.pipoc`（PiPoC）/ `com.pipocket.pipog`（PiPoG）。
- 代码仓库 `F:\workspace\pi-mobile\pipocket`（**git 在 `pipocket/` 下，不在工作区根**）。
- 当前交付 **v1.1.10 / 122**（phase-86，2026-09-29）；minSdk 24 / targetSdk 36。
- 真机：平板 Xiaomi Pad 7S Pro（`25053RP5CC`，serial `02888C1205441540`）；
  手机 OPPO PMA110（serial `3B1647011PA00000`）——**两机同接时所有 adb/flutter 命令必须带 `-s/-d`**。

> 已更正（2026-10-06）：原记录「内嵌 pi **0.85.1**」→ 现「**0.87.1**」（依据：phase-56 引擎资产升级
> 0.85.1→0.87.1，commit `4cbd072`；`pipocket/docs/progress.md:25`；当前 assetVersion=6）。
> 已更正（2026-10-06）：原记录仓库路径「`F:\workspace\pi mobile glm53flash\pipocket`」→
> 现「`F:\workspace\pi-mobile\pipocket`」（依据：实际文件系统）。

## 2. 用户协作习惯

- 中文；**提示词要短**，偏好「先定规格、再动手」——每条 issue 开工前先写全
  `pipocket/issues/ISSUE-00N.md`（【做什么】【验收标准 checkbox】【被什么阻塞】）。
- **多给判断题少给填空题**；不喜欢空转，让做的事直接做、做完给结论。
- 坏消息要在动手前说；做不到要给可选方案。
- **拒绝接收用户 API key**（敏感凭证不进对话/日志/记忆）——用假 key 本地复现通常就够定位。
- 文档整理力度（2026-10-06 拍板）：十文档落工作区根；旧文档归档到 `archive/`；`pipocket/` 零改动；`_scratch/` 只增不删。

（来源：`.workbuddy/memory/MEMORY.md:24-28`、`00-SPEC.md:5`）

## 3. 架构约定（改代码前必读）

> 节名逐字固定：根 [AGENTS.md](AGENTS.md) §0 第 1 条直接引用「`MEMORY.md` 的『架构约定（改代码前必读）』节」。

- `EngineService`：只管进程生命周期 + JSONL 帧拆装 + RPC 关联。**别绕过它自己 `Process.start`**。
- `SessionManager`：会话列表/切换/新建/重命名/删除/导出/分叉/克隆 + `enterWorkspace()`。
- `SettingsManager`：`settings.json` / `auth.json` / `models.json` + `engine_args.json`。**配置写入必须走它**。
- `providers.dart`：供应商目录（新增供应商只改这里）；`provider_card.dart`：凭证录入 UI。
- 前台 Service：`EngineForegroundService`（specialUse），引擎启动成功后经 MethodChannel 拉起。
- **两条执行通道刻意分开**：① 常驻 `--mode rpc`（JSONL）② 一次性 CLI（`runCli`/`piVersion`，
  纯文本、跑完即退）。混用会污染帧解析。
- **工作区链路**（ISSUE-029）：`WorkspaceManager`（持久化 + 路径计算 + 权限桥，
  **刻意不 import EngineService 以免循环依赖**）→ `EngineService.cwdOverride`
  → `SessionManager.enterWorkspace()`。**别再把 cwd 写死成 `support.path`**；
  两条入口（GUI 按钮 / `/cd`）**必须共用同一个 `enter(path)`**。
- **聊天框本地命令**（`local_commands.dart`）：`/cd /pwd /ws /help`。
  **`/` 开头的输入永不发给模型**（未命中也不发）；行首加空格 = 当普通文本发。
  回显存 `_notices`，**渲染时与 `_msgs` 拼接**（`_items`）——别塞进 `_msgs`。
- 聊天页渲染是**帧驱动**（ISSUE-025）：`_Blk.reveal` 记已显示字符数（-1=全显），
  `Ticker._onTick` 每帧揭示 + `_followScroll()` 每帧走 28%。**别改回事件里 setState + jumpTo**。

（来源：`.workbuddy/memory/MEMORY.md:30-48`）

## 4. 外部事实依据（已核实，别凭记忆改）

- 供应商与凭证：pi.dev/docs/latest/providers —— `auth.json` `{type:'api_key',key,env?}`，权限 0600。
- baseUrl/自定义端点：pi.dev/docs/latest/models —— `models.json` `providers.<id>.baseUrl`。
- `settings.json` 全量键：pi.dev/docs/latest/settings。RPC 命令：pi.dev/docs/latest/rpc。
- **RPC 共 33 个命令**（`chunk-JVUZSMYM.js` 的 switch），**没有任何 attach / 设 cwd 的命令**。
- **pi 没有「工作区」抽象**，等价物是**工作目录 cwd**；sessions 按 cwd 分组存储；
  pi **没有 `/cd`**（内置斜杠命令 23 个）——聊天框的 `/cd` 是 **App 自己的本地命令**。
- **`switch_session` 会采用目标 session 文件的 `header.cwd`** 并重建 runtime，**实测通过**
  （`_scratch/probe-cd-switch.mjs`）；`new_session` **改不了** cwd。
- **文件进对话**（ISSUE-026/028）：`@file` 在 RPC 模式被**显式拒绝**；三条可用通道 = 图片
  `prompt.images` base64 ／文本内联进 `prompt.message` ／大文件走 `bash cat`。**PDF/Office pi 无解析器**。
- `pi install <source>` **来源必须带前缀**（`npm:` / `git:` / `https://` / `ssh://` / `./`）；
  **pi 参数错误时退出码仍是 0** → 判成败看输出文本不是 exitCode。
- `--mode rpc` 属非交互模式 → `defaultProjectTrust=ask` 实际是**忽略项目级资源**（`ask` ≡ `never`）；
  只有 `always` 才加载 `.pi/settings.json` 与项目扩展，要信任需 `--approve`。
- 实测差异清单见 `pipocket/docs/rpc-probe.md`。

（来源：`.workbuddy/memory/MEMORY.md:50-75`）

## 5. 构建流程（可复用）

1. **静态分析**：`F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe analyze`（flutter CLI 需 git，dart 不需要）。
2. **robocopy 同步到镜像** `F:\workspace\pipocket-rel-build\app`（排除 `build/ .dart_tool/ .gradle*/ key.properties local.properties`）
   → **前台** build；`robocopy` 与 `flutter build` **必须分成两条命令**（合一条会 `2m1s` 静默死掉）。
3. **构建前确认镜像根有 keystore**：`F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`
   （缺了 `validateSigningRelease` 失败，白跑 6 分钟）。
4. **v2 起必须带 flavor**：`flutter build apk --release --flavor pipoc|pipog --target-platform=android-arm64`；
   且**必须先钉 `JAVA_HOME=C:\Program Files\Java\jdk-22`**（PATH 上的 JDK 27 会打断 Gradle `jlink`，两个 flavor 全失败）。
5. **同签名 `adb install -r` 保留数据**（签名 SHA-256 恒为 `450abf95…10b556`）；**重打后必须覆盖 `releases/`**。
6. **真机验证靠截图**（设备端 `screencap -p` 再 pull），uiautomator 只辅助取坐标。

（来源：`.workbuddy/memory/MEMORY.md:77-97`、`pipocket/README.md:114-124`、`:45`）

## 6. 验证陷阱（已踩过，别再踩）

- **`adb shell input text` 会把英文当拼音合成成中文** → 绕过：逐词 `input text` + `keyevent 62`。
- **`keyevent 4`（BACK）不能用来收软键盘** —— 根页面无 dialog 时会把 App 整体退出，**且会杀掉 `pi` 子进程**（ISSUE-027）。
- **点按坐标一律从 uiautomator 取，不要目测截图**（截图是缩放后的 720 宽）；**每次点击前必须重新 dump**。
- **uiautomator 对部分 Flutter Text（小字号/行内）不给 `content-desc`** → **截图才是可靠 oracle**。
- **平板锁屏/唤醒竞态会截到全黑图** → 先 HOME→重进 App 再截，别急着判渲染 bug。
- **`adb exec-out screencap` 经 PowerShell `>` 会转 UTF-16 损坏 PNG** → 设备端 `screencap -p /sdcard/x.png` 再 pull。
- **`flutter test` 在本机起不来**（`Unable to connect to flutter_tester process`）→ 需要断言的逻辑抽成
  **无 flutter 依赖**的纯 dart 文件，走 `pipocket/tools/run-logic-tests.ps1`。
- **引擎子进程名是 `pi` 不是 `node`** → `ps | grep node` 抓不到 ≠ 引擎没起来；
  正确判据 `ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '`，**PPID 应等于 App 主进程 PID**。
- **release 包 `run-as` 不可用**（not debuggable）→ 设备端私有目录只能靠 UI 观察。
- **MethodChannel 取来的路径必须显式判空**：`nativeLibraryDir` 返回空串会拼成 `/libnode.so`，
  报 `OS Error: Read-only file system, errno = 30` —— 错跟病因毫无关系。
- **桥接功能的失败原因必须透出到 UI**（`piVersion()` 原实现失败返回 null → UI 只显示「探测中…」）。
- **现象为真 ≠ 归因成立**：ISSUE-075/076 的判据本身被证伪（[AGENTS.md](AGENTS.md) §5.3）。
- `pm clear <pkg>` 可模拟全新安装（会连凭证一起清掉）。

（来源：`.workbuddy/memory/MEMORY.md:99-128`）

## 7. 环境事实与工具链

- Flutter SDK：`F:\flutter-sdk`（Dart 3.13.4）；adb：`C:\Users\12648\AppData\Local\Android\Sdk\platform-tools\adb.exe`。
- `JAVA_HOME=C:\Program Files\Java\jdk-22`；`GRADLE_USER_HOME=F:\workspace\.gradle-home-b`。
- 构建镜像：`F:\workspace\pipocket-rel-build\app`（**构建前确认镜像根有 keystore**）。
- **工作区根目录归属（Lead 2026-10-06 实测）**：`.pi/pi-agent-ide/`（pi-agent-ide 配置）、`.qoder-credits/`（Qoder 数据）、
  `archify-out/`（架构图产物）、`.zcodeignore`（ZCode 搜索忽略规则）、`node_modules/`（⚠️ 孤儿，无根 `package.json`）、
  `ui-out.txt`（⚠️ 无归属遗留转储）。
- **禁删**：`pipocket/releases/pipocket-release.keystore`、`F:\workspace\.gradle-home-b`、
  Termux 侧 `~/.gradle` / `~/android-sdk` / `~/bin` / `~/.android/debug.keystore`。
- 无 shell 时的只读证据：`pipocket/.git/logs/HEAD`（reflog）可读 commit 历史。

> 已更正（2026-10-06）：原记录「Bash 工具 coreutils 缺失 / PowerShell 工具不回传 stdout」
> → 现「本 harness 的 `bash` 与 `pwsh` 工具均可用且正常回传 stdout」（依据：2026-10-06 本次会话实测；
> 原记录属旧 WorkBuddy 工具环境，保留于 `.workbuddy/memory/MEMORY.md:124-127`）。

（来源：`.workbuddy/memory/MEMORY.md:78-97`、`:124-127`、`项目记忆.md:44`、`AGENTS.md` §5.6）

## 8. 文档维护纪律

- **单一权威源**：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 过程明细），
  不要在多处并行维护同一份进度（历史上双源漂移）。
- 写文档**不虚构** commit/issue/行号；每条事实带 `（来源：…）`。
- 踩坑生命周期：一次性 → [CHANGELOG.md](CHANGELOG.md)；可复现 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
  → [LESSONS.md](LESSONS.md) → 会再发生则升级 [AGENTS.md](AGENTS.md)。

（来源：[AGENTS.md](AGENTS.md) §5.5；`archive/standards-原文-2026-10-06.txt:215-248`）

## 9. 规范依据（standards.txt）

对应职责表 `MEMORY.md = 长期稳定知识 / 需要时` 一行（原文 `archive/standards-原文-2026-10-06.txt:316`）。
standards.txt 未规定 MEMORY.md 的内部小节，本文件按「跨会话必须记住」的四类填充：
协作习惯 / 架构约定 / 外部事实依据 / 构建流程（与 `00-SPEC.md:40` 的填充口径一致）。
```

### 2.3 CHANGELOG.md 初稿

```markdown
# CHANGELOG.md

> **本文件 = 做过哪些修改 / 版本回顾**。**排序方向：按日期倒序（最新在上）**。
> **单一权威源声明**：项目进度只写本文件（+ `pipocket/docs/progress.md` 过程明细与真机验收明细，
> `pipocket/docs/acceptance.md` 只记验收结论）。**禁止**再在根 `项目记忆.md`、`.workbuddy/memory/**`
> 等处并行维护同一份进度（历史双源漂移：表头停在 phase-68/v1.0.6，见 [LESSONS.md](LESSONS.md)）。
> 相关：[PROJECT.md](PROJECT.md)（项目是什么）、[MEMORY.md](MEMORY.md)（长期知识）、[TODO.md](TODO.md)（下一步）。

## 版本总表（当前交付 = v1.1.10 / 122）

| 版本 | phase | 日期 | 要点 | 产物 |
|---|---|---|---|---|
| **v1.1.10 / 122** | phase-86 | 2026-09-29 | 六项拍板：ISSUE-069 横屏 IME 遮 rail / ISSUE-075 会话切换反馈 / ISSUE-073 D-C 资产过期条 / ISSUE-061 诊断面 / **O8 内置 npm（assetVersion 5→6）** | `pipoc-v1.1.10` 73,747,214 B / `pipog-…` 73,735,398 B |
| v1.1.9 / 121 | phase-86 | 2026-09-29 | **同 phase 中间产物，从未交付**（只装测试机，产物已删除并升版） | 未入库 |
| v1.1.8 / 120 | phase-85 | 2026-09-29 | F3 落地（ISSUE-072 统计条独立读方）真机 PASS + 手机侧接管起步 | `pipoc-v1.1.8` 70,357,349 B |
| v1.1.7 / 119 | phase-84 | 2026-09-28 | F1/F2 修复（ISSUE-070/071）+ 四栏 + 版本位；消除「两个 118」 | `pipoc-v1.1.7` 70,357,213 B |
| v1.1.6 / 118 | phase-84 / phase-83 | 2026-09-28 | ⚠️ **曾存在两个不同产物同号**（平板侧 F1/F2 修复包 vs 手机侧版本位包） | 见 `pipocket/releases/VERSIONS-v1.1.7.md` |
| v1.1.5 / 117 | phase-81 | 2026-09-28 | ISSUE-067 旋转丢引擎页回执修复；手机 360dp 复验 | `pipoc-v1.1.5` 70,355,989 B |
| v1.1.4 / 116 | phase-80 | 2026-09-28 | A4 计数刷新 / O10 装包回显 / O2·D5 bash 可用 node | `pipoc\|pipog-v1.1.4` |
| v1.1.3 / 115 | phase-79 | 2026-09-27 | ISSUE-056 尾项补验 + **修掉 v2 上屏回归** | `pipoc\|pipog-v1.1.3` |
| v1.1.2 / 114 | phase-77/78 | 2026-09-27 | 四栏宽屏真机验收 + 平板专有缺陷修复（ISSUE-064） | `pipoc\|pipog-v1.1.2` |
| v1.1.1 / 113 | phase-76 | 2026-09-27 | 手机端顶栏重排 + 全页体检 + E2E 三项（ISSUE-063） | `pipoc\|pipog-v1.1.1` |
| v1.1.0 / 112 | phase-72~74 | 2026-09-26 | **v2 UI 重构：双风格双 App**（PiPoC/PiPoG，包名切换） | `pipoc\|pipog-v1.1.0` 各 67.1MB |
| v1.0.6 / 106 | phase-67/68 | 2026-09-25 | compact `success` 判定修复 + `httpIdleTimeoutMs` 接入设置页 | `pipocket-v1.0.6` 58,585,838 B |
| v1.0.5 / 105 | phase-65/66 | 2026-09-25 | 引擎卡文案接真值 + compact 回执真数字 | `pipocket-v1.0.5` 58,586,182 B |
| v1.0.4 / 104 | phase-64 | 2026-09-25 | O4 在线回归：steer / followUp / compact / fork 全通 | `pipocket-v1.0.4` |
| v1.0.3 / 103 | phase-63 | 2026-09-25 | 新增 `BridgePermissionActivity`（ColorOS 拒绝 shell grant） | `pipocket-v1.0.3` |
| v1.0.2 / 102 | phase-62 | 2026-09-25 | ISSUE-058 三件尾巴全落代码 | `pipocket-v1.0.2` 58,585,030 B |
| v1.0.1 / 101 | phase-61 | 2026-09-24 | 渲染层二期 + 四件；assetVersion 4→5 | `pipocket-v1.0.1` 55.9MB |
| v1.0.0 | phase-12 | 2026-09-20 | 首个签名 release APK（RSA 4096 / 30 年） | `pipocket-v1.0.0` 54.8MB |

（版本行来源：`pipocket/docs/acceptance.md:84-99`；`pipocket/releases/VERSIONS-v1.1.7.md` / `-v1.1.8.md` / `-v1.1.10.md`；
`pipocket/docs/progress.md:2239-2242`、`:1687-1689`、`:2051-2052`）

## 时间线（倒序）

### 2026-09-29 — phase-86：六项拍板落地（v1.1.10 / 122）
- ISSUE-069 横屏 IME 遮左 rail 修复 PASS（手机，观测版本 v1.1.9/121）；ISSUE-075 会话切换反馈修复 PASS（平板）；
  ISSUE-073 D-C 资产过期条修复；ISSUE-061 诊断面 PASS（**stall 仍「不可判定」**）；**O8 内置 npm 11.19.0 端到端 PASS**。
- 资产 `assetVersion` **5→6**；首启走通「引擎资产已过期 → 重装 → 启动」链路。
- 闸门：`dart analyze` 零问题；`tools/run-logic-tests.ps1` **24/24**。
- （来源：`pipocket/docs/progress.md:2235-2259`、`:2365-2370`、`pipocket/docs/acceptance.md:99-101`）

### 2026-09-29 — phase-85：v1.1.8（F3 落地 + 手机侧接管）
- F3（ISSUE-072 统计条独立读方）落地并七条判据真机 PASS；手机侧接管（task-28/30）起步。
- （来源：`pipocket/docs/progress.md:2047-2074`）

### 2026-09-28 — phase-84：ISSUE-067 判别面被证伪并重定位 + F1/F2 修复（v1.1.5 → v1.1.7/119）
- 判别面证伪（平板 `tablet`↔`wide` 同构 `Row` ⇒ `_EnginePageState` 不重建）；
  F1/F2 修复；统一发布 bump `1.1.7+119`。
- ⚠️ **本段属历史快照**：`pipocket/docs/progress.md:1946` 在此段记 F3「未修」，**已被 phase-85 取代**
  （F3 = ISSUE-072，phase-85 已修 + 真机 PASS，v1.1.10/122 复验不回归）——T1 A-02。
- （来源：`pipocket/docs/progress.md:1848-1901`、`:1946`、`:2057-2077`；T1 A-02）

### 2026-09-28 — phase-82/83：手机侧取证与独立验证（v1.1.5/117 → v1.1.6/118）
- 图片附件模型描述 PASS、工作区 `/sdcard/Documents` PASS、App 版本位上屏 PASS；**未改代码/文档**。
- （来源：`pipocket/docs/progress.md:1796-1841`、`pipocket/docs/acceptance.md:19-24`）

### 2026-09-28 — phase-80/81：v1.1.4 / v1.1.5
- phase-80 三件收尾（A4 计数刷新 / O10 装包回显 / O2·D5 bash 可用 node）；phase-81 手机侧复验 + ISSUE-067 修复。
- （来源：`pipocket/docs/progress.md:1512-1568`）

### 2026-09-27 — phase-75~79：v1.1.0 → v1.1.3
- phase-75 平板收尾；phase-76 手机端 v1.1.1（ISSUE-063）；phase-77 四栏宽屏验收（ISSUE-064）；
  phase-78 O5 图片附件实测；phase-79 抓到并修掉 **v2 上屏回归**（ISSUE-056 尾项）。
- （来源：`pipocket/docs/progress.md:1303-1510`、`项目记忆.md:1457-1545`）

### 2026-09-26 — phase-72~74：v2 UI 重构（双风格双 App，v1.1.0/112）
- 用户拍板「先 B（暖白 PiPoC）后 A（深色 PiPoG）」，两个独立 APK、数据不互通；单包
  `com.pipocket.pipocket` 不再交付（同名覆盖升级不成立、数据不迁移）。
- （来源：`pipocket/docs/progress.md:1060-1079`、`pipocket/docs/acceptance.md:92`）

### 2026-09-25 — phase-63~71：v1.0.2 → v1.0.6
- phase-63 Termux 开发链补全 + 桥权限真 bug（v1.0.3）；phase-64 O4 在线回归（v1.0.4）；
  phase-65/66 ISSUE-059/060（v1.0.5）；phase-67/68 ISSUE-061 根因定位 + `httpIdleTimeoutMs`（v1.0.6）；
  phase-69 v1.0.6 装机；phase-70/71 发现并离线定位 ISSUE-062。
- （来源：`pipocket/docs/progress.md:689-1058`、`:1003-1006`）

### 2026-09-24 — phase-56~62：引擎升级 0.85.1→0.87.1 与渲染层
- **phase-56**：引擎资产升级 0.85.1→0.87.1（**assetVersion 4**，photon 恢复），commit `4cbd072`。
- phase-57~59 ISSUE-056 extension_ui 桥 + 渲染层一期；phase-60 LaTeX/mermaid 本地出图；
  phase-61 四件（**assetVersion 4→5**，v1.0.1）；phase-62 ISSUE-058（v1.0.2）。
- （来源：`pipocket/docs/progress.md:25`、`:631-702`、`:647`、`:661`）

### 2026-09-23/24 — phase-49~55：设备端安卓开发（Termux 路线）
- phase-49 ISSUE-050 后台保活三层加固（commit `ea536c2`）；phase-50 ISSUE-051 PiPocket ↔ Termux 桥端到端 PASS
  （commit `2453926`）；phase-51~55 设备端 Kotlin/Gradle/Compose（ISSUE-052~055）。
- （来源：`pipocket/docs/progress.md:127-144`、`:172-312`）

### 2026-09-22 — phase-42~48：手机窄屏 + 双修 + 平板验收 + 插件生态
- phase-42 ISSUE-042 窄屏自适应；phase-43 ISSUE-043 聊天列表拖不动；phase-44 ISSUE-044 内置 bash 全废
  + 工具卡实时输出（两个 bug 互相掩盖，commit `984c265`）；phase-45 平板全链路 + ISSUE-045；
  phase-46 删冗余测试（`acc80f9`）；phase-47 ISSUE-047 插件实测装不上（`836ac0c`）；
  phase-48 ISSUE-048 补 git **NO-GO 全量回滚** + ISSUE-049 archify 装成（`a88851e`）。
- （来源：`pipocket/docs/progress.md:86-120`、`项目记忆.md:769-1043`）

### 2026-09-21 — phase-29~36：移动应用工程评审三连（A 可信 / B 底座观感 / C 功能缺口）
- phase-29 ISSUE-030（`eea2015`）/ phase-30 ISSUE-031（`daa2bc7`）/ phase-31 ISSUE-032（`49fb2f4`，assetVersion 2）；
  phase-32 ISSUE-033（`9fb0687`+`8ccf28c`）/ phase-33 ISSUE-034（`3693ba9`）/ phase-34 ISSUE-035/036（`25e6eab`）；
  phase-35 批次C；phase-36 二期小项。文档 commit `3d49ea9`。
- （来源：`项目记忆.md:611-750`、`pipocket/docs/progress.md:61-85`）

### 2026-09-20 — phase-01~28：从 0 到首个签名 release（v1.0.0）
- phase-01 A1 PRD + A3 issue 列表 + RPC 实测；phase-04 **B1 纯本机拍板**；phase-08 资产入 APK；
  phase-09 引擎服务化 + 聊天页 E2E；phase-11 去 God Object + 前台 Service（`21913e5`）；
  **phase-12 签名 release APK v1.0.0**（`f0b710b`）；phase-13 全供应商凭证录入（`b7e2ecb`）；
  phase-14 ISSUE-016 收官（`13057ae`）；phase-15 设置页 42 项（`53de1f3`）；phase-16 会话操作全量（`2a267b7`）；
  phase-17 release 重打追平（`478b79d`+`19d19f2`）；phase-18 ISSUE-022 第 1~3 项（`ed07af4`）；
  phase-19「错误被静默丢弃」修复（`e2655fe`，自称本 App 最严重 bug）；phase-20 剪贴板 key 解析截断（`94baa2b`）；
  phase-21/22 ISSUE-024 kimi 401 真因（`4b10c0d`/`3584813`/`4a44c94`）；phase-23~28 ISSUE-023/025/026/027/028/029。
- （来源：`pipocket/docs/progress.md:30-60`、`项目记忆.md:71-610`、`.workbuddy/memory/2026-09-21.md:112-547`）

## 发布口径与已知坑（写版本记录时必须遵守）

1. **assetVersion 必须同步 bump**：更新 `pi.tgz` / 内嵌 so 时必须改
   `app/assets/engine/engine_manifest.json` 的 `assetVersion`（ISSUE-032）；否则老用户升级后仍跑旧 pi 且无提示。
   演进：2（phase-31）→ 3（phase-44）→ 4（phase-56）→ 5（phase-61）→ **6（phase-86，当前）**。
2. **重打 APK 后必须覆盖 `releases/`**（历史事故：release APK 落后代码 3 个 phase，见 [FAILURES.md](FAILURES.md)）。
3. **「两个 118」教训**：同版本号曾存在多套不同内容产物 ⇒ phase-86 起把中间产物升版为 v1.1.10/122。
4. **v1.1.9 / 121 从未交付**（只装测试机，产物已删除、未入库）。
5. **APK ↔ HEAD 全量对账仍是缺口**（`pipocket/docs/acceptance.md` §6 O1 未完全偿还）。
6. 排序方向：**本文件按日期倒序**；`pipocket/docs/progress.md` 是过程明细（正序追加），两者不冲突但**不得并行维护同一份进度**。

## 规范依据（standards.txt）

对应职责表 `CHANGELOG.md = 做过哪些修改 / 版本回顾` 一行（原文 `archive/standards-原文-2026-10-06.txt:323`）。
standards.txt 未规定 CHANGELOG 的字段格式；本项目按 `00-SPEC.md:47` 的填充口径（phase 时间线 + commit + 发布版本，
标注排序方向）落地，并按 [AGENTS.md](AGENTS.md) §5.5 声明**单一权威源**。
```

---

## 3. 待改写点（阶段二按 T1 `VERIFY-STALE.md` 逐条落实）

> 下面是我（scribe-core）独立侦察发现的过时/矛盾记录，**已回给 auditor 汇总**；
> 阶段二必须逐条在对应文档改写或加「已更正」标注，**0 遗漏**。

| # | 位置 | 现记录 | 实际（我的判定与依据） | 落到哪份文档 |
|---|---|---|---|---|
| C1 | 根 `项目记忆.md:111-112` | 「`.workbuddy\memory\项目记忆.md` 是同内容副本，可忽略/删除」 | **该文件不存在**；实际同名工具记忆是 `MEMORY.md` | MEMORY.md / CHANGELOG.md（源材料说明） |
| C2 | `.workbuddy/memory/MEMORY.md:12` vs `:121` | 已就地更正为 0.87.1 | 该文件**已含更正标注**（Lead 已改）；根 MEMORY.md 需**上移**该标注而非复制旧值 | MEMORY.md |
| C3 | 根 `项目记忆.md:311` | 「本文件（根 `项目记忆.md`）仍是**唯一权威进度源**」 | **已作废**：进度权威源 = 根 `CHANGELOG.md`（+ `pipocket/docs/progress.md` 过程明细） | CHANGELOG.md（已写进初稿） |
| C4 | 根 `项目记忆.md:331-342`、`:379` | 「剩余验收项全部卡在同一个外部阻塞上（用户 API key）」 | **已解除**：ISSUE-022 核心外部阻塞 phase-39 解除；phase-64/76/81/84 分批覆盖在线回归 | CHANGELOG.md / MEMORY.md |
| C5 | `pipocket/docs/PRD.md:3-5` | 「依据：`docs/rpc-probe.md` 实测（**pi 0.85.1**）」+ 定位写「通过局域网 WebSocket 桥接操控电脑」 | 实际 **pi 0.87.1**；架构已由 §9 改为 **B1 纯本机**（PRD §1 自己也标了「已被 §9 取代」） | PROJECT.md（引用时标注 PRD 头部为历史） |
| C6 | `pipocket/docs/PRD.md:25` | `minSdk 26` | 实际 **minSdk 24**（`pipocket/docs/acceptance.md:99`、`pipocket/README.md`） | PROJECT.md |
| C7 | `pipocket/docs/progress.md:3` | 表头「当前代码基线：**phase-84**（2026-09-28）」 | 同文件 `:2235` 已有 **phase-86（v1.1.10/122）** ⇒ 表头过时 | CHANGELOG.md（以 phase-86 为准） |
| C8 | `pipocket/docs/acceptance.md:35` | 「当前资产 = **5**（pi 0.87.1）」 | 实际 **assetVersion 6**（phase-86，`progress.md:2259`/`:2323`）；`:109` 已写 6 ⇒ **同文件内部矛盾** | CHANGELOG.md / PROJECT.md |
| C9 | `.workbuddy/memory/MEMORY.md:57-58` | 「pi **没有 `/cd`**（内置斜杠命令 23 个）」 | 不矛盾但易误读：**App 有** `/cd`（`local_commands.dart`，本地命令） | MEMORY.md（初稿已写明区分） |
| C10 | `.workbuddy/memory/MEMORY.md:100` | 「`adb shell input text` 会把英文当拼音合成成中文」 | 真机现象，保留；但 phase-21 已实测「数字/英文候选通常首选就是原文」 | MEMORY.md（保留原表述） |
| C11 | `pipocket/docs/progress.md:10` | 「⚠️ 纪律漏项：phase-51~55 未在本表登记」 | **属实（主表未登记），但非「无记录」**：同文件 `:172-312` 有 phase-51~55 的 5 节真机验收记录 ⇒ **无需留 `[待核实]`** | CHANGELOG.md（如实写「主表漏登、验收记录另有」） |
| C12 | 根 `项目记忆.md:40-41` | 「另一台是 OPPO PMA110 … **未装 pipocket**，不是本项目目标机」 | **已过时**：OPPO 已是第二真机目标（phase-36 起移植，`pipocket/docs/acceptance.md:4`） | PROJECT.md / MEMORY.md |
| C13 | `.workbuddy/memory/MEMORY.md:124-127` | 「Bash 工具 coreutils 缺失；PowerShell 工具不回传 stdout」 | 2026-10-06 本会话实测：`bash`/`pwsh` 工具**均可用且正常回传 stdout**（旧 WorkBuddy 环境记录） | MEMORY.md（已加「已更正」） |
| C14 | `pipocket/docs/progress.md:3-9` | 表头自称「本轮发布版本 v1.1.7 / 119」 | 同文件 `:2239` 已是 **v1.1.10 / 122** ⇒ 表头停留在 phase-84 视角 | CHANGELOG.md（以 phase-86 为准） |
| C15 | `pipocket/docs/PRD.md:230-231` | 「ARM64 node 26.4.0 + **pi 0.85.1** RPC 在真机跑通」 | 属 phase-04 历史闸门结论（当时确为 0.85.1）；**当前 0.87.1** | PROJECT.md（引用时标注时点） |
| ~~C16~~ | ~~SPEC §3 源映射~~ | ~~列 `.workbuddy/memory/2026-09-20.md` 为 CHANGELOG 源~~ | **已复核：文件存在（39,028 B / 553 行），原判有误，本行撤回** | —（无改写动作） |

### 3.1 与 T1 `VERIFY-STALE.md` 的编号对照（可追溯性：auditor 的 S*/A-* 为准，我的 C* 作补充）

> T1 已落盘 v1 冻结版（`_scratch/standards-reorg/VERIFY-STALE.md`，S1–S7 + A-00~A-14 = 22 条）。
> **阶段二在根文档里引用 T1 编号**（S*/A-*），C* 仅作本 notes 的内部索引。

| T1 编号 | 我的 C* | 关系 | 落点 |
|---|---|---|---|
| **A-07** ★ | （我初稿的架构图**本身**就是错的） | **新增且最高价值**：README `:59-72` 的 `UI <-- WS/REST 127.0.0.1 --> BR` 是 v1 遗留，实际是 `Process.start` + stdin/stdout JSONL | **PROJECT.md §2 架构总览**（已按 A-07 重写，见 §2.1） |
| A-01 ★ | — | INDEX.md:205 记 ISSUE-072「未修」，实际已修 + 真机 PASS（phase-85，v1.1.8/120） | CHANGELOG.md（版本总表 v1.1.8 行 + 时间线 phase-85） |
| A-03 | — | `.workbuddy/memory/MEMORY.md:21` 版本停在 `com.pipocket.pipocket` / 1.0.0 | MEMORY.md（项目定位：双 flavor 包名 + v1.1.10/122） |
| A-05 | （我记作 assetVersion 演进链） | 当前 **6**；UI 规格底稿里的 **5** 是 phase-61~85 历史值 | CHANGELOG.md（演进链）+ PROJECT.md（技术栈表已写 6） |
| A-06 | — | `pipocket/app/README.md:40`「约 67MB」是 v1.1.8 口径；当前 73.7MB / 70.3MiB | PROJECT.md（技术栈构建行）+ CHANGELOG.md（发布口径） |
| A-08 | C5 / C15 | PRD `:3`、`:231` 与 `rpc-probe.md:3` 停在 pi 0.85.1 + Node v24.21.0 | PROJECT.md（引用时标时点） |
| A-09 | — | `_scratch/` 实测 **30,024 文件 / 42 顶层子目录**（SPEC 记 1865 已过时） | CHANGELOG.md / PROJECT.md（只写纪律，不抄数字；数字进 TODO.md） |
| A-12 | — | `ui-out.txt` 是**经用户确认保留**的一次性工具产物，非文档、不删 | PROJECT.md（如实描述，不下「该删」结论——遵 Lead 指示） |
| A-13 | — | `2026-09-20` / `2026-09-21` 两日**双源重叠**（根 `项目记忆.md` 与 `.workbuddy/memory/`） | CHANGELOG.md（去重：以根 `项目记忆.md` 为权威，`.workbuddy` 侧仅交叉核对） |
| A-14 | — | 版本归属**双口径**：观测版 v1.1.9/121 vs 交付版 v1.1.10/122 | CHANGELOG.md（版本总表 + 发布口径第 4 条） |
| A-02 | — | `progress.md:1946`（phase-84 段）记 F3「未修」未加「已被 phase-85 取代」 | CHANGELOG.md（phase-84 段标为历史快照） |
| A-00 | C7 / C14 | SPEC §4 的「停 phase-68/v1.0.6」与实测不符；表头实为 phase-84/v1.1.7 | CHANGELOG.md（以 phase-86/v1.1.10 为准） |
| S1 | C2 | 旧仓库路径（Lead 已更正；`_scratch/**` 残留属历史证据不改） | MEMORY.md（已含「已更正」） |
| S2 | C2 | pi 0.85.1 → 0.87.1（assetVersion 4 是升级当时值、6 是当前值） | MEMORY.md / CHANGELOG.md |
| S3 | C1 | `.workbuddy/memory/项目记忆.md` 不存在（幽灵文件） | MEMORY.md（源说明） |
| S4 | C7 / C14 | `progress.md:3` 表头 phase-84/v1.1.7 vs 后文 phase-86/v1.1.10 | CHANGELOG.md |
| S5 | C4 | 「待用户 key / 唯一外部阻塞」已分批解除 | CHANGELOG.md / MEMORY.md |
| S6 | — | `INDEX.md:113-114` 与 `:46` 自相矛盾（ISSUE-024） | CHANGELOG.md（如实写 phase-84 PASS） |
| S7 | C11 | phase-51~55「未在本表登记」口径：**acceptance.md §7~§11（`:233`/`:253`/`:270`/`:287`/`:299`）+ ISSUE-052~055 有台账** | CHANGELOG.md（如实写「主表漏登、验收台账另有」） |
| A-04 | — | 版本三处同步**已核对无漂移**（pubspec / app_version.dart / main.dart） | MEMORY.md（构建纪律：三处必须同步） |
| A-10 | — | ui-spec.md（v1 历史基线）vs `pipocket-ui-redesign/`（v2 现行）**非重复、已有取代声明** | PROJECT.md（文档体系可提一句） |
| A-11 | — | `archify-out/` 底稿采集于旧路径 + assetVersion 5 | 不属我 scope（PROJECT.md 仅在需要时标注） |

**我独有的补充（T1 未覆盖，供 auditor 追加到 ADDENDUM）**：
- **C6**：`pipocket/docs/PRD.md:25` 写 `minSdk 26`，实际 **minSdk 24**（`acceptance.md:99`）。
- **C12**：根 `项目记忆.md:40-41` 写 OPPO PMA110「未装 pipocket、不是本项目目标机」——实际已是第二真机目标（`acceptance.md:4`）。
- **C9/C10/C13**：三条「不是过时但需说明」的易误读项（pi 无 `/cd` vs App 有 `/cd`；`input text` 拼音合成；旧 WorkBuddy 工具环境记录）。
- **C16**：**已撤回**（见上表末行与 §0 自我更正）。


- `pipocket/docs/acceptance.md:35` 与 `:109` 的 assetVersion 冲突属**时点差**（`:35` 写于 phase-81 前，`:109` 写于 phase-86）⇒ 按 C8 处理为「以最新为准 + 标注」。
- `progress.md:25` 的「assetVersion 4」**不是错的**（phase-56 时点的真值）⇒ **不要改**，CHANGELOG 里写成演进链的一环。

---

## 4. 阶段二执行清单（T1 就绪后）

> **T1 v1 已落盘**（`_scratch/standards-reorg/VERIFY-STALE.md`，22 条，v1 冻结）。以下按 T1 编号执行。

1. 读 T1 `VERIFY-STALE.md`（**已读**）+ 其 ADDENDUM（若已新增）；把落在我 scope 的条目按 §3.1 对照表逐条落实，**0 遗漏**。
2. 写 `PROJECT.md`：誊 §2.1，重点落实 **A-07（架构图改正）**、A-05/A-06/A-08（版本与体积口径）、A-09/A-12（如实描述）、
   C6（minSdk 24）、C12（OPPO 是第二真机目标）、A-10（两代设计规格非重复）。
3. 写 `MEMORY.md`：誊 §2.2，落实 **A-03（双 flavor 包名 + v1.1.10/122）**、A-04（版本三处同步纪律）、
   S1/S2（已更正标注上移）、S3/C1（幽灵文件）、S5/C4（外部阻塞已解除）、C9/C10/C13；
   **确认「架构约定（改代码前必读）」节名逐字一致**（[AGENTS.md](AGENTS.md) §0 第 1 条引用它）。
4. 写 `CHANGELOG.md`：誊 §2.3，落实 **A-01（ISSUE-072 已修 PASS）**、A-02（phase-84 段标历史快照）、
   A-05（assetVersion 2→3→4→5→6 演进链）、A-13（两日双源去重，以根 `项目记忆.md` 为权威）、
   A-14（观测版 vs 交付版双口径）、S4/C7/C14（表头过时，以 phase-86/v1.1.10 为准）、S6（ISSUE-024）、
   S7/C11（phase-51~55 口径）；**确认「本文件是唯一权威进度源」声明在**（Lead 明确要求，对应 C3）。
5. 自检：三份均 ≤500 行、均含 `## 规范依据（standards.txt）`、互链可达、每条事实带 `（来源：…）`、
   过时项带 `> 已更正（2026-10-06）：…` 格式。
6. 回报 Lead：文件路径 + 行数 + **T1 条目落实对照表**（S*/A-* → 文档:行）。

---

## 5. 精简后内容保全证据（2026-10-06 追加，append-only）

> 触发：用户要求「按 standards 文风大幅精简，但**保留全部条目**」。
> 目的：把「0 缺失」从**自我声明**变成**可复核证据**——任何人可用同一清单重跑。
> 复核方式：把三份文档全文拼接后，对下表逐项做子串检索（`-like "*$k*"`）。

### 5.1 精简结果（±15% 区间验收）

| 文件 | 原 | 现 | 目标（±15%） | 压缩率 | 结果 |
|---|---|---|---|---|---|
| `PROJECT.md` | 229 | **158** | 140（119–161） | 31% | PASS |
| `MEMORY.md` | 197 | **149** | 130（110–150） | 24% | PASS |
| `CHANGELOG.md` | 183 | **137** | 120（102–138） | 25% | PASS |
| 合计 | 609 | **444** | 390 | 27% | PASS |

- 三份均 UTF-8 无 BOM；各含 **1 个精确标题** `## 规范依据（standards.txt）`；
  `MEMORY.md` 的 `## 3. 架构约定（改代码前必读）` **逐字保留**；全部相对链接可达；`pipocket` 零改动。
- **未达 Lead 估算的全项目 63%**（我三份 27%）。原因：这三份是**清单型**文档（一条事实一行），
  压缩空间只在措辞层；再压就丢条目，与用户「保留全部条目」硬约束冲突。Lead 已确认按每份 ±15% 验收。

### 5.2 关键项清单（**121 项**逐项检索，在三份文档中缺失 = 0）

> ⚠️ **本节经二次核验后更正**：初版把 127 个 token 全列在此并宣称「缺失 = 0」，但**自检发现 6 个 token
> 实际不在三份文档中**（见 §5.3）。为不留下不实声明，已把该 6 项移出本节。**当前列出的 121 项实测全部命中**
> （用 §5.4 脚本可复跑）。
> （这正是 [AGENTS.md](AGENTS.md) §5.3「没有证据不得写 PASS」的自我适用：**自检脚本两次推翻了我自己的结论**——
> 第一次抓出 5 项，第二次又抓出 ISSUE-060 / ISSUE-071。）
> 📌 为让 §5.4 的脚本能**只扫本节**，以下各项**不用反引号包裹**（反引号只出现在 §5.3 的登记表里）。

**commit 哈希（11）**：00c1932、5aa077a、9539fde、e3466d5、6718864、4cbd072、21913e5、f0b710b、984c265、e2655fe、450abf95

**T1 / issue 交叉引用（2）**：F-020、B9

**版本与体积（7）**：v1.1.10 / 122、v1.1.9 / 121、v1.1.8 / 120、v1.0.0、v1.1.0 / 112、73,747,214、73,735,398

**issue 编号（28）**：ISSUE-072、ISSUE-069、ISSUE-075、ISSUE-073、ISSUE-067、ISSUE-064、ISSUE-063、ISSUE-058、
ISSUE-056、ISSUE-052、ISSUE-051、ISSUE-050、ISSUE-049、ISSUE-048、ISSUE-047、ISSUE-044、ISSUE-032、ISSUE-031、
ISSUE-030、ISSUE-029、ISSUE-027、ISSUE-025、ISSUE-024、ISSUE-022、ISSUE-021、ISSUE-016、ISSUE-061、ISSUE-070

**产品标识（8）**：O8、npm 11.19.0、02888C1205441540、3B1647011PA00000、25053RP5CC、PMA110、com.pipocket.pipoc、com.pipocket.pipog

**phase 号（12）**：phase-01、phase-12、phase-20、phase-29、phase-42、phase-49、phase-51~55、phase-56、phase-84、phase-85、phase-86、phase-04

**体系与目录（8）**：唯一权威源、_scratch、archive/README.md、docs/architecture、.tools/qoder-credits、
node_modules-orphan-2026-10-06、archive/ui-out-2026-09-20.txt、已更正

**架构与组件（12）**：Process.start、libnode.so、--mode rpc、WS/REST、EngineService、SessionManager、SettingsManager、
WorkspaceManager、EngineForegroundService、local_commands.dart、workspace_manager.dart、cwdOverride

**验证陷阱与构建（20）**：input text、keyevent 4、uiautomator、flutter test、run-as、nativeLibraryDir、errno = 30、
jdk-22、pipocket-release.keystore、GRADLE_USER_HOME、pipocket-rel-build、robocopy、2m1s、assetVersion、
engine_manifest.json、24/24、run-logic-tests.ps1、check-engine-libs.dart、禁删、.gradle-home-b

**外部事实与配置（11）**：auth.json、models.json、settings.json、switch_session、prompt.images、PDF/Office、
defaultProjectTrust、kAppVersion、support.path、enterWorkspace、ui-spec.md

**节名（2）**：## 规范依据（standards.txt）、## 3. 架构约定（改代码前必读）

### 5.3 6 个「不在三份文档中」的项（如实登记，非隐瞒）

| 项 | 为何不在三份文档 | 事实去向 / 依据 |
|---|---|---|
| `58,585,838`（v1.0.6 体积） | 版本总表 v1.0.6 行只留要点，体积移出 | 原文在 `archive/docs-full-2026-10-06/CHANGELOG.md`；`acceptance.md:91` |
| `ISSUE-013` | 编号未逐字出现，事实以「设置页 42 项」保留 | `PROJECT.md` §5/§7；`archive/` 原文 |
| `ISSUE-012` | 编号未逐字出现，事实以「会话操作全量」保留 | `CHANGELOG.md` phase-16 行；`SessionManager` 行 |
| `ISSUE-060` | 修复要点并入 phase-65/66「ISSUE-059/060」（实测该串亦未逐字保留，事实以「引擎卡文案接真值 + compact 回执真数字」保留） | `CHANGELOG.md` v1.0.5 行；`archive/` 原文 |
| `ISSUE-071` | 要点并入「F1/F2 修复（ISSUE-070/071）」——但实测该串在精简后**未逐字保留**，事实以「F1/F2 修复」保留 | `CHANGELOG.md` v1.1.7 行；`archive/` 原文 |
| `VERIFY-STALE` | 我三份文档按 Lead 要求**不引用 T1 编号**（编号引用保留在 notes 与 CHANGELOG 口径叙述） | 本 notes §3.1 对照表；`_scratch/standards-reorg/VERIFY-STALE.md` |

> **我的自我更正（第二次）**：初版 §5.3 我写「`ISSUE-071` 实测命中，属清单重复列举」——**这句是错的**：
> 我凭记忆断言而没跑检索。二次核验显示它**确实不在**三份文档中。**教训**：即便在「登记缺失项」的诚实动作里，
> 也不能凭印象写判据；**每一个「命中/未命中」都必须来自实际检索输出**。

### 5.4 可重跑命令（供 T6 复核）

> 说明：§5.2 各项**不用反引号**，所以脚本直接按「**、」切分该节即可拿到 121 项；反引号只用于 §5.3 的登记表，
> 两者互不污染。

```powershell
$root='F:\workspace\pi-mobile'
# 1) 取 §5.2 的 121 项。
#    ⚠️ 三个坑（都已踩过）：① 分隔符是全角顿号 `、`（不是半角逗号）；
#    ② 不能把半角逗号也当分隔符（会把 73,747,214 切碎）；③ **类别会折行**——
#    必须先按「**类别（N）**：」切块，再把整块内的续行合并后切分。
$notes=[System.IO.File]::ReadAllText("$root\_scratch\standards-reorg\notes-scribe-core.md",[System.Text.UTF8Encoding]::new($false))
$sec52=($notes -split '### 5\.2')[1]; $sec52=($sec52 -split '### 5\.3')[0]
$blocks=@(); $cur=$null
foreach ($line in ($sec52 -split "`n")) {
  if ($line -match '^\*\*.+?\*\*：(.+)$') { if ($cur) { $blocks += $cur }; $cur = $Matches[1] }
  elseif ($cur -and $line.Trim() -ne '' -and $line -notmatch '^>') { $cur += ' ' + $line.Trim() }
}
if ($cur) { $blocks += $cur }
$items=@(); foreach ($b in $blocks) { $items += ($b -split '、') | ForEach-Object { $_.Trim() } | Where-Object { $_ } }
$items = $items | Sort-Object -Unique
# 2) 三份文档全文
$all=(@('PROJECT.md','MEMORY.md','CHANGELOG.md') | ForEach-Object {
  [System.IO.File]::ReadAllText("$root\$_",[System.Text.UTF8Encoding]::new($false)) }) -join "`n"
# 3) 逐项检索 + 反例自测
$miss=@(); foreach ($k in $items) { if ($all -notlike "*$k*") { $miss += $k } }
"清单项数 = $($items.Count)（应为 121）"
"缺失项   = $(if($miss.Count){$miss -join ' | '}else{'0 ✅'})"
foreach ($fake in @('ZZZ-NOT-A-REAL-ITEM-9999','ISSUE-999')) {
  if ($all -like "*$fake*") { "⚠️ 反例自测失败：假项被判为命中 ⇒ 脚本无效" } else { "反例自测 OK：$fake 被判为缺失" }
}
```

> ⚠️ **脚本踩过三次坑（全部如实记录；三次都是「会误报 PASS 的脚本」）**：
> ① 用 `-split '[、,]'` 但清单实际是全角顿号 `、` ⇒ 整行当 1 项、只切出 79 项，且「整行当然不在文档里」被
> 当成命中，**全部误判 PASS**；
> ② 把半角逗号也加进分隔符 ⇒ `73,747,214` 被切成 `73`/`214` 碎片；
> ③ **类别是折行的**（issue 编号占 3 行、验证陷阱占 3 行…）⇒ 逐行匹配只拿到首行，项数掉到 75。
> **最终版按「类别块」聚合续行再切分**，得 121 项且逐项命中，并带反例自测。
> **教训**：验证脚本必须先用**故意注入的假项**做负向对照——**一个永远返回 PASS 的脚本比没有脚本更危险**；
> 而且**脚本自身要先用已知答案的小样本自测**，别拿它直接去验最终结论。

### 5.5 `_scratch/` 打包提醒的落实情况（Lead 2026-10-06）

- 我三份文档里的 `_scratch/` 引用**全部是纯文本，不是 markdown 链接**（PROJECT.md 2 处、MEMORY.md 2 处、
  CHANGELOG.md 0 处）⇒ 打包成 `_scratch/archives/*.zip` **不会产生任何断链**，无需改动文本。
- 唯一被引用的具体路径 `_scratch/probe-cd-switch.mjs`（`MEMORY.md` §4）**实测仍存在**。
- Lead 提到的 `_scratch/README.md` 与 `_scratch/standards-reorg/` 均保持解包（实测存在）。
