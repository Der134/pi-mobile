# VERIFY-STALE-ADDENDUM — 冻结后新增发现（append-only）

> 规则：**不回改 `VERIFY-STALE.md` v1**（v1 已冻结，三位写作者以其为执行依据）。本文件只追加。
> 建立：2026-10-06（auditor，T1 补强阶段）｜ 每条沿用 v1 的 5 字段格式。
> 若某条会改变已写作者的产出，auditor 另行 `send_message` 直通知该 owner。

---

### A-15 — `archify-out/` 产物 JSON 内嵌过时 assetVersion

- **位置**：`archify-out/pi-pocket-components.architecture.json:128`
- **现记录**：`"tag": "assetVersion 5",`
- **实际**：当前 **assetVersion 6**（phase-86 / ISSUE-078 内置 npm 落地时 5→6）
- **判定依据**：`archify-out/pi-pocket-components.architecture.json:128`（`"tag": "assetVersion 5"`）；同文件 `:98`（`"tag": "Node 26 / pi 0.87.1"` —— pi 版本是对的）；对照 `pipocket/app/assets/engine/engine_manifest.json:1`（`{"assetVersion": 6, "piVersion": "0.87.1"}`）、`pipocket/issues/ISSUE-078.md:30`
- **建议改写文本**：`archify-out/ 架构图产物的底稿采集于 assetVersion 5 时期（assetVersion 字段已过时，当前为 6）；pi 0.87.1 与 Node 26.4.0 两项仍准确。引用该图时须校正 assetVersion。`
- **判定**：**证实**（属 v1 的 A-05/A-11 的**具体行号证据补强**——A-05 只给了底稿 `archify-facts.md`，此处补上**产物 JSON 本体**的行号）

### A-16 — `archive/` 当前只有 2 项，SPEC 承诺的 4 项未齐（T5 进行中）

- **位置**：`_scratch/standards-reorg/00-SPEC.md:23-28`（§0 交付物结构）vs 实测 `archive/`
- **现记录**：SPEC 列 `archive/README.md`、`standards-原文-2026-10-06.txt`、`项目记忆-2026-09-20_2026-09-29.md`、`pi-安装与功能清单-2026-09-19.md`、`提示词包-v2-2026-09-19.md`
- **实际**：`archive/` **当前实测只有 2 个文件**：`archive/README.md`、`archive/standards-原文-2026-10-06.txt`。另 3 项（`项目记忆-…`、`pi-安装与功能清单-…`、`提示词包-v2-…`）**尚未归档**
- **判定依据**：本次 `glob archive/**` 返回恰 2 条；`pipocket/README.md` 等不受影响。**注意**：这是 **T5（Lead 自持）的进行中状态，不是缺陷**——登记目的是让 T6 复核时知道「archive 完整性」需在 T5 完成后再判，**不得据此判 FAIL**
- **建议改写文本**：`archive/ 归档目标为 5 项（README + standards 原文 + 项目记忆 + pi 安装与功能清单 + 提示词包 v2）；截至 T1 审计时点已完成 2 项（README、standards 原文），其余 3 项随 T5 完成。`
- **判定**：**证实**（状态登记，非缺陷）

### A-17 — `standards.txt` 引用路径不一致（源 vs 归档）

- **位置**：`archive/README.md`（引用 `standards.txt`）；根 `AGENTS.md` 文首（引用 `standards.txt`）与文末「规范依据（standards.txt）」
- **现记录**：两处都写作 `standards.txt`
- **实际**：原始文件已归档为 **`archive/standards-原文-2026-10-06.txt`**，工作区根**不存在** `standards.txt`（SPEC §3 记其来源为 `C:\Users\12648\Desktop\standards.txt`，属工作区外路径）
- **判定依据**：本次 `glob archive/**` 命中 `archive/standards-原文-2026-10-06.txt`；`_scratch/standards-reorg/00-SPEC.md:4`（来源 `C:\Users\12648\Desktop\standards.txt`，将归档为 `archive/standards-原文-2026-10-06.txt`）；根 `AGENTS.md` 文首「规范来源：`standards.txt`，原文归档于 archive/standards-原文-2026-10-06.txt」
- **建议改写文本**：`规范原文（standards.txt）已归档为 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)；文中「standards.txt」均指该归档文件，工作区根不再保留同名文件。`
- **判定**：**证实**（低危但会被 T6 的「互链可达」检查命中：指向不存在的 `standards.txt` 即断链）

### A-18 — keystore 路径：交付位置 vs 镜像构建位置（易混为矛盾）

- **位置**：根 `AGENTS.md` §5.2；`.workbuddy/memory/MEMORY.md:91-93`；`pipocket/releases/VERSIONS-v1.1.10.md:89-90`
- **现记录**：根 `AGENTS.md` 写「构建前确认镜像根有 keystore：`F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`」；`MEMORY.md` 写同一路径；`VERSIONS-v1.1.10.md` 写 `key.properties` 的 `storeFile=../../releases/pipocket-release.keystore` 相对 `android/` 解析
- **实际**：这是**两个不同用途的路径，不是矛盾**：① **权威/交付位置** = `pipocket/releases/pipocket-release.keystore`（README:130 明确「keystore 在 releases/pipocket-release.keystore」，且属**禁删**资产）；② **镜像构建位置** = `F:\workspace\pipocket-rel-build\releases\…`（因 `storeFile` 相对 `android/` 解析，副本构建必须把 keystore 放到副本根的 `releases/`）
- **判定依据**：`pipocket/README.md:130`（`keystore 在 releases/pipocket-release.keystore`）；`.workbuddy/memory/MEMORY.md:91-93`（镜像根路径 + `signingConfig` 走 `rootProject.file()`）；`pipocket/releases/VERSIONS-v1.1.10.md:89-90`（相对解析规则）；根 `AGENTS.md` §5.6（禁删清单）
- **建议改写文本**：`keystore 的权威位置是 pipocket/releases/pipocket-release.keystore（禁删，丢失无法覆盖升级）；镜像构建时因 key.properties 的 storeFile 相对 android/ 解析，必须把 keystore 复制到镜像根的 releases/ 下（如 F:\workspace\pipocket-rel-build\releases\）。两者是同一文件的两个位置，不是两份 keystore。`
- **判定**：**证实**（防误判为矛盾；writers 写 MEMORY/TROUBLESHOOTING 时按此口径）

