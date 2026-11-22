# VERIFY-STALE — 过时 / 矛盾记录清单（T1 主交付）

> 状态：**v1 冻结（2026-10-06）**——三位写作者以本版为执行依据；后续新增一律进 VERIFY-STALE-ADDENDUM.md，不修改本版。
> 审计人：auditor（task-1）｜首版落盘：2026-10-06 ｜ 条数：S1–S7 复核（7 条）+ 扩展 A-00 ~ A-14（15 条）= **22 条**（≥15 条验收线已过）；冻结后新增 6 条见 [VERIFY-STALE-ADDENDUM.md](VERIFY-STALE-ADDENDUM.md)（A-15 ~ A-20）
> 用途：十文档写作的**硬前置**。writers 直接按每条「建议改写文本」落到对应文档，并加 `> 已更正（2026-10-06）：…` 标注（SPEC §2 硬约束 4）。
> 纪律：只读审计，未修改任何被审计文件；不虚构 commit / issue / 行号。无法定案者标 `[待核实]` 并写明缺什么证据。
> 检索方法见同目录 [notes-audit.md](notes-audit.md)。

## 0. 最新事实基线（一致性抽查的统一锚点）

| 事实 | 当前值 | 依据 |
|---|---|---|
| 工作区根 | `F:\workspace\pi-mobile` | 本次会话工作目录；仓库在 `pipocket/` 下，**不在 workspace 根** |
| 内嵌引擎 | Node **26.4.0** + pi **0.87.1**，资产 **assetVersion 6** | `pipocket/app/assets/engine/engine_manifest.json:1` = `{"assetVersion": 6, "piVersion": "0.87.1"}` |
| 交付版本 | **v1.1.10 / 122**（双 flavor PiPoC / PiPoG） | `pipocket/app/pubspec.yaml:19` = `version: 1.1.10+122`；`pipocket/docs/progress.md:2239-2240` |
| 签名 | `450abf95…10b556` | `pipocket/docs/acceptance.md:99` |
| 最新 phase | **phase-86**（2026-09-29） | `pipocket/docs/progress.md:2235` |
| 包名 | `com.pipocket.pipoc` / `com.pipocket.pipog` | `pipocket/README.md:8-9`；`pipocket/docs/acceptance.md:99` |
| 真机 | 平板 Xiaomi Pad 7S Pro `02888C1205441540`；手机 OPPO PMA110 `3B1647011PA00000` | `.workbuddy/memory/MEMORY.md:14,20`；`pipocket/docs/acceptance.md:99` |

---

## 1. SPEC §4 初判 S1–S7 复核判定

| # | 判定 | 一句话结论 |
|---|---|---|
| S1 | **证实（且已被 Lead 更正）** | 旧路径 `F:\workspace\pi mobile glm53flash\pipocket` 已不存在；现为 `F:\workspace\pi-mobile\pipocket`。`.workbuddy/memory/MEMORY.md` 已改，**但旧路径仍残留在 `_scratch/**` 证据文件里**（历史证据，不改） |
| S2 | **证实（且已被 Lead 更正）** | 内嵌 pi 已是 **0.87.1**（assetVersion 6）；0.85.1 是历史值。**唯一残留过时项 = 根 `项目记忆.md:123`**（历史日志，按纪律保留但需标注） |
| S3 | **证实** | `.workbuddy/memory/项目记忆.md` **不存在**（该目录只有 `MEMORY.md`/`2026-09-20.md`/`2026-09-21.md`）⇒「同内容副本」是错记 |
| S4 | **证实（但 SPEC 描述的数字已过时，必须修正）** | 表头自述 phase-84/v1.1.7，后文已有 phase-86/v1.1.10 ⇒ 文件内自相矛盾。**SPEC 写的「停 phase-68 / v1.0.6」与实测不符，不得照抄**（见 A-00） |
| S5 | **证实** | `fork/compact/steer` 与 ISSUE-024 的「待用户 key」均已于 phase-64/76/81/84 解除 |
| S6 | **证实（文件内自相矛盾）** | `INDEX.md:113-114` 记 ISSUE-024「状态不明」，同文件 `:46` 记 phase-84 真 key 回归 **PASS** |
| S7 | **部分证实（表述需修正）** | `progress.md:10` 自述 phase-51~55「未在本表登记」属实（里程碑表只到 phase-59 且无 51~55 行），**但它们并非无记录**：`acceptance.md:253/270/287/299` 与 `ISSUE-052~055.md:1` 均有完整 PASS 台账 ⇒ 是「本表漏登记」而非「全项目无记录」 |

---

## 2. 记录清单（每条 5 字段：位置 / 现记录 / 实际 / 判定依据 / 建议改写文本）

### S1 — 仓库路径写成旧名（已更正，登记备查）

