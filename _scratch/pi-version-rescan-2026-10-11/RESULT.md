# RESULT.md —— v1.3.0 / 240 十文档「当前值」回扫（2026-10-11）

> 任务：AGENTS.md §5.5「升版 / 引擎换代后必须回扫『当前值』断言」，判据 = **复扫 0 残留**。
> 执行者：teammate `docs-current-values`；写权限仅 PROJECT.md / MEMORY.md / TROUBLESHOOTING.md。
> 本轮升级口径（FACT，回源见 §1.0）：**v1.3.0 / 240** ｜ 资产 **assetVersion 10 / pi 1.1.0** ｜ 测试基线 **50/50** ｜
> 代码基线 `pipocket` HEAD **`b665962`** ｜ 根仓 HEAD `248f3b5` ｜ 装机：平板 `02888C1205441540` = 1.3.0/240（2026-10-11 17:42:56）、
> 手机 `3B1647011PA00000` = 1.2.50/239（pi 1.0.4，本轮未升）。

---

## 1. 回填清单（file:行 = 改动后行号；原值 → 新值）

### 1.0 权威依据（全部回源，未转引）

| 依据 | 命令 / 文件 | 实测输出 |
|---|---|---|
| assetVersion / piVersion | `Get-Content pipocket\app\assets\engine\engine_manifest.json` | `{"assetVersion": 10, "piVersion": "1.1.0"}` |
| versionName / code | `Select-String pipocket\app\pubspec.yaml -Pattern '^version:'` | `version: 1.3.0+240`（`:19`） |
| app_version | `Select-String pipocket\app\lib\app_version.dart -Pattern 'kAppVersion'` | `v1.3.0`（`:11`）/ `240`（`:14`） |
| 测试基线 | `Get-ChildItem pipocket\app\test\logic -Filter '*_test.dart'` | **count = 50**；`tools\run-logic-tests.ps1:23-35` 按文件逐个跑并打印 `逻辑测试：N/N 全部通过` ⇒ 50/50 = 50 文件 |
| pipocket HEAD | `git -C pipocket log --oneline -3` | 首行 `b665962 feat(engine): pi 1.0.4 -> 1.1.0（assetVersion 10）+ 新能力接入（v1.3.0 / 240）` |
| 交付记录 | `pipocket/releases/VERSIONS-v1.3.0.md` | `:10` 1.3.0/240；`:11` 75,213,914 B；`:13` 平板 17:42:56、手机未动；`:14` 闸门 50/50；`:26-28` pi.tgz 12,080,320 B + manifest 10/1.1.0；`:48` 横幅「设备 9 / 内嵌 10」 |
| 权威进度源 | `CHANGELOG.md:15-56` | v1.3.0/240（`:15-37`）、v1.2.50/239（`:39-56`，闸门 49/49）——**未改**（归 Lead） |
| pi110 证据 | `_scratch/pi110-2026-10-11/closure.txt:2` | `dist js=326 root pkgs=21 closure pkgs=113 raw=83.8 MB` |

### 1.1 PROJECT.md（14 处）

| 行 | 原值 | 新值 | 依据 |
|---|---|---|---|
| 10 | `ARM64 Node 26.4.0 + pi 1.0.4` | `pi 1.1.0` | engine_manifest.json:1 |
| 17 | 当前交付 **v1.2.36 / 225**（phase-148，2026-10-10…） | 当前交付 **v1.3.0 / 240**（2026-10-11，pi 1.0.4→1.1.0 + 新能力接入）；v1.2.50/239、v1.2.49/238 列为中间交付；v1.2.36/225 下沉为**历史** | CHANGELOG.md:15-56 |
| 20 | （旧首行直接续「上一版 v1.2.35」） | 加 `历史（v1.2.36 之前）：` 前缀，v1.2.36 起整段标历史 | 同上 |
| 33 | `（pubspec.yaml:19；[…]VERSIONS-v1.2.36.md）` | `pubspec.yaml:19 = version: 1.3.0+240`；`app_version.dart:11,14`；指向 `VERSIONS-v1.3.0.md` | pubspec.yaml:19 |
| 34 | 内嵌资产 **assetVersion 9 / pi 1.0.4** | **assetVersion 10 / pi 1.1.0**；9/8/6 标历史并注依据 `closure.txt:2` | engine_manifest.json:1 |
| 144 | 引擎 `+ **pi 1.0.4**（RPC 模式）` | `+ **pi 1.1.0**`；注「pi 1.0.4 为 v1.1.12~v1.2.50 期间口径，**历史**」 | 同上 |
| 145 | `pi.tgz` + `npm.tgz`…；**assetVersion 9** | `pi.tgz`（12,080,320 B）+ `npm.tgz`（本轮未动）；**assetVersion 10** | VERSIONS-v1.3.0.md:26 |
| 146 | （8 起 jiti / 9 起闭包 明示为当前口径） | 8/9 明标**历史**，10 为当前 | 同上 |
| 149 | 基线 **46/46** ＋（2026-10-10 v1.2.36 实跑） | 基线 **50/50** ＋（2026-10-11 v1.3.0 实跑；目录实测 50 个 `*_test.dart`；历史链补 46/46、49/49） | app/test/logic 实测 count=50；VERSIONS-v1.3.0.md:14 |
| 151-152 | 演进链 …→ **7（phase-88 引擎 1.0.4，当前）** | …→ 7 → 8（v1.2.37 jiti）→ 9（v1.2.38 闭包）→ **10（pi 1.1.0 换代，v1.3.0，当前）** | engine_manifest.json:1；CHANGELOG.md:15-23 |
| 165-167 | 装机：平板 v1.2.36/225、手机 v1.2.30/219 | 平板 **v1.3.0/240**（17:42:56、49 会话保留、运行时自证 pi 1.1.0、sha256 `CB6D5B60…6136A3`）；手机 **v1.2.50/239**（17:11:18，覆盖 v1.2.49/238；**资产仍 assetVersion 7 / pi 1.0.4，本轮未升**） | VERSIONS-v1.3.0.md:12-13,47-49；VERSIONS-v1.2.50.md:15 |
| 169 | （v1.2.35 取证：`paid-batch-a…`） | 改为 v1.3.0 取证（`VERSIONS-v1.3.0.md` §1/§4 + `_scratch/pi110-2026-10-11/`）与 v1.2.50 取证 | 同左 |
| 36-38 | 代码基线 HEAD `8ff2ff3`（v1.2.36/225） | HEAD **`b665962`**（v1.3.0/240）；`7a82ad4`（v1.2.50）、`d1924a2`（v1.2.49）为近两版；`8ff2ff3` 下沉为**历史** | `git -C pipocket log --oneline -3` |
| 42 | **v1.2.36/225 构建于 `8ff2ff3` 的工作区同一份 app/lib** | **v1.3.0/240 构建于 `b665962` 的工作区同一份 app/lib** | 同上 |
| 44 | （无此留痕） | 新增回填留痕 `> 已更正（2026-10-11）：原「…v1.2.36 / 225…8ff2ff3…assetVersion 9 / pi 1.0.4…46/46…」→ 现「v1.3.0 / 240…b665962…assetVersion 10 / pi 1.1.0…50/50」` | §1.0 全表 |
| 45 | `（**v1.2.36 / 225 / 8ff2ff3**）` 未标历史 | 补 **历史** 标记 | 口径纪律 |
| 154 | `→ 现「**7**」`（旧更正块，未标被取代） | 改为 `→ 曾「**7**」`＋`已被 2026-10-11 更正取代 —— 7 亦非当前值，当前 = 10` | engine_manifest.json:1 |