### A-19 — 根 `AGENTS.md` §5.6 禁删清单缺 keystore（与子目录约定不同构）

- **位置**：根 `AGENTS.md` §5.6「子目录与禁删清单」；对照 `pipocket/ondevice-android/AGENTS.md:11-20`
- **现记录**：根 `AGENTS.md` §5.6 的禁删项为：`pipocket/releases/pipocket-release.keystore`、`F:\workspace\.gradle-home-b`、Termux 侧 `~/.gradle` / `~/android-sdk` / `~/bin` / `~/.android/debug.keystore`
- **实际**：**实为同构，不冲突**——子目录 `AGENTS.md:11-20` 的 4 条 Termux 禁删项（`~/.gradle`、`~/android-sdk`、`~/bin`、`~/.android/debug.keystore`）与根 §5.6 的后半段**逐项一致**；根 §5.6 另加了 `pipocket/releases/pipocket-release.keystore` 与 `F:\workspace\.gradle-home-b` 两项（子目录文档范围不含仓库侧资产，故不列）
- **判定依据**：根 `AGENTS.md` §5.6（6 项）；`pipocket/ondevice-android/AGENTS.md:11-20`（4 项，逐项可对应）；`pipocket/ondevice-android/AGENTS.md:3-7`（模板路线 template/template-kotlin/template-gradle/template-compose）
- **建议改写文本**：`根 AGENTS.md §5.6 的禁删清单 = 仓库侧 2 项（pipocket/releases/pipocket-release.keystore、F:\workspace\.gradle-home-b）+ Termux 侧 4 项（~/.gradle、~/android-sdk、~/bin、~/.android/debug.keystore）；后者与 pipocket/ondevice-android/AGENTS.md 的清单同构，子目录文档为设备端权威源（引用而非复制）。`
- **判定**：**证伪**（SPEC §5 担心的「根 AGENTS.md 与 ondevice-android/AGENTS.md 冲突」**不成立**；两者同构互补，登记以免 T6 误判）

### A-20 — INDEX.md 的「未修 / 状态不明」标记系统扫描结果

- **位置**：`pipocket/issues/INDEX.md` 全文
- **现记录**：全文件 `未修|状态不明|待拍板|未复现|未定性|待用户` 共 **19 处命中**，其中「未修」类状态标记 4 处（ISSUE-068:201、ISSUE-072:205、ISSUE-073:206 历史段、ISSUE-074:207）
- **实际**：逐个对照后的结论——
  - **ISSUE-072:205「未修」= 错**（已修 + 真机 PASS，见 v1 的 **A-01/A-02**）⇒ 唯一一处**真矛盾**
  - **ISSUE-068:201「🆕 未修」= 对**：与 `acceptance.md:223`（`| O13 | … | 🆕 **未修**（ISSUE-068）`）一致
  - **ISSUE-074:207「未修」= 对**（观感不一致，未修）
  - **ISSUE-073:206 = 口径已更新**：同条已写「✅ 两项均已处置（2026-09-29 phase-86）」，其「历史（保留）⚠️ 两项均未修」是**已明确标注的历史段**，非当前状态
  - **`INDEX.md:113`「状态不明」= 错**（ISSUE-024 已 PASS，见 v1 的 **S6**）
  - **`INDEX.md:137`（ISSUE-034）「口径待拍板」= 过时**：该口径**已拍板**（phase-86，F4 **改验收口径、不改代码**）⇒ 见下方建议
- **判定依据**：`pipocket/issues/INDEX.md:46,113,137,201,205,206,207`；`pipocket/docs/acceptance.md:223`（O13 未修）、`:224`（O14 已修）、`:225`（O15 已修）；`pipocket/docs/progress.md:2237-2238`（用户拍板原文：`073-F4 **改验收口径**（不改代码）`）
- **建议改写文本**（两处）：
  1. `INDEX.md:137` → 在「口径待拍板」后追加：`（**已拍板 2026-09-29 phase-86**：F4 改验收口径、不改代码；「prompt 级错误行落盘」另立新项并如实标注「实测未达成」——见 ISSUE-073）`
  2. 全文状态标记口径统一为：**未修 / 已修 PASS / 已定性非缺陷 / 已证伪 / 不可判定**（五档），避免「待拍板/状态不明」这类**无时点**的模糊标记再次漂移
- **判定**：**部分证实**（19 处中 2 处真错 = ISSUE-072:205 与 :113；1 处过时 = :137；其余 16 处经对照无误）——**系统扫描完成，未发现 v1 之外的第三个「状态真矛盾」**

---

## 第二批（Lead 转来 scribe-core 侦察素材 + auditor 复核新增）

> 来源：Lead 消息（2026-10-06）+ `_scratch/standards-reorg/notes-scribe-core.md` §3.1 的 C* 编号清单。
> **编号口径**：以 auditor 的 `S*` / `A-*` 为准，C* 作补充索引（见本文件末「C* ↔ S*/A-* 对照」）。
> 以下每条均由 auditor **独立复核过原文**，非转抄。