- **位置**：`.workbuddy/memory/MEMORY.md:8`（原始过时记录）；残留：`_scratch/archify-facts.md:3`、`_scratch/ph_report.md:5`、`_scratch/ph_verify.md:4`、`_scratch/tb81/commit-plan/COMMIT-PLAN.md:10,35`
- **现记录**：`仓库 F:\workspace\pi mobile glm53flash\pipocket`
- **实际**：仓库路径为 **`F:\workspace\pi-mobile\pipocket`**；`F:\workspace\pi-mobile-glm53flash\` 是**同一目录的旧名**（已改名），旧路径现已不存在
- **判定依据**：`.workbuddy/memory/MEMORY.md:13`（已改为 `F:\workspace\pi-mobile\pipocket`）、`:18-19` 的「已更正（2026-10-06）」块；本次审计 `glob`/`read` 均在 `F:\workspace\pi-mobile\` 下命中实际文件
- **建议改写文本**：`仓库根为 F:\workspace\pi-mobile\pipocket（git 仓库在 pipocket/ 下，不在工作区根）。历史上曾用目录名 F:\workspace\pi-mobile-glm53flash，该名已废弃；_scratch/ 内的旧路径属历史证据，保持原样不改。`
- **判定**：**证实**（Lead 已在 T5 更正；writers 不要再引用旧路径）

### S2 — 内嵌 pi 版本 0.85.1 → 0.87.1（已更正，登记备查）

- **位置**：`.workbuddy/memory/MEMORY.md:7,121`（原始）；残留：根 `项目记忆.md:123`、`_scratch/install-new.md:13`、`pipocket/docs/rpc-probe.md:3`
- **现记录**：`pi 0.85.1`
- **实际**：内嵌 pi = **0.87.1**（phase-56 升级 0.85.1→0.87.1；**当时** assetVersion 4，**当前** assetVersion **6**）
- **判定依据**：`pipocket/app/assets/engine/engine_manifest.json:1`（`{"assetVersion": 6, "piVersion": "0.87.1"}`）；`pipocket/docs/progress.md:25`（phase-56，commit `4cbd072`）；`pipocket/README.md:21`
- **建议改写文本**：`内嵌引擎为 pi 0.87.1 + Node 26.4.0，资产 assetVersion 6（2026-09-24 phase-56 由 0.85.1 升级；assetVersion 4 是升级当时的值，6 才是当前值，勿混用）。`
- **判定**：**证实**（注意 assetVersion 4 与 6 是两个不同时间点的值）

### S3 — 不存在的「同内容副本」

- **位置**：根 `项目记忆.md:111-112`
- **现记录**：`项目记忆统一写根目录这份 项目记忆.md… .workbuddy\memory\项目记忆.md 是同内容副本，可忽略/删除。`
- **实际**：`.workbuddy/memory/项目记忆.md` **不存在**；该目录实际只有 `MEMORY.md`（长期记忆）与 `2026-09-20.md` / `2026-09-21.md`（当日日志）
- **判定依据**：本次审计 `glob .workbuddy/**/*` 返回恰 3 个文件：`.workbuddy/memory/MEMORY.md`、`.workbuddy/memory/2026-09-20.md`、`.workbuddy/memory/2026-09-21.md`；另 `.workbuddy/memory/MEMORY.md:1` 标题为「MEMORY.md（PiPocket 项目长期记忆 · 已降级为历史副本）」
- **建议改写文本**：`长期记忆原写在 .workbuddy/memory/MEMORY.md（现降级为历史副本，权威内容迁至工作区根 MEMORY.md）。历史上曾误记「.workbuddy\memory\项目记忆.md 是同内容副本」，该文件并不存在。`
- **判定**：**证实**

### S4 — progress.md 表头落后于自身后文

- **位置**：`pipocket/docs/progress.md:3`（表头）vs `:2235`（后文最新段）
- **现记录**：`> 当前代码基线：**phase-84（平板侧，2026-09-28）**…本轮发布版本 **v1.1.7 / 119**`
- **实际**：最新 phase = **phase-86**（2026-09-29），交付版本 **v1.1.10 / 122**
- **判定依据**：`pipocket/docs/progress.md:2235`（`## phase-86（… v1.1.10/122）`）、`:2239-2240`（`v1.1.10 / 122` 两包体积与 sha256）；`pipocket/app/pubspec.yaml:19`
- **建议改写文本**：`> 当前代码基线：**phase-86（2026-09-29）**；本轮交付 **v1.1.10 / 122**（pipoc 73,747,214 B / pipog 73,735,398 B，同签名 450abf95…10b556）。phase-84/v1.1.7 为上一轮基线。`
- **判定**：**证实**

### A-00 — SPEC 自身对 S4 的描述已过时（防止 writers 照抄错数字）