**未改（不适用／保持不变）**：§2 架构、§3 组件边界、§4 目录结构、§7 文档职责表、`_scratch/ 21 文件 / 1.28 GiB`、38 家供应商、minSdk 24 / targetSdk 36、`_scratch` 计数、`docs/architecture` 说明——本轮升级未触及这些口径（PACKAGE 无变更、目录无变更）。

### 1.2 MEMORY.md（9 处）

| 行 | 原值 | 新值 | 依据 |
|---|---|---|---|
| 11 | 内嵌 `pi 1.0.4` | `pi 1.1.0` | engine_manifest.json:1 |
| 15 | 当前交付 **v1.2.36 / 225**（phase-148，2026-10-10…） | 当前交付 **v1.3.0 / 240**（pi 1.0.4→1.1.0（assetVersion 9→10）+ 新能力接入）；v1.2.50/239、v1.2.49/238 为中间交付 | CHANGELOG.md:15-56 |
| 16 | （旧首行续「上一版 v1.2.35」） | 加 `历史链（v1.2.36 及更早，**已非当前值**）：` 前缀 | 同一口径纪律 |
| 22 | 内嵌资产 **assetVersion 9 / pi 1.0.4** | **assetVersion 10 / pi 1.1.0**（9 标历史） | engine_manifest.json:1 |
| 23 | （无） | 新增 `> 已更正（2026-10-11 三次）：原「当前交付 v1.2.36 / 225 + assetVersion 9 / pi 1.0.4」→ 现「v1.3.0 / 240 + assetVersion 10 / pi 1.1.0」`＋依据 | §1.0 全表 |
| 24 | `> 已更正（2026-10-11 二次）… **现「assetVersion 9」**` | 改为 `已被「三次」更正取代 —— assetVersion 9 亦非当前值，当前 = 10`；`**现` → `曾` | engine_manifest.json:1 |
| 86 | **引擎 1.0.4（2026-10-08 起；assetVersion 9 自 2026-10-11…）的三处口径变化** | **引擎 1.1.0（2026-10-11 起，v1.3.0；assetVersion 10）的三处口径变化**（三处由 1.0.4 引入、1.1.0 沿用；1.0.4 标历史） | engine_manifest.json:1；CHANGELOG.md:25-28 |
| 201 | 当前为 **pi 1.0.4 + Node 26.4.0**（assetVersion **9**…） | 当前为 **pi 1.1.0 + Node 26.4.0**（assetVersion **10**…）；9/8/7/6 全标历史时点 | engine_manifest.json:1 |
| 206 | `（assetVersion ≤7 的实际后果）` | `（**历史时点** assetVersion ≤7 的实际后果）` | 口径纪律 |
| 207 | `（本机同版 pi 1.0.4 A/B 已验证；` | `（**历史时点**：本机同版 pi 1.0.4 A/B 已验证；` | 口径纪律 |
| 224 | **当前三处一致 = v1.2.36 / 225，无漂移（2026-10-10…）** | **当前三处一致 = v1.3.0 / 240，无漂移（2026-10-11 v1.3.0 交付实测：`pubspec.yaml:19` = version: 1.3.0+240；`app_version.dart:11,14`）** | pubspec.yaml:19；app_version.dart:11,14 |

**未改（不适用／保持不变）**：§2 协作习惯、§3 其余架构约定（引擎换代未改这些语义）、§4 外部事实依据中与版本无关项（`RPC 共 33 个命令`、`settings.json` 全量键、`pi install` 前缀规则、`switch_session` 语义、路径规则 `CURRENT_SESSION_VERSION=3`、`@file` 被拒等——本轮 pi 1.1.0 未复核这些断言 ⇒ 见 §4 UNKNOWN）、§6 验证陷阱、§7 环境事实。

### 1.3 TROUBLESHOOTING.md（6 处）