### A-21 — PRD 架构图写 `minSdk 26`，实际 24

- **位置**：`pipocket/docs/PRD.md:25`
- **现记录**：`APP["PiPocket App<br/>Flutter / Material 3<br/>minSdk 26"]`
- **实际**：**minSdk 24** / targetSdk 36 / compileSdk 36（双 flavor）
- **判定依据**：`pipocket/docs/acceptance.md:99`（`minSdk 24 / targetSdk 36 / compileSdk 36`）；`.workbuddy/memory/MEMORY.md:21`（`minSdk 24 / targetSdk 36`）
- **建议改写文本**：`PiPocket App（Flutter / Material 3，minSdk 24 / targetSdk 36）`
- **判定**：**证实**（对应 scribe-core 的 C6）

### A-22 — OPPO PMA110「未装 pipocket、不是本项目目标机」已过时

- **位置**：根 `项目记忆.md:40-41`
- **现记录**：`另一台是 **OPPO PMA110（OP61BDL1），serial 3B1647011PA00000**，同 Android 16 / arm64-v8a，**未装 pipocket**，不是本项目目标机。`
- **实际**：OPPO PMA110 已是**第二真机目标机**：`acceptance.md` 文首即列双设备；`progress.md` 有专节「真机验收记录（移植 OPPO PMA110 / Android 16 / ColorOS，2026-09-21）」；phase-76/81/82/83/85/86 均以手机侧为主战场（v1.1.1→v1.1.10 逐版真机复验）
- **判定依据**：`pipocket/docs/acceptance.md:4`（`与 OPPO PMA110（3B1647011PA00000，Android 16 / ColorOS，360dp 手机）`）；`pipocket/docs/progress.md:322`（移植 OPPO 专节）、`:1563`（phase-81 设备 = OPPO PMA110）、`:1796`（phase-82）、`:1816`（phase-83）、`:2126`（手机侧接管结果）、`:2284`（ISSUE-069 真机几何 = OPPO PMA110）
- **建议改写文本**：`两台真机均为目标机：① 平板 Xiaomi Pad 7S Pro（25053RP5CC，serial 02888C1205441540，2136×3200 @400dpi）；② 手机 OPPO PMA110（3B1647011PA00000，Android 16 / ColorOS，1440×3168 @640dpi = 360×792dp）。两台同时在线时必须显式指定 -s/-d。`
- **判定**：**证实**（对应 C12；与 v1 的 S5 同族——都是 `项目记忆.md` 的历史快照，但对象不同）

### A-23 — `acceptance.md:35` 资产版本停在 5（同文件内已到 6）★新增发现

- **位置**：`pipocket/docs/acceptance.md:35`
- **现记录**：`| ISSUE-018 | 引擎资产入 APK + 首启落盘 + 通信实测 | ✅ PASS | phase-08；后续 ISSUE-032 加了 assetVersion 版本判定，当前资产 = **5（pi 0.87.1）** |`
- **实际**：当前 **assetVersion 6**；且**同一文件** `:101` 已写「资产升级链路（assetVersion **5→6** 顺带触发，真实一次）」⇒ **文件内自相矛盾**
- **判定依据**：`pipocket/docs/acceptance.md:35`（写 5）vs 同文件 `:101`（写 5→6）；`pipocket/app/assets/engine/engine_manifest.json:1`（`{"assetVersion": 6, …}`）；`pipocket/issues/ISSUE-078.md:30`（`assetVersion` 5 → 6）
- **建议改写文本**：`| ISSUE-018 | 引擎资产入 APK + 首启落盘 + 通信实测 | ✅ PASS | phase-08；后续 ISSUE-032 加了 assetVersion 版本判定，当前资产 = **6（pi 0.87.1）**（phase-86 内置 npm 落地时由 5 升级） |`
- **判定**：**证实**（对应 C8）——**这是本轮新确认的第三条「文件内自相矛盾」**：前两条是 S6（`INDEX.md:113` vs `:46`）与 A-01（`INDEX.md:205` vs `acceptance.md:225`），第三条在 `acceptance.md` 自身内部
- **影响 owner**：scribe-core（T2：PROJECT.md / CHANGELOG.md 引用资产版本时）

### A-24 — 「不是过时但极易误读」三条（**别误改**，防 T6 误判为矛盾）

> 本节性质不同：**这些记录本身是对的**，登记目的是防止写作者「顺手改错」或 T6 判成矛盾。

**（1）pi 没有 `/cd` ≠ App 没有 `/cd`**

- **位置**：`.workbuddy/memory/MEMORY.md:58`；`pipocket/issues/ISSUE-029.md:11`
- **现记录**：`pi **没有 `/cd`**（内置斜杠命令 23 个）`；`**pi 0.85.1 没有 `/cd` 命令。**`
- **为何不矛盾**：pi 侧确实没有（23 个内置斜杠命令里无 cd/cwd/directory，实测依据 `_scratch/probe-cd-switch.mjs`）；**但 App 侧有**——`/cd` 是 PiPocket 自己在 `local_commands.dart` 实现的本地命令（`/cd /pwd /ws /help`），靠「种 session 文件 + `switch_session` 采用目标 session 的 `header.cwd`」实现，**零模型调用**
- **判定依据**：`.workbuddy/memory/MEMORY.md:42-45`（`聊天框本地命令（local_commands.dart）：/cd /pwd /ws /help`）、`:57-63`（pi 无 /cd + switch_session 机制）；`pipocket/issues/ISSUE-029.md:11`；`pipocket/issues/INDEX.md:51`（ISSUE-029 阶段 2/3 均 PASS）
- **建议改写文本**：`pi 自身没有 /cd（内置斜杠命令 23 个，cwd 在进程启动时定死）；PiPocket 的 /cd 是 App 侧本地命令（local_commands.dart，零模型调用），实现方式 = 种 session 文件 + switch_session 采用目标 session 的 header.cwd。两者不矛盾，勿混为「pi 支持 /cd」。`
- **判定**：**证伪**（对应 C9）