- **位置**：`_scratch/standards-reorg/00-SPEC.md:87`（S4 行）
- **现记录**：`pipocket/docs/progress.md:9 表头长期停 phase-68 / v1.0.6`
- **实际**：`progress.md:9` 的原文是「⚠️ 本行长期停在 phase-68 / v1.0.6（phase-69~80 未回填，属历史纪律漏项）——以本表各 phase 段与 git log 为准」⇒ **这是 progress.md 的一条自我更正注释，不是「当前表头」**。表头在第 3-6 行，写的是 phase-84 / v1.1.7；最新段是 phase-86 / v1.1.10
- **判定依据**：`pipocket/docs/progress.md:3-6`（表头原文）、`:9`（该条注释原文）、`:2235`（phase-86 段）
- **建议改写文本**：`progress.md 头部自述与后文不一致：第 3-6 行表头写 phase-84 / v1.1.7，第 9-10 行另有两条「历史纪律漏项」自注（原表曾长期停 phase-68/v1.0.6；phase-51~55 未在本表登记），而文件末尾已到 phase-86 / v1.1.10。引用时一律以 phase-86 / v1.1.10 为当前基线。`
- **判定**：**证实**（SPEC 描述与文件实际不符）

### S5 — 「待用户 key / 唯一外部阻塞」已解除

- **位置**：根 `项目记忆.md:342`、`:1073`；`pipocket/docs/progress.md:18`、`:47`
- **现记录**：`标注当前唯一外部阻塞` / `O4 在线回归待用户 key（fork/compact/steer + steering/followUp）` / `余项为 fork·compact·steer 在线回归，待用户 key`
- **实际**：该阻塞**已解除**：ISSUE-012 的 fork/compact/steer 与 ISSUE-013 的 steering/followUp 共 6 项已由 phase-64（平板）与 phase-76/81（手机）分批完成；ISSUE-024 真 key 回归已于 phase-84 平板真机 **PASS**；INDEX 侧已有更正注（`INDEX.md:110-114`）
- **判定依据**：`pipocket/issues/INDEX.md:46`（`✅ 真 key 回归 PASS（2026-09-28 phase-84 平板真机，v1.1.6/118）`）、`:112-114`（6 项已由 phase-64/76/81 完成）；`pipocket/docs/progress.md:1891`（task-7 K2 PASS）
- **建议改写文本**：`历史上曾把「等用户 API key」记为唯一外部阻塞；该阻塞已分批解除（fork/compact/steer 与 steering/followUp 由 phase-64/76/81 完成；ISSUE-024 真 key 回归于 phase-84 平板真机 PASS）。当前无「唯一外部阻塞」，开放项见 TODO.md。`
- **判定**：**证实**

### S6 — INDEX.md 内部自相矛盾（ISSUE-024）

- **位置**：`pipocket/issues/INDEX.md:113-114` vs 同文件 `:46`
- **现记录**：`ISSUE-024 自身的真 key 回归仍**状态不明**——设备当前凭证只有 opencode-go（已配置 1 家）…见 issues/INDEX.md:46`
- **实际**：ISSUE-024 真 key 回归**已 PASS**：phase-84 平板真机、v1.1.6/118，设备已录 3 家凭证（`opencode-go` / `deepseek` / `moonshotai-cn`），`moonshotai-cn/kimi-k2.6` 发最小消息回复 `OK`（8.5s，无 401）
- **判定依据**：`pipocket/issues/INDEX.md:46`（同一文件内的 PASS 记录，含证据 `_scratch/tb81/evidence2/TASK7_REPORT.md` K2）；`pipocket/docs/progress.md:1891`；`pipocket/docs/progress.md:1749` 已自行登记该矛盾（F4）
- **建议改写文本**：`ISSUE-024 真 key 回归已于 2026-09-28 phase-84 平板真机 PASS（v1.1.6/118，设备 3 家凭证，moonshotai-cn/kimi-k2.6 回复 OK、无 401）。第 113-114 行旧记「状态不明」作废。`
- **判定**：**证实**（文件内矛盾，以 phase-84 证据为准）

### S7 — phase-51~55「未登记」的准确口径