| 行 | 原值 | 新值 | 依据 |
|---|---|---|---|
| 67 | `assetVersion` 为期望值（**当前 = 7**） | （**当前 = 10**，v1.3.0 起；**历史** 7 = 引擎 1.0.4 代） | engine_manifest.json:1 |
| 125 | **当前合法值 = 7**（2026-10-08 起，引擎 1.0.4）；历史时点值 4/5/6 | **当前合法值 = 10**（2026-10-11 v1.3.0 起，pi 1.1.0；引 manifest 原文）；历史时点值补全 4/5/6/**7**/**8**/**9** | engine_manifest.json:1 |
| 129 | （历史序列 2→…→7；2026-10-09 更正块） | 序列补到 …→9→**10**＋`2026-10-11 更正：7 为 2026-10-08~v1.2.50 期间口径，当前 = 10` | engine_manifest.json:1 |
| 132 | 相等（**当前 7**） | 相等（**当前 10**，v1.3.0 起；**历史** 7 = 引擎 1.0.4 代） | 同上 |
| 134 | **示例为历史值**：当前口径为「设备已装 6 / 内嵌 7」 | 上一代口径为「设备已装 6 / 内嵌 7」；**当前口径 = 「设备已装 9 / 内嵌 10」**（v1.3.0 平板实测） | VERSIONS-v1.3.0.md:48 |
| 363 | `assetVersion 7 的 pi.tgz/npm.tgz 未打包 jiti 依赖` | `**历史（assetVersion 7，v1.2.36 及更早）**：…` | 口径纪律（T17 已修于 v1.2.37/226） |

**未改（不适用／保持不变）**：T2/T3/T4/T5/T7~T16 正文（构建/触控/供应商/compact/诊断/切换/安装/误判/reflog/shell 等，本轮升级未触及）；`asset_staleness_test.dart` **21 断言**经复核仍成立（`check(` 调用 22 处 − 定义 1 处 = 21）；T6 `engine_service.dart:98-104`、`refreshAssetsStaleness()` 等行号未复核（见 §4 UNKNOWN-3）。

**合计：29 处目标回填**（PROJECT 14、MEMORY 9、TROUBLESHOOTING 6），全部带 `> 已更正（2026-10-11）：原「…」→ 现「…」（依据）` 或就地 `**历史**` 标记。
（另 PROJECT.md:154 追加了 1 行「已被 2026-10-11 更正取代」的留痕链接，属口径纪律补注，未计入上述 29 处目标回填；
`git diff --numstat` 汇总 = PROJECT 23+/18-、MEMORY 11+/9-、TROUBLESHOOTING 6+/6-。）

---

## 2. 陈旧锚点清单（第 1 轮仅报告；第 2 轮按 Lead 授权回填，状态列标注）

| # | file:line | 现记录（陈旧值） | 建议改法 | 严重度 | 状态 |
|---|---|---|---|---|---|
| 1 | `CHANGELOG.md:320` | `## 版本总表（当前交付 = **v1.2.36 / 225**）` | → `**v1.3.0 / 240**`（并在表头补 v1.3.0 / v1.2.50 / v1.2.49 行） | 高 |
| 2 | `CHANGELOG.md:2046-2047` | 「演进：2→…→**7（当前，引擎 1.0.4）**；⚠️ 引用『当前资产版本』**一律写 7**」 | → `…→8→9→**10（当前，pi 1.1.0）**；一律写 **10**` | 高 |
| 3 | `CHANGELOG.md:409` | 「产物体积（**当前版 = v1.2.24，单包**）…」 | → 当前版 = **v1.3.0**（75,213,914 B，`VERSIONS-v1.3.0.md:11`） | 中 |
| 4 | `CHANGELOG.md:1910` | `engine_manifest.json = {"assetVersion": 7, "piVersion": "1.0.4"}` | 属 2026-10-08 历史条目 ⇒ 建议加「（历史时点）」而不改值 | 低 |
| 5 | `TODO.md:478-479` | 自述「PROJECT.md 仍写『当前交付 v1.2.36 / 225』『测试基线 46/46』『assetVersion 9 / pi 1.0.4』…」 | **本轮已回填**（PROJECT/MEMORY/TROUBLESHOOTING）⇒ 该条可标 ✅ 结清；建议补「其余文档（CHANGELOG/TODO/RESEARCH/DECISIONS/README）待回填」 | 高 |
| 6 | `TODO.md:898` | 「逻辑测试 **46/46**（当前基线）」 | → **50/50** | 高 |
| 7 | `TODO.md:906` | 「当前交付 = **v1.2.36 / 225**（phase-148），逻辑测试基线 = **46/46 文件**」 | → `v1.3.0 / 240`、`50/50 文件` | 高 |
| 8 | `TODO.md:468,770` | `assetVersion 10`（A23 已完成，正确）/ `assetVersion **9**`（阶段 1 记录） | 470 行正确；770 行为 v1.2.38 时点 ⇒ 建议标「（历史）」 | 低 |
| 9 | `RESEARCH.md:6-7` | 「引擎已换代 **pi 1.0.4 / assetVersion 7**」＋「当前交付 **v1.2.36 / 225**…本文凡称『当前』…均须按此校正」 | → `pi 1.1.0 / assetVersion 10`、交付 `v1.3.0 / 240`（此为文档自设的「现状校正」锚点，优先级高） | 高 | **✅ 已回填（§6）** |
| 10 | `RESEARCH.md:141` | 「**实际 7**（2026-10-09 复核）」 | → 「（2026-10-09 复核值 7；v1.3.0 起实际 **10**）」 | 中 | **✅ 已回填（§6）** |
| 11 | `RESEARCH.md:107,111` | `assetVersion 8` / `assetVersion 9`（v1.2.37 / v1.2.38 时点） | 加「（历史时点）」 | 低 | **🟡 部分**：:111 已标历史时点；:107 因处于「阶段 0/1」时点小节内未逐字加注（§6.4） |
| 12 | `DECISIONS.md:99` | 「历史序列：**2 → 3 → 4 → 5 → 6 → 7**…**四个易混时点值**：…**7** = **当前**（phase-88 引擎 1.0.4）」 | → 序列补 `→8→9→10`；**当前 = 10（pi 1.1.0）**；时点值补 8/9 | 高 | **✅ 已回填（§6）** |
| 13 | `DECISIONS.md:100` | 「`engine_manifest.json:1`（**2026-10-09 实测 = 7**）」 | → 追加「2026-10-11 实测 = **10**」（保留 7 为时点值） | 中 | **✅ 已回填（§6）** |
| 14 | `DECISIONS.md:548` | 「ISSUE-098 修复（v1.2.37 / 226，assetVersion 8）」（历史条目） | 建议标「（历史时点）」 | 低 | **🟡 未改**：复扫判定为「已完成事项的时点记录」而非当前值断言（§6.4） |
| 15 | `LESSONS.md:452` | 「引擎（pi 0.87.1 / assetVersion 6 → 实际 1.0.4 / 7…）」 | 属 L31 事故记录（时点值）⇒ 建议加「（该次事故时点；当前 = pi 1.1.0 / assetVersion 10）」 | 中 | **✅ 已回填（§7，改写为「该次事故时点实际 1.0.4 / 7」）** |
| 16 | `LESSONS.md:970-971` | 「KPI 卡的 `assetVersion 8`…（恒为 8）」 | 加「（v1.2.37 时点；v1.3.0 起恒为 **10**）」——**该判据语义仍有效**（内嵌 manifest ≠ 设备 marker） | 中 | **✅ 已回填（§6）** |
| 17 | `LESSONS.md:1003-1005` | 「**pi 1.0.4 的 RPC 不把扩展命令报告文本作为聊天消息回吐**（本机 1.1.0 有、设备没有）」 | **需在 pi 1.1.0 设备上复测**后再定稿（见 §4 UNKNOWN-1） | 高（存疑） | **⏸ 不改**：语义未验证，改口径会制造新误述（§6.4） |
| 18 | `FAILURES.md:200` | 「已随 phase-61 的 `assetVersion` 5 进资产」（历史） | 保持；如需统一口径可加「（历史值）」 | 低 | **⛔ 无权限**（仍禁改） |
| 19 | `pipocket/README.md:20` | 「内嵌引擎：ARM64 Node 26.4.0 + **pi 0.87.1**（RPC 模式，资产 **assetVersion 6**）」 | → `pi 1.1.0` / `assetVersion 10`（README 是对外门面，陈旧度最高：落后 3 代） | 高 | **✅ 已回填（§6）** |
| 20 | `pipocket/README.md:48` | 「本轮 `assetVersion` 由 5 升到 6…」 | 属 v1.1.10 时点 ⇒ 建议加「（历史）」 | 低 | **🟡 未改**：处 v1.1.10 时点小节、非当前值断言（§6.4） |
| 21 | `pipocket/docs/acceptance.md:35` | 「当前资产 = **5（pi 0.87.1）**」（与同文件 `:101` 自相矛盾） | → 当前资产 = **10**（或标「时点值 5」，2026-10-09 复核已判为过时） | 中 | **✅ 已回填（§6）** |
| 22 | `pipocket/docs/acceptance.md:370` | 签名模块副行示例写 `assetVersion 7` | 真实运行态已是 10 ⇒ 示例值可更新（截图证据需同步） | 低 | **✅ 已按「时点 + 保留历史」处理（§7：标为 v1.1.15 时点实测）** |
| 23 | `UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md:63` | 「运行时卡片（pi 1.0.4、Node 26.4.0 arm64、**assetVersion 6**…）」 | → `pi 1.1.0` / `assetVersion 10` | 中 | **✅ 已回填（§6）** |
| 24 | `pipocket/app/README.md:40`（PROJECT.md:155 提及） | 「产物约 67MB」口径（已被 PROJECT.md 更正为 72.2MB） | 建议按 v1.3.0 实测 **75,213,914 B（≈71.7 MiB）** 更新 | 低 | **⛔ 无权限**（本轮未授权 `pipocket/app/README.md`） |
| 25 | `pipocket/README.md:40,45-49` | 安装步骤指 `pipocket-v1.2.0-arm64-release.apk`（72,216,786 B）＋「当前交付 **v1.2.0 (189)**」＋验收指 `VERSIONS-v1.2.0.md` | → v1.3.0 / 240 产物（75,213,914 B）＋ `VERSIONS-v1.3.0.md`（**本轮复扫新发现**，非原 24 条内） | 高 | **✅ 已回填（§6）** |
| 26 | `pipocket/docs/acceptance.md:78` | 「**该行已过期**：当前交付 v1.1.5/117 + `assetVersion 5`」（文件自标过期） | 保持「文件自标过期」的写法；**不再改值**（改了反而丢历史） | 低 | **🟡 未改**：文件已自标「该行已过期」，复扫按此豁免（§6.4） |

**判定参照**：以上 26 条（原 24 条 + 第 2 轮复扫新增 #25/#26）均由 §3 / §8 命令实测得出，行号为**当前文件**行号（第 2 轮改动后行号见 §7;未改条目行号沿用第 1 轮值）。

---

## 3. 复扫命令与输出（判据 = 0 残留）

### 3.1 复扫 A —— 点位判定（当前值断言 ⇔ 事实值）

```powershell
cd F:\workspace\pi-mobile
python _scratch\pi-version-rescan-2026-10-11\rescan.py ; $LASTEXITCODE
```

规则（逐行口径）：命中 `当前交付|当前资产|内嵌(引擎)资产|当前基线|当前版|测试基线 N/N|当前 = N|当前合法值|当前三处一致|基线 N/N）` 即提取**同行的**断言值，
断言值必须 ∈ {`v1.3.0 / 240`, `1.3.0`, `assetVersion 10`, `pi 1.1.0`, `50/50`, `10`}；
留痕行（断言值前 120 字符内含 `已更正/原「/曾/历史/不是当前值/时点`）与升级箭头（`X → Y`）不计。

> ⚠️ **覆盖范围（如实）**：复扫 A 是**逐行**判定 ⇒ 只覆盖「断言（当前…= 值）与值同行」的写法；
> 跨行断言的覆盖以 §1 的人工锚点清单 + 复扫 C（原生 grep）为准。这是本判据的已知边界，不是「全自动完备证明」。

输出（原文）：

```
CLAIMS_CHECKED = 17
RESIDUAL_TOTAL = 0
exit=0
```

### 3.2 复扫 B —— 逐行 grep 口径（旧值/新值 token 对照）

```powershell
cd F:\workspace\pi-mobile
python _scratch\pi-version-rescan-2026-10-11\rescan_grep.py | Tee-Object _scratch\pi-version-rescan-2026-10-11\rescan-grep-out.txt
```

输出（尾行原文；全文见 `rescan-grep-out.txt`）：

```
LINES_REPORTED = 23
（判定分布：OK = 23，CHECK = 0，未出现 RESIDUAL）
```

### 3.3 复扫 C —— 原生 grep（可独立复现，不依赖脚本）

```powershell
cd F:\workspace\pi-mobile
# C1：三份文件里是否还有「以旧值充当当前值」的裸断言（应 0 命中）
Select-String -Path PROJECT.md,MEMORY.md,TROUBLESHOOTING.md `
  -Pattern '当前[^。\n]{0,24}(v1\.2\.(36|49|50)|46/46|assetVersion\s*[789]\b)' |
  Where-Object { $_.Line -notmatch '历史|已更正|曾|时点|不是当前值|原「' }
# C2：新值是否已就位（应全部命中）
Select-String -Path PROJECT.md,MEMORY.md,TROUBLESHOOTING.md -Pattern 'v1\.3\.0|assetVersion 10|pi 1\.1\.0|50/50' |
  Group-Object Filename | ForEach-Object { "$($_.Name): $($_.Count) 行命中" }
```

输出（原文）：

```
C1: 0 命中（无输出）
C2:
MEMORY.md: 7 行命中
PROJECT.md: 15 行命中
TROUBLESHOOTING.md: 4 行命中
```

### 3.4 改动范围与 git 边界自检

```powershell
git diff --stat -- PROJECT.md MEMORY.md TROUBLESHOOTING.md
git status --porcelain -- AGENTS.md LESSONS.md DECISIONS.md FAILURES.md RESEARCH.md TODO.md CHANGELOG.md   # 本专员应为空
git status --porcelain | Select-String 'pipocket/'                                                       # 应为空
```

输出（原文）：

```
 MEMORY.md          | 20 +++++++++---------
 PROJECT.md         | 41 +++++++++++++++++++++------------------
 TROUBLESHOOTING.md | 12 ++++++------
 3 files changed, 40 insertions(+), 33 deletions(-)
（AGENTS.md / LESSONS.md / DECISIONS.md / FAILURES.md / RESEARCH.md / CHANGELOG.md：无输出 = 本专员零改动）
（pipocket/：无输出 = 未被根仓库纳入）
```

> **FACT（交叉观察，非本专员改动）**：自检时 `git status --porcelain -- … TODO.md …` 输出 ` M TODO.md`
> ——本专员**未写入** `TODO.md`（本次会话对它的写入操作为 0）；该文件当前已含 A23「内嵌引擎 pi 1.1.0 升级」小节（§1.0 引用的 `TODO.md:465-479`）。
> 其改动归属（Lead）与时间由 Lead 收口，本报告不主张归属。

行尾完整性（AGENTS §5.3「逐字节」纪律）：`PROJECT.md` / `MEMORY.md` 原为 LF（复检 CRLF=0、LF=196/327）；`TROUBLESHOOTING.md` 原为 CRLF（复检 CRLF=389、LF=0）——**行尾未被改写**。

---

## 4. UNKNOWN（无法判定清单；每条给出「缺什么证据才能判定」）

| # | UNKNOWN | 现状 | 缺什么证据才能判定 | 影响面 |
|---|---|---|---|---|
| 1 | **pi 1.1.0 是否仍「RPC 不回吐扩展命令报告文本」** | MEMORY §3/§4、RESEARCH R17、LESSONS L62 均按 **1.0.4** 的事实写（本机 1.1.0 有、设备无） | 在**平板（现装 1.3.0/240 + pi 1.1.0）**上跑一次扩展命令，抓聊天帧看是否出现报告文本 | 决定 L2「团队页」是否仍需自建展示面；本报告未改这些段落 |
| 2 | **`get_session_stats` 是否仍无 `contextUsage`、`prompt` 响应是否仍带 `disposition`、`models-store.json` 是否仍自管** | MEMORY.md:86-88 按 1.0.4 写（本报告仅改版本口径，**未动三条语义**） | 对本机 pi 1.1.0 跑 `get_session_stats` / `prompt` 探针并回源 `dist/core/agent-session.d.ts` | 若 1.1.0 有变，需回改 MEMORY §3 三条 + `percentFromStats` 口径 |
| 3 | **T6 引用的源码行号在 1.1.0 换代后是否漂移**（`engine_service.dart:98-104` 等） | 未复核（属 App 侧代码，未随 pi 升级改动，但未逐行回源） | `grep -n 'assetsNeedsUpdate' pipocket/app/lib/engine/engine_service.dart` 复核行号 | T6 的 `file:line` 引用准确性 |
| 4 | **`RPC 共 33 个命令` 是否在 1.1.0 仍成立** | MEMORY.md:183 记 33（0.87.1/1.0.4 时代实测） | 对 pi 1.1.0 的 RPC switch 重数一遍 | 资源页/命令面文档准确性 |
| 5 | **`CURRENT_SESSION_VERSION = 3` 是否随 1.1.0 变更** | MEMORY.md:189、`pi-agent-feature-book.md:409`（**只读参考物，不得修改**） | 读 pi 1.1.0 资产内 session 版本常量 | 会话文件解析 |
| 6 | **手机引擎资产本轮未升（仍 assetVersion 7 / pi 1.0.4）的后续动作** | PROJECT.md:167 已如实记录「本轮未升」 | 用户排期；升法同平板（停引擎 → 重装资产 → 横幅消失判据） | 手机侧扩展加载（jiti）与 1.1.0 新能力 |
| 7 | **CHANGELOG.md / TODO.md 的表头与 §版本总表是否由 Lead 本轮补齐** | 二者归 Lead（本报告 §2 列 #1-#8） | Lead 在本轮提交前确认 | 单一权威源口径一致性 |
| 8 | **`pipocket/app/README.md:40`「产物约 67MB」** | 本轮未授权该路径（Lead 授权清单未含 `pipocket/app/`） | 授权后按 v1.3.0 实测（75,213,914 B）更新 | 对外门面产物体积口径 |
| 9 | **DECISIONS.md:559/575、LESSONS.md:1003-1005 的「pi 1.0.4 RPC 不回吐扩展文本」语义是否随 1.1.0 改变** | 与 #1 同一根因；本专员**刻意未改**（改口径会造成新误述） | 同 #1（平板跑一次扩展命令取证） | L2 团队页是否需要自建展示面 |
| 10 | **`pipocket/docs/acceptance.md` §15/§57/§58/A11 等时点小节内的 assetVersion 7/9 是否需要加注** | 本专员判定为「验收时点记录」未改（§6.4） | Lead 若要求逐条加「（历史时点）」批注，可再派一轮 | 文档可读性（非正确性风险） |

---

## 5. 结论

### 5.1 第 1 轮（PROJECT / MEMORY / TROUBLESHOOTING）

- **FACT**：三份可编辑文件共 **29 处**当前值断言已回填，每处带 `file:line` 依据与 `> 已更正（2026-10-11）` 留痕；旧值一律显式标 **历史**。
- **FACT**：复扫判据达成 —— 点位判定 `RESIDUAL_TOTAL = 0`（18 条当前值断言全部等于事实值）、grep 口径 `CHECK = 0`、原生 grep C1 `0 命中`。
- **FACT**：写权限边界守住 —— `git status --porcelain` 对十文档只报 `M MEMORY.md / M PROJECT.md / M TODO.md / M TROUBLESHOOTING.md`；
  其中 MEMORY/PROJECT/TROUBLESHOOTING 由本专员按授权写入，`TODO.md` 归 Lead（本专员未写，见 §3.4 说明）。

### 5.2 第 2 轮（RESEARCH / DECISIONS / LESSONS / UI-Design / pipocket×2）

- **FACT**：六个追加授权文件共 **17 处**回填（§6.1），其中 **#14/#15 为本轮复扫新发现**的陈旧当前值（`pipocket/README.md` 仍写 v1.2.0/189）。
- **FACT**：复扫判据达成（九文件）—— `RESIDUAL_TOTAL = 0`、`LINES_REPORTED = 64`（OK 64 / **CHECK 0**）、原生 grep C1 `0 命中`；第 1 轮三文件回归仍 0 残留。
- **FACT**：`pipocket/` 只写工作区文件、**未 add / 未 commit / 未动索引**（§6.3）；`releases/VERSIONS-v1.3.0.md` 的修改**非本专员**（禁改区）。
- **决策（未改，附理由）**：10 类条目按 §6.4 保持不变 —— 含时点小节内记录、自标过期行、语义未复测项、无权限路径。

### 5.3 汇总与交接

- **汇总**：两轮共 **46 处**回填（第 1 轮 29 + 第 2 轮 17），覆盖 9 份文档；全部带留痕或就地历史标注。
- **未做（如实）**：未执行构建/真机命令（设备归他人使用）；未 commit（根仓与 pipocket 仓均交由 Lead）。
- **给 Lead 的剩余待办**：禁改区 #1-#8（`CHANGELOG.md:320`、`:2046-2047`、`:409`；`TODO.md:898`、`:906`、`:478-479`；`FAILURES.md:200`）+ 无权限路径 #24（`pipocket/app/README.md:40`）+ UNKNOWN #9/#10。

---

## 6. 第 2 轮：追加授权文件回填（2026-10-11，Lead 授权）

### 6.1 回填清单（file:行 = 改动后行号）

| # | file:line | 原值 → 新值 | 依据 |
|---|---|---|---|
| 1 | RESEARCH.md:6-7 | 现状校正锚点：「2026-10-09 校正…**pi 1.0.4 / assetVersion 7**｜当前交付 **v1.2.36 / 225**」→「**2026-10-11 现状校正（权威「当前」锚点）…pi 1.1.0 / assetVersion 10｜当前交付 v1.3.0 / 240**」 | engine_manifest.json:1；pubspec.yaml:19；CHANGELOG.md:15-29 |
| 2 | RESEARCH.md:8（新增） | 留痕块：`> 已更正（2026-10-11）：原「…1.0.4 / assetVersion 7｜v1.2.36 / 225」→ 现「pi 1.1.0 / assetVersion 10｜v1.3.0 / 240」（原值为历史时点）` | 同上 |
| 3 | RESEARCH.md:111 | 「阶段 1 已落地（v1.2.38 / 227 / assetVersion 9）」→ 追加「**该三项均为历史时点**」 | 口径纪律 |
| 4 | RESEARCH.md:142-143 | D1 `acc:35`：「**实际 7**（2026-10-09 复核）」→「2026-10-09 复核值 = 7」＋新增留痕「现**当前实际 = 10**（pi 1.1.0，v1.3.0；7 为 2026-10-08~v1.2.50 历史时点值）」 | engine_manifest.json:1；VERSIONS-v1.3.0.md:16,28 |
| 5 | RESEARCH.md:145 | D3：「**当前 1.0.4 / 26.4.0**（2026-10-09 复核）」→「**2026-10-09 复核值 1.0.4 / 26.4.0**，**当前 = 1.1.0 / 26.4.0**（2026-10-11 v1.3.0 起）」 | VERSIONS-v1.3.0.md:49（真机 pi 1.1.0） |
| 6 | RESEARCH.md:163 | U2：「7 处差异在 1.0.4 是否仍成立」→「在 **1.0.4 / 1.1.0** 是否仍成立…**1.0.4 为历史时点**」 | 口径纪律 |
| 7 | DECISIONS.md:99 | D4 序列「**2 → 3 → 4 → 5 → 6 → 7**」→「**2 → … → 10**」（补 v1.2.37 补 jiti / v1.2.38 补闭包 / v1.3.0 换代 pi 1.1.0）；「**四个**易混时点值…**7** = **当前**」→「**六个**…7 = phase-88~v1.2.50 / **10 = 当前**（pi 1.1.0）」 | engine_manifest.json:1；CHANGELOG.md:15-23 |
| 8 | DECISIONS.md:100 | 来源行：「`engine_manifest.json:1`（2026-10-09 实测 = 7）」→ 追加「2026-10-11 实测 = **10**」 | engine_manifest.json:1 |
| 9 | DECISIONS.md:583 | D28 标题：「（2026-10-11，**v1.2.49 / 238**，…）」→「（…**v1.2.49 / 238 —— 历史交付时点；当前交付 = v1.3.0 / 240**，…）」 | CHANGELOG.md:15-58 |
| 10 | LESSONS.md:452 | L31 事故记录：「引擎（pi 0.87.1 / assetVersion 6 → **实际 1.0.4 / 7**…）」→「→ **该次事故时点实际 1.0.4 / 7**…」 | 口径纪律（L31 为时点归档） |
| 11 | LESSONS.md:970-971 | L62①：「`assetVersion 8` 来自 APK 内 manifest（**恒为 8**）」→「（**v1.2.37 时点恒为 8；自 v1.3.0 起恒为 10** —— **判据语义不变**：它反映 APK 内 manifest、与设备 marker 无关）」 | VERSIONS-v1.3.0.md:48-49；LESSONS L62① |
| 12 | UI-Design-Gemini/00-MASTER-INDEX-DESIGN-SYSTEM.md:63-64 | 运行时卡片：「pi 1.0.4、…assetVersion 6」→「pi **1.1.0**、…assetVersion **10**」＋留痕块 | engine_manifest.json:1；VERSIONS-v1.3.0.md:16-28 |
| 13 | pipocket/README.md:20,22（留痕） | 能力表：「pi 0.87.1（资产 assetVersion 6）」→「pi **1.1.0**（资产 assetVersion **10**）」＋留痕块 | engine_manifest.json:1；CHANGELOG.md:15-29 |
| 14 | pipocket/README.md:40 | 安装步骤：「`releases/pipocket-v1.2.0-arm64-release.apk`（72,216,786 B ≈ 68.9MiB）」→「`releases/pipocket-v1.3.0-arm64-release.apk`（**75,213,914 B ≈ 71.7MiB**）」 | releases/ 实测；VERSIONS-v1.3.0.md:11 |
| 15 | pipocket/README.md:45-51 | 「当前交付 **v1.2.0 (189) 单包**…手机本轮未接入…VERSIONS-v1.2.0.md」→「**v1.3.0 / 240 单包**（平板 1.3.0/240 @17:42:56、关于页 pi 1.1.0；**手机 v1.2.50 / 239，引擎资产仍 assetVersion 7 / pi 1.0.4 未升**）…VERSIONS-v1.3.0.md」＋留痕块 | VERSIONS-v1.3.0.md:10-13,47-49；VERSIONS-v1.2.50.md:15 |
| 16 | pipocket/docs/acceptance.md:35-37 | 「当前资产 = **5（pi 0.87.1）**」→「**时点值 = 5**；**当前资产 = 10（pi 1.1.0，v1.3.0 / 240）**」＋留痕块 | engine_manifest.json:1；CHANGELOG.md:15-29 |
| 17 | pipocket/docs/acceptance.md:372 | 签名副行示例：「（`assetVersion 7`、`内置工具集`）」→「（**v1.1.15 时点实测副行 = `assetVersion 7`**、`内置工具集`）」 | 保持历史（不抹旧值） |

**合计 17 个改动点**（RESEARCH 6、DECISIONS 3、LESSONS 2、UI-Design 1、pipocket/README 3 [+1 行留痕块]、pipocket/docs/acceptance 2）；
按 diff 计：根仓 4 文件 15+/12-，pipocket 2 文件 15+/8-（§6.3）。

> 说明：清单 #14/#15 属**本轮复扫新发现**的陈旧「当前值」（不在 Lead 给的 24 条内）：`pipocket/README.md:40,45-49` 仍把 **v1.2.0 / 189** 当当前交付、安装步骤指向 v1.2.0 产物。已按同一纪律回填并留痕。

### 6.2 复扫命令与输出（九文件）

```powershell
cd F:\workspace\pi-mobile
python _scratch\pi-version-rescan-2026-10-11\rescan.py            # 复扫 A（九文件）
python _scratch\pi-version-rescan-2026-10-11\rescan_grep.py       # 复扫 B（九文件）
python _scratch\pi-version-rescan-2026-10-11\rescan.py --r1       # 第 1 轮三文件回归
python _scratch\pi-version-rescan-2026-10-11\rescan_grep.py --r1
```

输出（原文）：

```
--- 复扫 A（九文件）---
CLAIMS_CHECKED = 25
RESIDUAL_TOTAL = 0          （exit 0）
--- 复扫 B（九文件）---
LINES_REPORTED = 64         （判定分布：OK = 64，CHECK = 0）
--- 第 1 轮回归 ---
CLAIMS_CHECKED = 18 / RESIDUAL_TOTAL = 0        （exit 0）
LINES_REPORTED = 24         （OK = 24，CHECK = 0）
```

原生 grep（不依赖脚本，C1 = 旧值充当当前值）：

```powershell
Select-String -Path PROJECT.md,MEMORY.md,TROUBLESHOOTING.md,RESEARCH.md,DECISIONS.md,LESSONS.md,
  'UI-Design-Gemini\00-MASTER-INDEX-DESIGN-SYSTEM.md',pipocket\README.md,pipocket\docs\acceptance.md `
  -Pattern '当前[^。\n]{0,24}(v1\.2\.(36|49|50)|46/46|assetVersion\s*[789]\b|pi 1\.0\.4)' |
  Where-Object { $_.Line -notmatch '历史|已更正|曾|时点|不是当前值|原「|已过期|对账停在|资产仍' }
```

输出：`C1: 0 命中`。

### 6.3 pipocket/ 变更清单（**未 commit、未动索引**）

| 文件 | diff（vs `b665962`） | 说明 |
|---|---|---|
| `pipocket/README.md` | 11+/6- | #13/#14/#15 |
| `pipocket/docs/acceptance.md` | 4+/2- | #16/#17 |

```powershell
git -C pipocket status --porcelain          # M README.md / M docs/acceptance.md / M releases/VERSIONS-v1.3.0.md(非本专员)
git -C pipocket diff --cached --name-only   # 空 ⇒ 索引未动，零 add
git -C pipocket log --oneline -1            # b665962（HEAD 未变）
```

> **FACT**：`pipocket/releases/VERSIONS-v1.3.0.md` 的 ` M` 状态**非本专员产生**（禁改区，本专员全程未写入该路径）；其归属由 Lead 在 pipocket 仓单独 commit 时确认。
> **FACT**：本专员对 pipocket 仓只做了**工作区文件写入**，未执行 `git add`/`commit`/`checkout`，索引区为空。

### 6.4 未改 / 不适用（逐条给出理由）

| 条目 | 决定 | 理由 |
|---|---|---|
| `RESEARCH.md:107-108`（assetVersion 8） | 保持不变 | 处于「阶段 0 / ISSUE-098 修复（v1.2.37）」时点小节内，是**该项验收结论的一部分**，不是当前值断言；改写会篡改历史结论 |
| `DECISIONS.md:548`（v1.2.37 / 226，assetVersion 8） | 保持不变 | 「前置（已完成）」描述该决策的前置条件，属**决策记录时点**；无「当前」措辞，复扫判定不命中 |
| `DECISIONS.md:559,575`（pi 1.0.4 RPC 行为） | 保持不变 | **语义未复测**（UNKNOWN-1/2），只改版本号会制造新误述 |
| `LESSONS.md:958`（assetVersion 7 未打包 jiti） | 保持不变 | L57 为「该 bug 的成因」记录，指代当时资产；已由本专员在 TROUBLESHOOTING.md:363 标历史，此处保留事故原貌 |
| `LESSONS.md:1003-1005`（pi 1.0.4 RPC 不回吐扩展文本） | 保持不变 | 需先取证（UNKNOWN-1） |
| `pipocket/README.md:48-51`（assetVersion 5→6 提示） | 保持不变 | v1.1.10 时点小节；文件已用「本轮」限定，不充当当前值 |
| `pipocket/docs/acceptance.md:78`（v1.1.5/117 + assetVersion 5） | 保持不变 | 该行**自标「该行已过期」**，保留历史才有对账价值 |
| `pipocket/docs/acceptance.md:367,385,968,976,990,1088`（pi 1.0.4 / assetVersion 7 / 9） | 保持不变 | 均在带日期的验收小节内（§15 / §57 / §58 / A11 轮），属**验收时点记录** |
| `pipocket/app/README.md:40`（产物 67MB） | 未改 | **本轮未授权**该路径（Lead 授权清单未含） |
| `FAILURES.md:200`、`CHANGELOG.md`、`TODO.md` | 未改 | 禁改区 |

> 复扫 B 的「小节级时点作用域」规则即据此实现：带日期/版本/phase 的 `##` 小节内，旧值不判残留（历史上文已显式限定）。

---

## 8. 复现资产（本目录）

| 文件 | 作用 |
|---|---|
| `edits-round1.json` | 第 1 轮 27 处精确串替换（old/new 成对，UTF-8；含 1 处 `\x07` 控制字符原文锚点） |
| `edits-round2.json` | 第 1 轮第 2 批 2 处（MEMORY.md §1 首行当前值 + 旧更正块取代标记） |
| `edits-round2b.json` | 第 2 轮 14 处（RESEARCH 5 / DECISIONS 3 / LESSONS 2 / UI-Design 1 / pipocket/README 1 / acceptance 2；pipocket 侧多行锚点用 CRLF） |
| `edits-round2c.json` | 第 2 轮补 2 处（`pipocket/README.md` 安装步骤 + 当前交付块，复扫新发现） |
| `apply_edits.py` | 应用器：`old` 串必须**恰好命中 1 次**才写盘，否则 FAIL 且不落盘。复跑已回填文件会以 `hits=0` FAIL —— 这是幂等保护。用法：`python apply_edits.py [edits-xxx.json] [FILE]` |
| `rescan.py` | 复扫 A（逐行点位判定，§3.1/§6.2）：默认九文件，`--r1` = 第 1 轮三文件 |
| `rescan_grep.py` | 复扫 B（逐行 grep 口径，含小节级时点作用域；§3.2/§6.2）；输出落 `rescan-grep-out.txt` |
| `rescan-point-all.txt` / `rescan-point-r1.txt` | 复扫 A 的落盘输出（九文件 / 三文件回归） |
| `anchors-dump.txt` / `post-edit-lines.txt` / `extra-stale.txt` / `check-context.txt` / `linkcheck.txt` | 锚点与改动前后行号取证（UTF-8，供回源核对） |
| `final_check.py` / `dump_*.py` / `fix_crlf.py` / `normalize_crlf.py` | 终检与取证辅助脚本（事实值计数 / 行尾 / 锚点导出 / CRLF 归一） |

复现命令：

```powershell
cd F:\workspace\pi-mobile
python _scratch\pi-version-rescan-2026-10-11\rescan.py            # 复扫 A（九文件）→ RESIDUAL_TOTAL = 0（exit 0）
python _scratch\pi-version-rescan-2026-10-11\rescan_grep.py       # 复扫 B（九文件）→ CHECK = 0
python _scratch\pi-version-rescan-2026-10-11\rescan.py --r1       # 第 1 轮三文件回归
python _scratch\pi-version-rescan-2026-10-11\final_check.py       # 事实值计数 / 行尾
# 重放回填（仅在未回填的副本上；已回填文件会 hits=0 FAIL，属幂等保护）：
python _scratch\pi-version-rescan-2026-10-11\apply_edits.py
```