**（2）`adb shell input text` 拼音合成 = 工具行为，非记录错误**

- **位置**：`.workbuddy/memory/MEMORY.md:100-102`
- **现记录**：`**adb shell input text 会把英文当拼音合成成中文**（npm:@zzz → 「你配吗: @啸啸喷」）`
- **为何不矛盾**：这是**真机实测现象**（设备输入法行为），且同段已给出绕过法（逐词 `input text` + `keyevent 62` 空格提交候选；数字/英文候选通常首选就是原文）；发消息类验证更推荐走本地 RPC 脚本
- **判定依据**：`.workbuddy/memory/MEMORY.md:100-102`（现象 + 绕过法同段并存）
- **建议改写文本**：**保留原表述**，仅可补一句：`（属设备输入法行为，非 App 缺陷；绕过法见同段。）`
- **判定**：**证伪**（对应 C10）

**（3）旧 WorkBuddy 工具环境记录已被本 DSH harness 取代 = 环境时点事实**

- **位置**：`.workbuddy/memory/MEMORY.md:124-127`
- **现记录**：`环境：**Bash 工具 coreutils 缺失**（dirname/ls/cat/wc/grep/tail/sleep 全 command not found）…PowerShell 工具**不回传 stdout**（Out-File 写文件再 Read）`
- **为何不矛盾**：这是**旧 WorkBuddy 工具环境**的时点事实；2026-10-06 本 DSH 会话中 `bash`/`pwsh` 工具均可用且正常回传 stdout。⚠️ **注意区分两种「shell 不可用」**：本会话 auditor 阶段 0 实测 `bash` 返回 `ctx.shell.execute is not a function`，成因是**渐进披露未解锁**，**不是** coreutils 缺失 —— 勿混为一谈
- **判定依据**：`.workbuddy/memory/MEMORY.md:124-127`（原文）；`_scratch/standards-reorg/notes-scribe-core.md:534`（C13）；本会话阶段 0 实测（`dev_router_status` 显示 `bash` 未解锁 + `bash` 调用报 `ctx.shell.execute is not a function`）
- **建议改写文本**：`以下为**旧 WorkBuddy 工具环境**的时点记录（Bash 缺 coreutils、PowerShell 不回传 stdout）；在 DSH harness 下 bash/pwsh 工具可用且正常回传 stdout。若在 DSH 下遇到 shell 不可用，先查**阶段是否解锁**，不要套用本条。`
- **判定**：**证伪**（对应 C13）

---

## C* ↔ S*/A-* 对照（编号统一口径）

> scribe-core 的 `notes-scribe-core.md` §3.1 有 16 条 C* 清单。**以 auditor 的 S*/A-* 为准**，C* 作补充索引。

| C* | 对应本审计条目 | 关系 |
|---|---|---|
| C1 | **S3** | 同一事实（幽灵副本文件） |
| C2 | **S2** | 同一事实（已更正标注，注意「上移」而非复制旧值） |
| C3 | — | **C* 独有**：根 `项目记忆.md:311`「仍是唯一权威进度源」已作废（权威源 = 根 CHANGELOG.md）→ 建议 scribe-core 直接采用 |
| C4 | **S5** | 同一事实（外部阻塞已解除） |
| C5 | **A-08** + **A-07** | C5 = PRD 头部 pi 0.85.1（= A-08）+ PRD 定位写「局域网 WebSocket 桥」（= A-07） |
| C6 | **A-21** | 同一事实（minSdk 26 → 24） |
| C7 | **S4** | 同一事实（progress.md 表头过时） |
| C8 | **A-23** | 同一事实（acceptance.md:35 资产 5 → 6）★本轮新确认 |
| C9 | **A-24(1)** | 同一事实（pi 无 /cd vs App 有 /cd） |
| C10 | **A-24(2)** | 同一事实（input text 拼音合成） |
| C11 | **S7** | 同一事实（phase-51~55）。C11 引 `progress.md:172-312` 的 5 节验收记录，auditor 引 `acceptance.md` §8~§11 —— **两处独立证据同向**，均指向「非无记录」 |
| C12 | **A-22** | 同一事实（OPPO 是第二真机目标） |
| C13 | **A-24(3)** | 同一事实（旧 WorkBuddy 环境） |
| C14 | **S4**（证据补强） | C14 = `progress.md:3-9` 的 v1.1.7/119 表头（S4 的另一半证据） |
| C15 | **A-08** | 同一事实（PRD:230-231 pi 0.85.1，属 phase-04 历史时点） |

**净结论**：C* 与 S*/A-* **无实质冲突**；C11/C14 是对 S7/S4 的**证据补强**（各自独立命中同一结论）；C3 是 C* 独有项（建议 scribe-core 采用）。

---

## 第三批（v1 引用行号更正 —— 转引必须回源验证）

### A-25 — **A-07 的代码行号系转引且不实，已实测更正**（结论不变，依据更正）