- **位置**：`pipocket/docs/progress.md:10`
- **现记录**：`⚠️ 纪律漏项：phase-51~55（设备端 Kotlin/Gradle/Compose，ISSUE-052~055）未在本表登记，仅 git log 与 issues 有记录。`
- **实际**：该自注**基本属实但漏说了 acceptance.md**——phase-51~55 在 `docs/acceptance.md` §8~§11 有完整逐条 PASS 台账，且 `ISSUE-052~055.md` 标题即标注 phase 号；缺的只是 progress.md **顶部里程碑表**的 51~55 行（该表只列到第 11 行 = phase-57/58/59）
- **判定依据**：`pipocket/docs/acceptance.md:251`（`Kotlin 与 Java lambda 限制已于 phase-51 解除，见 §8`）、`:253`（§8 ISSUE-052 / phase-51）、`:270`（§9 ISSUE-053 / phase-52）、`:287`（§10 ISSUE-054 / phase-53）、`:299`（§11 ISSUE-055 / phase-54）；`pipocket/issues/ISSUE-052.md:1`、`ISSUE-053.md:1`、`ISSUE-054.md:1`、`ISSUE-055.md:1,35`（phase-55 产品化）
- **建议改写文本**：`phase-51~55（设备端 Kotlin / Gradle 探针 / Gradle 产品化 / Compose 探针 / Compose 产品化，ISSUE-052~055）未登记在 progress.md 顶部里程碑表，但其验收台账完整保留在 docs/acceptance.md §8~§11 与 issues/ISSUE-052~055.md（均 PASS）。`
- **判定**：**部分证实**（「未在本表登记」为真；「仅 git log 与 issues 有记录」不准确，acceptance.md 亦有）

---

## 3. 扩展记录（A-01 起）

### A-01 — INDEX.md 记 ISSUE-072「未修」，实际已修 + 真机 PASS ★最高价值

- **位置**：`pipocket/issues/INDEX.md:205`
- **现记录**：`| ISSUE-072 | 聊天页统计条是独立 SP 读方… | ⚠️ **未修**（登记类）…`
- **实际**：ISSUE-072（F3）**已修并真机 PASS**（2026-09-29 phase-85，v1.1.8/120）：`app/lib/chat_page.dart` **+38/−4**，统计条改为订阅共享 `engineSelfTestReceipt` + 32 字符截断；七条判据全 PASS；phase-86（v1.1.10/122）复验「不回归」
- **判定依据**：`pipocket/docs/acceptance.md:225`（`| O15 | … | ✅ **已修并真机 PASS（2026-09-29 phase-85，v1.1.8/120）**`）；`pipocket/issues/ISSUE-072.md:1,126-127`（v1.1.8/120 装机、rail `v1.1.8`）；`pipocket/docs/progress.md:2057-2058,2070-2077`（F3 落地 + 七条判据）；`pipocket/releases/VERSIONS-v1.1.10.md:57`（三处自检回执同为 `上次自检 1.7s ✓`，ISSUE-072 不回归）
- **建议改写文本**：`ISSUE-072（F3）已修并真机 PASS（2026-09-29 phase-85，v1.1.8/120；chat_page.dart +38/−4，统计条改订阅共享 engineSelfTestReceipt + 32 字符截断，七条判据全 PASS），v1.1.10/122 复验不回归。原「未修（登记类）」作废。`
- **判定**：**证实**（INDEX.md 与 acceptance.md / ISSUE-072.md / progress.md 三方矛盾，以已修 PASS 为准）

### A-02 — progress.md 文件内 F3 三处口径不一致

- **位置**：`pipocket/docs/progress.md:1946` vs `:2057`、`:2077`
- **现记录**：`| **F3** | 聊天页统计条是独立 SP 读方… | ⚠️ **未修**（文件归手机侧） | ISSUE-072 |`（phase-84 段）
- **实际**：同一文件 phase-85 段已记录 F3 **落地 + 七条判据全 PASS**（`:2057` 起），且 phase-86 段确认不回归。`:1946` 是 phase-84 时点的历史快照，**未加「已被 phase-85 取代」标注**，与 A-01 同源
- **判定依据**：`pipocket/docs/progress.md:1946`、`:2057-2058`、`:2070-2077`、`:2232`
- **建议改写文本**：`| **F3** | 聊天页统计条是独立 SP 读方 | ✅ **已修 + 真机 PASS（phase-85，v1.1.8/120）**，见本文件 phase-85 段；本行为 phase-84 时点历史快照 | ISSUE-072 |`
- **判定**：**证实**

### A-03 — `.workbuddy/memory/MEMORY.md:21` 版本号停在 1.0.0

- **位置**：`.workbuddy/memory/MEMORY.md:21`
- **现记录**：`package com.pipocket.pipocket，versionName 1.0.0，minSdk 24 / targetSdk 36。`
- **实际**：当前交付 **v1.1.10 / 122**，且 **v2 起已是双 flavor 双包名**：`com.pipocket.pipoc` / `com.pipocket.pipog`（单包名 `com.pipocket.pipocket` 是 v1 时代事实）
- **判定依据**：`pipocket/app/pubspec.yaml:19`（`version: 1.1.10+122`）；`pipocket/README.md:8-9`（两个包名与 flavor）；`pipocket/docs/acceptance.md:99`（`com.pipocket.pipoc`/`pipog`，versionCode 122 / versionName 1.1.10）
- **建议改写文本**：`包名（v2 起双 flavor）：com.pipocket.pipoc（PiPoC 暖白）/ com.pipocket.pipog（PiPoG 深色）；当前交付 v1.1.10 (122)，minSdk 24 / targetSdk 36。v1 时代的单包名 com.pipocket.pipocket 与 versionName 1.0.0 已作废。`
- **判定**：**证实**