- **位置**：`_scratch/standards-reorg/VERIFY-STALE.md:174-175`（A-07 的「判定依据」与「建议改写文本」两处）
- **现记录**（v1 原文）：`证据 app/lib/engine_service.dart:262-278、:422-452、:475-488`；建议文本亦写 `（engine_service.dart:262-278 / :422-452 / :475-488）`
- **实际**：**结论完全成立**（App 与引擎之间无 WS/REST 桥、无监听端口；常驻 `--mode rpc` 走 stdin/stdout 逐行 JSONL），**但这三个行号全部对不上源码**
- **判定依据（auditor 已回源逐条亲验，非转抄）**：

  | v1 原引 | 实测 | 内容 |
  |---|---|---|
  | `:262-278` | ❌ 错 | `:262` 是 `_ensureShellPath(nativeDir)` 的**调用点**，不是 `Process.start` |
  | `:422-452` | ❌ 错 | 与 stdout 逐行解析**无关** |
  | `:475-488` | ❌ 错 | `:476` 是 `_ensureShellPath` 的**定义**，不是 RPC 通道 |
  | — | ✅ `:289` | **常驻通道 `Process.start`** |
  | — | ✅ `:291` | 参数 `[_cliPath!, ...extraArgs, '--mode', 'rpc']` |
  | — | ✅ `:321` | `_proc!.stdout.transform(Utf8Decoder).transform(LineSplitter).listen(_onLine…)` = **stdout 逐行读取** |
  | — | ✅ `:583` / `:601` / `:617` | 写 stdin：RPC 帧 + `{'id': id}` **关联** |
  | — | ✅ `:638` / `:642` | abort（停止引擎：`:638` 批量帧、`:642` `{'type':'abort'}`） |
  | — | ✅ `:767` | **第二条通道**（一次性 CLI）的另一个 `Process.start`，`:768-769` 参数 `ctx.node` / `[ctx.cli, ...args]` |

  （上表 9 项均由 auditor 于 2026-10-06 用 `read`/`grep` 在 `pipocket/app/lib/engine_service.dart` 上逐条亲验；与 Lead 的 grep 结果**完全一致**。）
- **① 原行号来源**：**转引自 `_scratch/archify-facts.md`**（其 `:10-12` 与 `:18`、`:20` 列的 `app/lib/engine_service.dart:262-278` / `:422-452` / `:475-488` / `:404-420,183-194,262-278` / `:212-213,271`），auditor 在 v1 中**未回源码验证即转抄** ⇒ 属**审计方自身的证据链缺陷**
- **② 实测行号**：见上表（正确引用应为 `engine_service.dart:289,291,321,583,601,617,638,642,767`）
- **③ 教训（建议进 LESSONS.md）**：**转引行号必须回源验证** —— 与本项目 AGENTS.md §5.3「现象为真 ≠ 归因成立」**同型**：不仅结论要验，**证据链的中间环节本身也可能是错的**。`_scratch/` 是历史采集底稿，其行号随时点漂移（源码演进后行号必然失效），**只能当线索、不能当依据**。审计纪律补充：**凡 `_scratch/` 转引的 `file:line`，落盘前必须回源复核；复核不了的，一律标「转引未亲验」**
- **建议改写文本**（供 T6 引用）：
  `App 与内嵌引擎之间不是 WS/REST 桥，也没有监听端口：Flutter 侧 Process.start 拉起 libnode.so 执行 pi cli.js --mode rpc（engine_service.dart:289，参数 :291），事件读子进程 stdout 逐行（:321），命令写子进程 stdin（:583 / :601 / :617，含 RPC id 关联；abort 见 :638 / :642）；第二条通道为一次性 CLI（:767）。README 架构图中的「WS/REST 127.0.0.1 桥」是 v1 遥控电脑架构的遗留。`
- **判定**：**证实**（v1 A-07 的**结论**有效，**依据行号**必须按本表更正）—— **PROJECT.md 已按实测行号写，无需返工**（Lead 确认）

### A-26 — v1 全部引用行号的亲验状态普查（转引 vs 亲验）

> Lead 要求「顺带扫一遍 v1 里其他从 `_scratch/` 转引的行号」。普查结果如下。

| v1 条目 | 引用来源 | 行号类型 | 亲验状态 |
|---|---|---|---|
| **A-07** | `_scratch/archify-facts.md` | **转引** | ❌ **不实，已更正**（见 A-25） |
| A-01 | `pipocket/docs/acceptance.md:225`、`ISSUE-072.md:1,126-127`、`progress.md:2057-2078`、`VERSIONS-v1.1.10.md:57` | 亲验 | ✅ 全部由 auditor 直接 `read`/`grep` 命中原文 |
| A-02 | `progress.md:1946`、`:2057-2058`、`:2070-2077`、`:2232` | 亲验 | ✅ 直接读取 |
| A-05 | `_scratch/archify-facts.md:19,84,211`（**引用该底稿本身的行号**） | 亲验 | ✅ 已读 `:19`、`:84`、`:210-211`，原文相符（`assetVersion = 5`、`:211` pi 版本行） |
| A-06 | `README.md:39-40`、`acceptance.md:99`、`INDEX.md:211` | 亲验 | ✅ 直接读取 |
| A-11 / A-15 | `archify-out/*.json` 产物行号（`:128` / `:98`） | 亲验 | ✅ auditor 直接读产物 JSON 确认（`:98` `"tag": "Node 26 / pi 0.87.1"`、`:128` `"tag": "assetVersion 5"`） |
| A-14 | `VERSIONS-v1.1.10.md:11`、`INDEX.md:208`、`progress.md:2286` | 亲验 | ✅ 直接 grep 命中 |
| A-21 / A-22 / A-23 | `PRD.md:25`、`项目记忆.md:40-41`、`acceptance.md:4,35,99,101`、`progress.md:322` | 亲验 | ✅ 直接读取（A-22/A-23 为本次复核新增） |
| A-24 | `MEMORY.md:42-45,57-63,100-102,124-127`、`ISSUE-029.md:11`、`notes-scribe-core.md:534` | 亲验 | ✅ 直接读取 |
| A-01/A-02 提到的 `chat_page.dart` 行号（`:29,242,272,592,630,1324`，源自 `progress.md:2064-2067`） | 半转引 | ✅ **已回源亲验**：`grep` `chat_page.dart` 命中 `:29` import 注释、`:242` `addListener`、`:272` `removeListener`、`:592` `engineSelfTestReceipt.value = receipt`、`:630` `_selfTestBarText`、`:1324` 调用点 —— **全部相符** |
| **S2 / A-03 / A-04 的 commit 哈希**（`4cbd072`、`6718864`、`cbfe9d8` 等） | 文档间互引 | **未亲验** | ⚠️ **无 shell 无法验**，已在 v1 §4 登记；**待 Lead 阶段 3 `git log`/`git show` 输出为准** |
| **`pipocket/docs/progress.md:172-312`**（C11 引用的 phase-51~55 验收记录，见对照表） | **scribe-core 的 C11 转引** | **未亲验** | ⚠️ **标「转引未亲验」**：auditor 对 S7 的结论**另有独立证据**（`acceptance.md:251/253/270/287/299` + `ISSUE-052~055.md:1`，均已亲验）⇒ **S7 结论不依赖该转引**，故不影响判定 |