### A-04 — 版本三处源码同步（核对结论：无漂移，SPEC/Lead 关注点证伪）

- **位置**：`pipocket/app/pubspec.yaml:19`、`pipocket/app/lib/app_version.dart:11,14`、`pipocket/app/lib/main.dart:198`
- **现记录**：`version: 1.1.10+122` / `const String kAppVersion = 'v1.1.10'; const int kAppVersionCode = 122;` / `static const _version = kAppVersion;`
- **实际**：**三处完全一致，无源码间矛盾**（Lead 提示的「若否即为源码间矛盾」经核对为**否**）。`main.dart` 不再硬编码，改为引用 `kAppVersion`
- **判定依据**：`pipocket/app/pubspec.yaml:19`；`pipocket/app/lib/app_version.dart:11,14`；`pipocket/app/lib/main.dart:198`；`pipocket/docs/progress.md:1838`（该纪律的来源：v1.1.6/118 三处同步无漂移）
- **建议改写文本**：`版本号三处必须同步（pubspec.yaml 的 x.y.z 与 +N、app_version.dart 的 kAppVersion 与 kAppVersionCode；main.dart 引用 kAppVersion）。当前三处一致 = v1.1.10 / 122，无漂移。`
- **判定**：**证伪**（Lead 假设的「源码间矛盾」不成立，登记为「已核对无问题」以免 writers 重复怀疑）

### A-05 — assetVersion 三处口径：5（旧）vs 6（当前）

- **位置**：`_scratch/archify-facts.md:19,84,211`（`assetVersion = **5**`）；`pipocket/pipocket-ui-redesign/PiPocket-UI界面规格与交互结构详解.md:337`（`资产 assetVersion 5`）；对照 `pipocket/README.md:21`（`assetVersion 6`）
- **现记录**：`assetVersion = 5`
- **实际**：当前 **assetVersion 6**（phase-86 / ISSUE-078 内置 npm 落地时 `5 → 6`，piVersion 保持 0.87.1）；assetVersion 5 是 phase-61~85 期间的值
- **判定依据**：`pipocket/app/assets/engine/engine_manifest.json:1`（`{"assetVersion": 6, …}`）；`pipocket/issues/ISSUE-078.md:30`（`assetVersion` **5 → 6**）；`pipocket/README.md:21`；`pipocket/README.md:49-50`（首启会提示「引擎资产已过期」）
- **建议改写文本**：`当前资产 assetVersion = 6（phase-86 内置 npm 落地时由 5 升级；piVersion 仍为 0.87.1）。引用 UI 规格/架构底稿里「assetVersion 5」的表述时，须标注其为 phase-61~85 期间的历史值。`
- **判定**：**证实**

### A-06 — README「约 67MB」与实测 APK 体积不符

- **位置**：`pipocket/app/README.md:40`
- **现记录**：`# 产物：build/app/outputs/flutter-apk/app-<flavor>-release.apk（约 67MB）`
- **实际**：当前双 flavor APK 实测 **pipoc 73,747,214 B ≈ 70.3MiB（73.7MB）** / **pipog 73,735,398 B**；v1.1.8 时是 70,357,349 B（≈67MiB），「67MB」是 v1.1.8 及以前的口径
- **判定依据**：`pipocket/README.md:39-40`（`73,747,214 B ≈ 70.3MiB / 73.7MB`）；`pipocket/docs/acceptance.md:99`（同尺寸 + sha256）；`pipocket/issues/INDEX.md:211`（`70,357,349 B（v1.1.8）→ 73,747,214 B（v1.1.10，+3,389,865 B）`）
- **建议改写文本**：`产物：build/app/outputs/flutter-apk/app-<flavor>-release.apk（v1.1.10 实测约 73.7MB / 70.3MiB；含子集字体 ~16MB + 内置 npm 资产 3.39MB）`
- **判定**：**证实**（属「文档数字落后于代码」；注意区分 MB 与 MiB，v1.1.8 的 67MB 与当前的 70.3MiB 数值接近，极易误判为「没变」）

### A-07 — README 架构图仍是 v1「WS/REST 127.0.0.1 桥」遗留

- **位置**：`pipocket/README.md:59-72`（mermaid 图内 `UI <-- WS/REST 127.0.0.1 --> BR`、`BR["内嵌桥接（node，绑 127.0.0.1）"]`）
- **现记录**：`UI <-- WS/REST 127.0.0.1 --> BR`（暗示 App 与引擎之间是本地 WebSocket/REST 桥）
- **实际**：B1 纯本机实现**没有网络端口**：Dart 用 `Process.start` 直接拉起 `libnode.so` 执行 pi `cli.js … --mode rpc`，**命令写子进程 stdin、事件读子进程 stdout，按行 JSONL 收发**。WS/REST 桥是 v1 遥控电脑架构的遗留（PRD §9 已记载远程桥接移除/降级）
- **判定依据**：`_scratch/archify-facts.md:10-12`（明确指出「README/PRD 中 UI <-- WS/REST 127.0.0.1 --> bridge 的图是 v1 遥控电脑架构的遗留，与现有代码冲突」，证据 `app/lib/engine_service.dart:262-278`、`:422-452`、`:475-488`）；`pipocket/README.md:32`（远程桥接已降级「⬜ 可选迭代」）、`:76`（二维码/配对已移除）；`.workbuddy/memory/MEMORY.md:36-37`（两条执行通道：常驻 `--mode rpc` JSONL / 一次性 CLI）
- **建议改写文本**：`App 与内嵌引擎之间不是 WS/REST 桥，也没有监听端口：Flutter 侧 Process.start 拉起 libnode.so 执行 pi cli.js --mode rpc，命令走子进程 stdin、事件读子进程 stdout，按行 JSONL 收发（engine_service.dart:262-278 / :422-452 / :475-488）。README 架构图中的「WS/REST 127.0.0.1 桥」是 v1 遥控电脑架构的遗留。`
- **判定**：**证实**（高价值：这是「架构图与代码现状冲突」，直接影响 PROJECT.md 的架构描述）

### A-08 — PRD 顶部版本与内嵌引擎版本停在 0.85.1

- **位置**：`pipocket/docs/PRD.md:3`、`:231`
- **现记录**：`版本 v1.0 ｜ 2026-09-20 ｜ 依据：docs/rpc-probe.md 实测（pi 0.85.1）` / `ARM64 node 26.4.0 + pi 0.85.1 RPC 在真机跑通`
- **实际**：内嵌 pi 已是 **0.87.1**（assetVersion 6）；`docs/rpc-probe.md` 顶部同样停在 `pi 0.85.1 ｜ Node v24.21.0`（`:3`）
- **判定依据**：`pipocket/app/assets/engine/engine_manifest.json:1`；`pipocket/README.md:21`；`pipocket/docs/rpc-probe.md:3`（`实测时间：2026-09-20 ｜ pi 0.85.1 ｜ Node v24.21.0 ｜ Windows 11`）
- **建议改写文本**：`PRD v1.0（2026-09-20）的闸门实测依据为 pi 0.85.1 + Node v24.21.0；当前内嵌引擎已升级为 pi 0.87.1 + Node 26.4.0（assetVersion 6），PRD 的功能映射结论不变，但引用版本号时须标注该差异。`
- **判定**：**证实**（属历史文档的版本滞后；改写时保留 v1.0 溯源、加差异标注，不要抹掉历史）

### A-09 — `_scratch/` 实际文件数与 SPEC 记载不符

- **位置**：`_scratch/standards-reorg/00-SPEC.md:78`
- **现记录**：`` `_scratch/**`（1865 个一次性证据） ``
- **实际**：`_scratch/` 实测 **30,024 个文件**（另：顶层 **42 个子目录**）。SPEC 记的「1865」是过时数字，**低了一个数量级**
- **判定依据**：**Lead 于 2026-10-06 阶段 0 用 shell 实测**（本次审计无 shell，由 Lead 补测）：
  `(Get-ChildItem -LiteralPath 'F:\workspace\pi-mobile\_scratch' -Recurse -File -Force | Measure-Object).Count` → **30024**；
  同次测得顶层 42 个子目录（`standards-reorg`、`tb81`、`ph-takeover`、`iss076`、`tb86`、`fm`、`pkg` …）；对照 `_scratch/standards-reorg/00-SPEC.md:78`
- **建议改写文本**：`_scratch/ 为一次性证据区（只增不删）。截至 2026-10-06 实测 **30,024 个文件 / 42 个顶层子目录**；SPEC 初稿记的 1865 已过时。`（**CHANGELOG.md / TODO.md 写 30,024**；其他文档只需写纪律、不必抄数字）
- **判定**：**已核实**（由 `[待核实]` 升级；依据 = Lead shell 实测输出，非本次审计亲测，已在 §4 如实标注来源）

### A-10 — ui-spec.md 与 pipocket-ui-redesign/ 的关系（核对结论：已有取代声明，无冲突）