**普查结论**：v1 中**唯一不实的转引 = A-07 的 `engine_service.dart` 行号**（已由 A-25 更正）；其余亲验项全部相符；**2 项明确标「转引未亲验」**（commit 哈希、C11 的 `progress.md:172-312`），其中 commit 哈希待 Lead 阶段 3 补验。

---

## 汇总：本 addendum 对 v1 的净变化

| 类型 | 条目 | 对写作者的影响 |
|---|---|---|
| 新增证据（补强） | A-15、A-18 | 无（A-15 给 A-05 补了产物 JSON 行号；A-18 防误判） |
| 状态登记（非缺陷） | A-16 | 无（T6 复核时须等 T5 完成再判 archive 完整性） |
| **新增可执行项** | **A-17**（standards.txt 断链）、**A-20-1**（INDEX.md:137 口径已拍板） | **有**：A-17 影响 AGENTS.md（lead/T5）与所有引用 standards.txt 的文档；A-20-1 影响 TODO.md（scribe-plan/T4） |
| 证伪（免误判） | A-19、A-24(1)(2)(3) | 无（writers 不必再查「两份 AGENTS.md 冲突」「pi 有没有 /cd」「input text 是不是记错」） |

**第二批（A-21 ~ A-24）补充**：

| 类型 | 条目 | 对写作者的影响 |
|---|---|---|
| **新增可执行项** | **A-21**（PRD:25 minSdk 26→24）、**A-22**（项目记忆.md:40-41 OPPO 非目标机→第二目标机）、**A-23**（acceptance.md:35 资产 5→6） | **有**：A-21/A-22/A-23 分别影响 PROJECT.md（scribe-core/T2）与 MEMORY.md；**A-23 为文件内自相矛盾**，建议 Lead 直通知 scribe-core |
| 证伪（免误判） | A-24(1)(2)(3) | 无（三条「不是过时但易误读」——防顺手改错） |
| 索引 | C* ↔ S*/A-* 对照表 | 无（编号统一为 S*/A-*，C* 仅作补充索引） |

**第三批（A-25 ~ A-26）补充**：

| 类型 | 条目 | 对写作者的影响 |
|---|---|---|
| **依据更正（结论不变）** | **A-25**（A-07 的 `engine_service.dart` 行号全部不实 → 已实测更正为 `:289/:291/:321/:583/:601/:617/:638/:642/:767`） | **无返工**：PROJECT.md 已按实测行号写（Lead 确认）；但**任何引用 A-07 的文档**须用新行号，勿抄 v1 的 `:262-278 / :422-452 / :475-488` |
| 普查登记 | A-26（v1 全部引用行号的亲验状态；唯一不实项 = A-07；2 项标「转引未亲验」） | 无（供 T6 抽查用） |

**第四批（A-27 ~ A-28）补充 —— T6 复核期间新增**：

| 类型 | 条目 | 对写作者的影响 |
|---|---|---|
| **新增可执行项（中）** | **A-27**（代码 HEAD = `00c1932` 未落任何文档；phase-86 提交后另有 4 提交） | **有**：scribe-core（T2）在 CHANGELOG.md / PROJECT.md 基线行补 HEAD 哈希与 4 提交链 |
| **新增可执行项（低）** | **A-28**（`TROUBLESHOOTING.md:312,322` 的 `dumpsys` 用 v1 单包名，v2 已双 flavor） | **有**：scribe-runbooks（T3）改为 `com.pipocket.pipoc` / `com.pipocket.pipog` |

**最终条数**：v1 = 22 条（S1–S7 + A-00~A-14）｜addendum = **17 条**（A-15~A-20 + A-21~A-24 + A-25~A-26 + A-27~A-28 + **A-29~A-30**，其中 A-24 含 3 子条）⇒ **合计 39 条**。

> ⚠️ **引用纪律（A-25 教训，建议进 LESSONS.md）**：凡从 `_scratch/` **转引**的 `file:line`，落盘前必须**回源复核**；复核不了的必须标「转引未亲验」。`_scratch/` 是历史采集底稿，行号随时点漂移，**只能当线索、不能当依据**。

---

## 第四批（T6 复核期间新增）

### A-27 — **代码 HEAD = `00c1932`，但十文档均未记载**（phase-86 提交后另有 4 个提交）

- **位置**：十文档全量（`AGENTS.md`/`PROJECT.md`/`TODO.md`/`DECISIONS.md`/`MEMORY.md`/`LESSONS.md`/`TROUBLESHOOTING.md`/`FAILURES.md`/`RESEARCH.md`/`CHANGELOG.md`）—— `00c1932` **零命中**
- **现记录**：文档写「最新 phase = phase-86 / 交付 v1.1.10/122」（作为 **phase 基线 / 交付基线** 正确）
- **实际**：作为 **代码 HEAD** 不完整。`git -C pipocket log --oneline 6718864..HEAD` 实测**另有 4 个提交**：

  | 提交 | 时间（+0800） | 内容 |
  |---|---|---|
  | `5aa077a` | 2026-09-29 15:00:12 | docs(ISSUE-069/INDEX)：手机侧观测版本更正为中间产物 v1.1.9/121 |
  | `9539fde` | 2026-09-29 15:06:17 | **fix(engine_setup)**+docs：extractNpm 降级移入方法体；如实登记 HEAD↔v1.1.10 产物差异 |
  | `e3466d5` | 2026-09-29 16:20:37 | docs(ISSUE-076)：补展开态实测与平板结构同型结论 |
  | **`00c1932`** | 2026-09-29 16:33:45 | docs(ISSUE-076)：补平板设备级量化 —— **= 当前 HEAD** |

  ⇒ **HEAD = `00c193259c19c32e5e98d5db7fc7e46689d1ad4d`**（短 `00c1932`）。
- **判定依据（auditor 于 2026-10-06 阶段 3 亲测）**：`git -C pipocket rev-parse HEAD` → `00c193259c19c32e5e98d5db7fc7e46689d1ad4d`；`git -C pipocket log --oneline 6718864..HEAD` → 上表 4 行；`git -C pipocket log --format='%h %ci %s' -6` → 上表时间戳；`git -C pipocket show --stat 9539fde` → **改动含 `app/lib/engine_setup.dart | 59 ++++----`** ⇒ **v1.1.10 构建之后确实还有源码改动**
- **与既有登记的关系（重要，勿重复判 FAIL）**：
  - `FAILURES.md:39` / `:467` / `:476` 的 **F-020「HEAD ↔ 产物差异」**已如实登记该差异（「`extractNpm` 的降级修正发生在 v1.1.10 构建**之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法，随下一版交付」）
  - `TODO.md:93` 的 **B9「v1.1.10 的『APK ↔ HEAD』全量对账」**已登记为未闭环项
  - `CHANGELOG.md:149` 第 5 条亦记「APK ↔ HEAD 全量对账仍是缺口」
  ⇒ **问题不在「差异未登记」（已登记），而在「HEAD 哈希本身未落文档」**
- **建议改写文本**（供 writers 采用；建议落 `CHANGELOG.md` 顶部或 phase-86 段、`PROJECT.md` 基线行）：
  `代码 HEAD = 00c1932（2026-09-29 16:33:45 +0800）；phase-86 提交 6718864 之后另有 4 个提交：5aa077a / 9539fde / e3466d5 / 00c1932。最后交付产物 v1.1.10/122 构建于 9539fde 之前（9539fde 含 app/lib/engine_setup.dart 改动）⇒ HEAD 与交付产物存在已知差异，见 FAILURES.md F-020 与 TODO.md B9。`
- **判定**：**证实**（属「基线表述不完整」类过时；**严重度：中**——不影响任何结论正确性，但 T6「当前基线」抽查会命中）
- **影响 owner**：scribe-core（T2：CHANGELOG.md / PROJECT.md 基线行）

### A-28 — `TROUBLESHOOTING.md` T11 的 `dumpsys` 命令用 v1 单包名（v2 已双 flavor）