- **位置**：`pipocket/docs/ui-spec.md:1-8` vs `pipocket/pipocket-ui-redesign/`（2 份规格）
- **现记录**：`# A2 — PiPocket 设计规范（v1.0 已锁定）` + `> ⚠️ **已被 UI 重构 v2 取代（2026-09-26）**：现行设计以 pipocket-ui-redesign/ 为准；本文保留为历史基线`
- **实际**：**取代关系已明确标注，不构成矛盾**：`docs/ui-spec.md` = 历史基线（v1.0，C 风格 Material You）；`pipocket-ui-redesign/PiPocket-UI设计方案-双风格规格书.md` + `PiPocket-UI界面规格与交互结构详解.md` = 现行 v2 双风格规格。README 的文档表也同步标注了「已被 v2 双风格重构取代，保留为历史参考」
- **判定依据**：`pipocket/docs/ui-spec.md:3-5`；`pipocket/README.md:107`（`docs/ui-spec.md | A2 设计规范 v1.0（**已被 v2 双风格重构取代，保留为历史参考**）`）；`pipocket/pipocket-ui-redesign/PiPocket-UI设计方案-双风格规格书.md:3`（基线 phase-71 / v1.0.6 / pi 0.87.1）
- **建议改写文本**：`设计规范有两代：v1 = docs/ui-spec.md（A2 v1.0，C 风格 Material You，已被取代，保留为历史参考）；v2 = pipocket-ui-redesign/（双风格规格书 + 交互结构详解，2026-09-26 起为现行）。两代关系已在 ui-spec.md 顶部与 README 文档表标注，非重复文档。`
- **判定**：**证伪**（SPEC 担心的「两份规格重复/冲突」不成立；但 v2 规格书里的 `assetVersion 5` 仍是过时项，见 A-05）

### A-11 — archify-out/ 产出与代码现状不一致（assetVersion）

- **位置**：`archify-out/`（`pi-pocket-components.html`、`pi-pocket-components.architecture.json`、`pi-pocket-implementation-path.html`、`pi-pocket-implementation-path.sequence.json`）；底稿 `_scratch/archify-facts.md:19`
- **现记录**：底稿记 `assetVersion = **5**`（另见 A-05）
- **实际**：当前 assetVersion **6**；且底稿采集对象写的是旧目录名 `F:\workspace\pi-mobile-glm53flash\pipocket\`（见 S1）。⇒ archify 产出与代码现状存在**两处**偏差（路径名、assetVersion）
- **判定依据**：`_scratch/archify-facts.md:3`（旧路径）、`:19`（assetVersion 5）、`:211`（pi 版本行）；`pipocket/app/assets/engine/engine_manifest.json:1`（assetVersion 6）；本次 `glob archify-out/**` 确认 4 个产物存在（2 HTML + 2 JSON）
- **建议改写文本**：`archify-out/ 是 2026-09 的架构图产出，其底稿 _scratch/archify-facts.md 采集于旧目录名 F:\workspace\pi-mobile-glm53flash 且记 assetVersion 5；引用时须以当前事实校正为 F:\workspace\pi-mobile\pipocket 与 assetVersion 6。`
- **判定**：**证实**（产物本身可用，但其事实底稿需校正）

### A-12 — 根目录遗留文件 `ui-out.txt` 的归属

- **位置**：根 `项目记忆.md:104-106`
- **现记录**：`根目录清理（经用户确认）：删除 3 个垃圾文件名…**保留**：ui-out.txt、F:\workspace\.gradle-home…`
- **实际**：`ui-out.txt` 是**用户确认保留的一次性工具输出**（同批保留项还有 `.gradle-home` 依赖缓存与 npm 的 `git.cmd` 垫片），**不是项目文档**；本次审计未见其被任何十文档引用
- **判定依据**：根 `项目记忆.md:104-106`（原文明确「经用户确认…保留」）；本次审计根目录 `glob *.md` 未返回 `ui-out.txt`（非 .md 文档）
- **建议改写文本**：`根目录的 ui-out.txt 与 F:\workspace\.gradle-home 为经用户确认保留的一次性工具产物/依赖缓存，不属于十文档体系，不搬入 archive/、不删（若需彻底归档，由用户在终检时拍板）。`
- **判定**：**证实**（归属明确：遗留工具产物，非文档；建议 writers 只在 archive/README.md 的来源→去向映射里备注，不做正文引用）

### A-13 — `.workbuddy/memory/2026-09-20.md` / `2026-09-21.md` 与根 `项目记忆.md` 的时间重叠

- **位置**：`.workbuddy/memory/2026-09-20.md`、`.workbuddy/memory/2026-09-21.md`（SPEC §3 列为 CHANGELOG 的「当日日志」来源）
- **现记录**：SPEC §3 把根 `项目记忆.md`（2026-09-20~09-29 分段日志）与 `.workbuddy/memory/2026-09-20.md`/`2026-09-21.md` 并列为两个来源
- **实际**：**存在日期重叠**：`2026-09-20` / `2026-09-21` 两天的内容在根 `项目记忆.md` 与 `.workbuddy/memory/` 下**各有一份**（同一日期双源）⇒ 直接并入 CHANGELOG 会出现**重复条目**风险，须先去重（以根 `项目记忆.md` 为准，`.workbuddy` 侧为工具目录副本）
- **判定依据**：SPEC §3 第 69-71 行（两来源并列）；`.workbuddy/memory/MEMORY.md:3-9`（已声明「权威文档迁移到工作区根目录…内容冲突时以根目录十文档为准」）；本次 `glob .workbuddy/**/*` 确认两个日期文件存在
- **建议改写文本**：`CHANGELOG 的 2026-09-20 / 2026-09-21 两日条目以根 项目记忆.md 为权威源；.workbuddy/memory/ 下的同名日期文件为工具目录副本，仅作交叉核对，去重后不重复登记。`
- **判定**：**证实**（同源双份，属「来源重叠」而非「事实矛盾」；须在 archive/README.md 的来源→去向映射里写清，否则 T6 无法判定是否丢失）

### A-14 — `releases/` 下 VERSIONS-*.md 与 ISSUE 正文的版本归属

- **位置**：`pipocket/releases/VERSIONS-v1.1.8.md:12,46,49,51,59`；`pipocket/releases/VERSIONS-v1.1.7.md:11`；`pipocket/releases/VERSIONS-v1.1.10.md:11,54,57`
- **现记录**：`| versionName / versionCode | **1.1.8 / 120** |` 等逐版清单
- **实际**：各版 VERSIONS 文件与 `progress.md` phase 段**口径一致**（v1.1.7/119、v1.1.8/120、v1.1.10/122 均可交叉验证）；**但** `ISSUE-072.md:126` 记 v1.1.8/120、`ISSUE-075.md` 记「观测 v1.1.9/121 / 交付 v1.1.10/122」⇒ **同一修复存在「观测版 ≠ 交付版」两口径**，引用时必须写明口径，否则会被误判为矛盾
- **判定依据**：`pipocket/releases/VERSIONS-v1.1.10.md:11`；`pipocket/issues/INDEX.md:208`（ISSUE-075 明确标注「版本归属两口径」）；`pipocket/docs/progress.md:2286`（`⚠️ **观测版本 = v1.1.9/121**（同 phase 中间产物…）本版 v1.1.10/122 只装了平板`）
- **建议改写文本**：`版本归属存在「观测版 vs 交付版」两口径：v1.1.9/121 是同 phase 中间产物、从未交付（phase-86 已删除并升版为 1.1.10/122 以避免「同号不同内容」）。凡引用 ISSUE-069/075 的版本号，须写明「观测版 v1.1.9/121 / 交付版 v1.1.10/122」。`
- **判定**：**证实**（不是矛盾而是双口径；不标注就会被误读为矛盾）

---

## 4. `[待核实]` 汇总（缺什么证据、需谁在什么条件复核）

| # | 待核实项 | 缺什么证据 | 复核方式 |
|---|---|---|---|
| ~~A-09~~ | **已定案（2026-10-06）**：`_scratch/` = **30,024 文件 / 42 顶层子目录**（Lead shell 实测） | — | 已解除；SPEC 的 1865 判为过时 |
| S1/S2 佐证 | commit `4cbd072`（phase-56 资产升级）、`6718864`、`cbfe9d8` 的**存在性与内容** | 只读 reflog 之外的 git 查询 | 需 shell：`git -C pipocket log --oneline` / `git show --stat 4cbd072`。**当前无 shell**，故 S2 的 commit 依据只引用「文档间一致」而非「已亲验 commit」 |
| A-04 佐证 | `pipocket/app/android/local.properties` 生成值是否也 = 1.1.10/122 | 该文件未被本次审计读取（生成物） | 需 shell 或直接 read（可选，非阻塞） |
| 全程 | `pipocket/` 零改动 | `git status --porcelain` 为空 | 需 **phase 3 shell**；本次审计**全程只用 read/glob/grep，未执行任何写操作**，未触碰 `pipocket/**` |

## 5. 给 writers 的落地提示

1. **不要照抄 SPEC §4 的 S4 数字**（phase-68/v1.0.6 与实测不符）——按本文件 S4 + A-00 写。
2. **A-01 是最高价值一条**：INDEX.md:205 与 acceptance.md:225 直接冲突，写 TODO.md（开放项）时必须按「已修 PASS」写，并把 INDEX 旧记录作废。
3. **S1/S2 已被 Lead 在 `.workbuddy/memory/MEMORY.md` 更正**（见该文件 `:3-9`、`:16-19`、`:131`）——不要再登记为「未完成」；但 `:21` 的 versionName 1.0.0 仍须登记（A-03）。
4. **assetVersion 有两个合法值**：4（phase-56 升级当时）、5（phase-61~85）、6（当前）。凡出现「assetVersion 5」都需标注历史时点。
5. 每条改写请带 `（来源：file:line）`，格式遵循 SPEC §2 硬约束 3 与 4。
6. **本版已冻结**：新发现一律追加到 `VERIFY-STALE-ADDENDUM.md`（append-only，不回改本版）。