- **位置**：`TROUBLESHOOTING.md:312`、`:322`
- **现记录**：`dumpsys activity services com.pipocket.pipocket`（两处，作为「看 isForeground」的可执行命令）
- **实际**：v2 起为**双 flavor 双包名** `com.pipocket.pipoc`（PiPoC）/ `com.pipocket.pipog`（PiPoG）；单包名 `com.pipocket.pipocket` 是 v1 时代事实，**照抄该命令在 v2 设备上查不到服务**
- **判定依据**：`pipocket/README.md:8-9`（两个包名与 flavor）；`pipocket/docs/acceptance.md:99`（`aapt2`：`com.pipocket.pipoc` / `com.pipocket.pipog`）；`TROUBLESHOOTING.md:312,322`；同文件 `:324` 的来源行仅引 `.workbuddy/memory/MEMORY.md:115-117` 与根 `项目记忆.md:360-362`（**均为 v1 时代记录**）
- **建议改写文本**：`dumpsys activity services com.pipocket.pipoc`（PiPoC）或 `com.pipocket.pipog`（PiPoG）—— v2 起为双 flavor 双包名，v1 时代的单包名 `com.pipocket.pipocket` 已不再交付（见 CHANGELOG.md:85）。`
- **判定**：**证实**（**严重度：低**——不影响结论，但该文档定位是「照着 Runbook 排查」，命令必须可直接执行）
- **影响 owner**：scribe-runbooks（T3：TROUBLESHOOTING.md）
- **注**：`TROUBLESHOOTING.md` 其余 `com.pipocket.pipocket` 命中仅此 2 处；`CHANGELOG.md:85` 的单包名出现是**历史陈述**（「单包 `com.pipocket.pipocket` 不再交付」），**正确，勿改**

---

## 第五批（工作区根结构整理后 —— 计数口径更正）

### A-29 — **A-09 计数口径更正：30,029 文件 / 49 顶层子目录；且「42」一项并非实测**

- **位置**：`_scratch/standards-reorg/VERIFY-STALE.md:187-196`（A-09 全文，**v1 冻结不回改**）；`_scratch/standards-reorg/00-SPEC.md:78`（原记「1865 个一次性证据」）
- **现记录**（A-09 原文）：`_scratch/ 实测 **30,024 个文件**（另：顶层 **42 个子目录**）`；判定依据栏写「**Lead 于 2026-10-06 阶段 0 用 shell 实测** … 同次测得顶层 42 个子目录」
- **实际**：**30,029 个文件 / 49 个顶层子目录 / 2,219,687,314 B（≈2.07 GB）**（2026-10-06 复测，auditor 独立复跑）
- **判定依据（auditor 独立实测，非引用）**：
  ```
  Get-ChildItem -LiteralPath '_scratch' -Recurse -File -Force | Measure-Object        → 30029
  Get-ChildItem -LiteralPath '_scratch' -Directory -Force   | Measure-Object        → 49
  (… -Recurse -File -Force | Measure-Object -Property Length -Sum).Sum              → 2,219,687,314 (≈2.07 GB)
  ```
  与 Lead 复测**逐位一致**（30,029 / 49 / 2,219,687,314）。
- **⚠️ 两处必须如实更正（Lead 主动登记的失误，auditor 复核确认成立）**：
  1. **「42 个顶层子目录」不是实测值** —— 它来自 Lead 阶段 0 的**口述**，且是从一份**被截断的目录列表**里数出来的，**并未真正测量**。**实测 = 49**。
     ⇒ **A-09 判定依据栏里「Lead 实测」这一表述，对「42」一项不成立**（对「30,024」一项成立）。已在 v1 中记为「Lead 实测」，属**表述失准**，须以本条更正。
  2. **「30,024」是阶段 0 的时点值** —— 本会话向 `_scratch/standards-reorg/` 新增证据后递增；**30,024 + 5 = 30,029** 与实测吻合，可对账。
- **口径建议（writers 采用）**：
  `_scratch/ = 30,029 文件 / 49 顶层子目录 / ≈2.07 GB（2026-10-06 复测）。该数随证据新增而递增，引用宜写「3 万余个文件」而非硬编码具体数字。`
- **教训（L22 同型再犯，建议补进 L22 或独立成条）**：**「转引」的反面不只是转抄别人的行号，也包括转述一个自己没实测过的数字。**
  A-09 这次：转引方 = Lead，被转引物 = **一个从未测量的目录数**，结果被下游（auditor v1）**升格成「Lead 实测」**写进正式清单。
  ⇒ 规则强化：**凡写「实测」，必须能指出是哪条命令、哪次运行；只是「听来的 / 数出来的 / 目测的」一律写「估计」或直接标 `[待核实]`**。这与 AGENTS.md §5.3「转引的证据必须回源验证」同源，且补充了「**来源是自己时也要自证**」这一面。
- **判定**：**证实**（v1 A-09 的**结论方向**仍成立：`_scratch/` 是万级文件量、SPEC 的 1865 已过时；**具体数字与「42」的依据表述须按本条更正**）
- **影响**：`VERIFY-STALE.md` 为**冻结版不回改** ⇒ 引用 A-09 时**以本条为准**；`PROJECT.md:104` / `TODO.md:124,129` 已按 30,029 更新（本轮复核 PASS，见 `VERIFY-FINAL.md` §13）。

### A-30 — 结构整理 4 处移动后，旧路径仅以「历史性引用」出现（复核结论：PASS）

- **位置**：`PROJECT.md:101,103,142-147`、`MEMORY.md:155-158`、`TODO.md:116-118`
- **现记录**：4 处移动 —— `archify-out/` → `docs/architecture/`（4 文件 / 1,648,523 B）；`.qoder-credits/` → `.tools/qoder-credits/`（17 文件 / 2,307,592 B）；`ui-out.txt` → `archive/ui-out-2026-09-20.txt`（6,578 B）；`node_modules/`（孤儿）→ `archive/node_modules-orphan-2026-10-06/`（1 文件 / 62 B）
- **实际（auditor 独立实测，逐项与 Lead 报告一致）**：4 处新位置全部存在且**字节/文件数守恒**；**4 处旧路径 `Test-Path` 全部 False**
- **判定依据**：本次实测 `docs/architecture` DIR files=4 bytes=1,648,523｜`.tools/qoder-credits` DIR files=17 bytes=2,307,592｜`archive/ui-out-2026-09-20.txt` FILE 6,578 B｜`archive/node_modules-orphan-2026-10-06` DIR files=1 bytes=62；旧路径 `archify-out` / `.qoder-credits` / `ui-out.txt` / `node_modules` 均「已移走」
- **旧路径出现性质核查（逐处判读）**：全部为**历史性引用**，无一处把旧路径当「当前状态」——
  `PROJECT.md:101`「原 `archify-out/`」、`:103`「原 `.qoder-credits/`」、`:142-147`「已办…→」、`MEMORY.md:155-158`「已归位（批次 B2）…→」、`TODO.md:116-118`「已归位/已移入…→」。
- **判定**：**证实（PASS）**——见 `VERIFY-FINAL.md` §13。
- **注**：`archive/README.md:18-19`（A5/A6 映射）与 `:48-50`（守恒 PASS + 根目录无残留 + 映射无丢失）已完整登记批次 B2。
