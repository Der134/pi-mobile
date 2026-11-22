# DS6 返工 R1：阶段A 文档/证据记录返工（R-DS6-01～10）

**范围（FACT 事实）**：本目录是 `DS6-after-lead16` 的返工交付；旧目录**只读、未覆盖**，仍是 R0 权威。本轮只做 R-DS6-01～10 的文档/证据记录/审计日志命名改动；不改产品字节、不改 accepted-scripts 51 文件字节、不重跑设备采集、不把任何 BLOCKED 改成通过。旧红例（R0 失败/未通过项）全部保留。

**本目录基线**：R0 交付 36 文件逐字节复制为基线，除本报告列明的改动外未动；逐文件哈希见 `SHA256.json`（自排除、双读）。

## 0. 结论摘要

| 项 | 状态 | 依据 |
|---|---|---|
| R-DS6-01～10 | **全部按关闭判据完成**（见 §1 映射表） | 各行的 evidence 文件 + `checks/R1-VERIFY.json` |
| Phase A 采集可达 | **BLOCKED 未变**（无任何 R1 dump/截图/probe-state 证据） | §3；未被文档改动覆盖 |
| 平板可见性 | **FACT：R1 期间平板可见**（R0 时不可见） | `checks/DEVICE-STATE-R1.json` |
| R3b accepted-scripts | **51/51 逐字节不变** | `checks/R3B-RECHECK.json` |
| 树哈希配方 | **两棵树均复现成功**（`c46e7190…` / `f1132e05…`） | `checks/TREE-HASH-RECIPE.json` |

## 1. 旧 finding ID → 改动 → 证据文件 → 关闭判据

| 编号（旧 ID） | 改动 | 证据文件 | 关闭判据 | 状态 |
|---|---|---|---|---|
| **R-DS6-01**（DS6-P3-01） | 全部"六份归档 dump"表述改为 **5 份**；列出 5 个路径；保留每份 3 窗口/43 节点/PiPocket 4/controller 1/status 38 | `checks/DUMP-COUNTS.json`、`checks/ARCHIVE-HASHES.json`、`checks/LAYOUT-ANALYSIS.json`（files=5）、`checks/UI-COLLECTION-DIAGNOSIS.json`（dumpCount=5） | 交付内 dump 计数=5 且 = `LAYOUT-ANALYSIS.files` 数（本目录复查通过，0 处旧"六份"表述） | CLOSED |
| **R-DS6-02**（P3-02） | 为 5 份 dump、`preparation-latch.json`、`manual-state/commands.jsonl`、`DEBUG-SEMANTICS*.json`、`launch.png` 原始文件记录 path/bytes/sha256；缩略图与原图分开 | `checks/ARCHIVE-HASHES.json`、`checks/LAUNCH-PNG.json` | 每个被引用归档路径在交付内有 sha256 且与 F: 复算一致（见 `R1-VERIFY.json`）；原图 `ad451f1b…`/3200×2136/197,015 B 与查看缩略图 `28266349…`/2506×1673 分列 | CLOSED |
| **R-DS6-03**（P3-03） | 写入树哈希配方与可复算命令；关闭 TREE-HASH-ALGORITHM | `checks/TREE-HASH-RECIPE.json`、`checks/SCRIPTS-AUDIT.json`（`treeHashRecipe`；旧 5 候选择保留为 `treeHashAttemptsR0`） | 按配方复算两树均命中：51 文件=`c46e7190…`、R3b tests 13 文件=`f1132e05…` | CLOSED |
| **R-DS6-04**（P3-04） | R1 每条操作使用唯一 attempt 日志名并全部归档；R0 覆盖问题单列历史 | `OPERATIONS.jsonl`（R1 记录）、`checks/R1-LOG-MAPPING.json`、`checks/R0-LOG-INTEGRITY.json`、`ops/R0-OPERATIONS.jsonl` | R1 操作日志哈希映射 0 不一致；R0 的 4 处不一致与两条根因写明历史、不重标为匹配 | CLOSED |
| **R-DS6-05**（P3-05） | 逐份 dump 标 provenance：2 份有 `commands.jsonl` 实跑记录（exit 0、`--device 02888C1205441540`）；3 份 archive-only | `checks/DUMP-COUNTS.json`（provenanceSplit）、`checks/UI-COLLECTION-DIAGNOSIS.json` L0 | L0 不再把 5 份都断言为同命令产生；逐份 provenance 可核（recorded 0+2、archive-only 3） | CLOSED |
| **R-DS6-06**（P3-06） | 删除 H1 中"archived shapes came from phone dumps"的无出处括号句，改记 pinned fixtures 出处设备 UNKNOWN | `checks/UI-COLLECTION-DIAGNOSIS.json`（H1 `originEvidence`） | H1 无无出处手机断言；L4 仍 UNKNOWN | CLOSED |
| **R-DS6-07**（P3-07） | 改为：REPAIR_REFUSED（exit 2、fixed 0、automaticRollback=true、rollbackCommands=[]），**未修改任何 ACL**；仅 acl-report jsonl 存在、无 backup 文件；留存决定交 leader | 本报告 §1 此处 + `OPEN-ITEMS.json`→`ACL-RESIDUAL`、`ops/`| 文字与报告字段一致；不再声称有备份/撤销命令 | CLOSED |
| **R-DS6-08**（P3-08） | 路径改 `checks/LAYOUT-ANALYSIS.json`；新增 `pipocketWindowNodeCount=4`，保留 `appWindowNodeCount=5`=controller 1+PiPocket 4 | `checks/LAYOUT-ANALYSIS.json`、`checks/UI-COLLECTION-DIAGNOSIS.json` L2 | 被引路径存在；计数命名无歧义；采集门仍 5<8 | CLOSED |
| **R-DS6-09**（NOTE-01） | "可看图"改为自述 + 查看事件记录（附件哈希/尺寸）；Phase B 真实截图目视另行落盘 | `checks/IMAGE-VIEW-EVENTS.json`、`INPUTS.json`→`modelAndTooling.imageViewing` | 不再把自述当已审 FACT；事件可追溯（原图 vs 实际查看缩略图分列） | CLOSED |
| **R-DS6-10**（NOTE-02/03） | 记录 `.ds6-acl-20261106` 与 6 个 `ds6r1-neg-*` 空目录的处置责任，不擅自删 | `OPEN-ITEMS.json`→`NOTE-ACL-DIR`、`NOTE-TEMP-DIRS` | 两条 NOTE 各有 owner 与 closeWhen | CLOSED |

## 2. 关键复核数据（FACT 事实）

### 2.1 5 份归档 layout dump（全部存在、数值一致）

| 文件 | bytes | sha256 | provenance |
|---|---|---|---|
| `launch-layout.json` | 6,269 | `49c9384a…c1f20` | archive-only |
| `second-layout.json` | 6,269 | `59bc7fe2…c4f0` | archive-only |
| `semantics-layout.json` | 6,250 | `13d6e168…d9c25` | archive-only |
| `manual/layout-nav-引擎-pre-a6dac586fe.json` | 6,250 | `a0ee94f6…6298a7` | **实跑记录**（exit 0，`--device 02888C1205441540`） |
| `manual/layout-recover-e7c7d53639.json` | 6,269 | `a31f15e6…543c4c` | **实跑记录** |

每份：3 窗口 / 43 节点（PiPocket 4 + 窗口控制器 1 + 状态栏 38）；APPLICATION 窗口合计 `appWindowNodeCount=5`、PiPocket 单独 `pipocketWindowNodeCount=4`。门值仍 `5 < 8`。

另：`preparation-latch.json` 234 B `6a872c8d…`；`manual-state/commands.jsonl` 1,487 B `5759b2e3…`（2 条真实命令记录）；`DEBUG-SEMANTICS.json` 340 B `9045dadc…`；`DEBUG-SEMANTICS-CALLS.json` 290,518 B `aae0d6ec…`；`DEBUG-SEMANTICS-INVOKE-CALLS.json` 1,101,511 B `2b737ae5…`。

### 2.2 launch.png：原图 vs 实际查看的缩略图

- **原图**（F: 固定归档）：3200×2136、197,015 B、sha256 `ad451f1b5580771db3071539e4e115fdb616523bf593cfc85e41d8010611e758`。
- **R0 会话实际查看的**：工具归一化预览 2506×1673、sha256 `28266349fbe725d8fe085d1224efc427b1dcc21b5cf669ef9bce39aa7042ee2f`（不是原图字节）。
- 二者在 `checks/ARCHIVE-HASHES.json`、`checks/LAUNCH-PNG.json` 分列。

### 2.3 树哈希配方（R-DS6-03 关闭依据）

```
sha256(utf8(json.dumps({relpath: sha256hex}, sort_keys=True)))   # Python json.dumps 默认分隔符 ", " 与 ": "
```
- 51 文件（accepted-scripts，逐文件字节=R3b 后像）→ `c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5` **命中**。
- 13 文件（`F:…\DS3-after-lead16-R3b\tests`）→ `f1132e05cf585c854324dee2e12657e3050bbd5d365410ee2375b61715bcac04` **命中**。
- 可复算命令见 `checks/TREE-HASH-RECIPE.json`→`reproduceCommand`。

### 2.4 accepted-scripts 不变（FACT 事实）

51/51 与 `SCRIPT-IDENTITIES.json` 逐字节一致；fixture `faux-server-r2.mjs`=`931d38f6…2652d` 一致（`checks/R3B-RECHECK.json`）。R0 已记录的"内置 `SHA256.json` 6 路径过期"发现保持不变（仍以 SCRIPT-IDENTITIES 为权威）。

## 3. 平板可见性：R1 新事实（不改 BLOCKED 口径）

**FACT 事实**：本轮只读探测发现目标平板**已可见**（与 R0 的"3/3 不可见"不同，属于实时状态变化，不推断原因）：

- `adb devices -l` 3/3 采样：`02888C1205441540  device product:violin model:25053RP5CC device:violin`（贯穿采样一致；同屏另有 DS2 的 `emulator-5608`，未触碰）。
- 只读身份：Android 16 / SDK 36 / arm64-v8a / `wm size` Physical 2136×3200（竖屏原生）/ 前台 `com.miui.home`（launcher）。
- **本轮零设备输入**：无点击、无安装、无 force-stop、无设置修改、无端口转发；**未做任何采集**（R1 范围仅文档返工）。
- 因此 `OPEN-ITEMS.TABLET-COLLECTION` **仍为 BLOCKED**：没有任何 R1 dump/截图/`/probe-state` 证据；不因平板可见就改状态。
- **给 leader 的下一步**：若决定开采集轮，可直接跑 `templates/collect-preflight.py`（只读），按 `checks/UI-COLLECTION-DIAGNOSIS.json` 顺序逐层取证。此项**不在本返工范围内**。

## 4. 日志完整性（R-DS6-04）

- **R1**：每条操作一个唯一 attempt 日志名（`r1-probe-attempt1`、`r1-probe-extended-attempt2`、`r1-build-attempt1`、`r1-validate-attempt1`、`r1-publish-attempt1`），R1 `OPERATIONS.jsonl` 记录的 stdout/stderr sha256 与 `logs/` 内同字节文件 **0 不一致**（`checks/R1-LOG-MAPPING.json`）。
- **R0 历史**：`OPERATIONS.jsonl` 原 24 条保留在 `ops/R0-OPERATIONS.jsonl`（字节与 sha256 记录在案）；其中 12 条 runner 记录有日志、4 条记录存在哈希不一致，根因两条：① 3 次 `SCRIPTS-AUDIT` + 2 次 `SCRIPTS-AUDIT-R2` 复用同名日志、后跑覆盖前跑（原始失败字节不可恢复）；② `DELIVERY-ASSEMBLE` 在 runner 仍写自身 stdout 时把 `logs/*` 拷入交付，导致交付内该文件 0 B 而记录 hash 是运行后的。详见 `checks/R0-LOG-INTEGRITY.json`，**不重标为匹配**。
- 12 条 inline 记录（agent-pwsh）本来没有 runner 日志，单列在 R0 完整清单中。
- **说明（防止误读）**：`logs/r1-validate-attempt1.stdout.txt` 与 `r1-validate-attempt2.stdout.txt` 是失败尝试的原始日志，其中会引用当时尚未改净的旧表述（"6 份"字样）；按 R-DS6-04 要求失败尝试原样归档，它们属于**修复过程证据**，不是交付文档断言。当前文档与 JSON 的 dump 计数一律为 5。

## 5. 未重跑项及原因（FACT 事实）

| 未重跑项 | 原因 |
|---|---|
| `candidate-source.zip` / 旧身份 APK 重新哈希 | 冻结输入未变且在返工范围之外；R0 逐字节结论保留 |
| 设备采集 / `/probe-state` / Phase B | 返工范围明确不要求、且不得把 BLOCKED 改通过；本轮零设备输入 |
| 产品/运行期套件 | 本轮无产品字节改动，重跑无判别意义 |
| 已接收 accepted-scripts 执行 | 只做只读复核（51/51），未改、未运行其设备脚本 |

## 6. 复现与复核入口

1. `checks/ARCHIVE-HASHES.json` → 从 F: 固定归档逐文件复算（`R1-VERIFY.json` 记录 0 不一致）。
2. `checks/TREE-HASH-RECIPE.json` → 按配方复算两树。
3. `checks/DUMP-COUNTS.json` → 5 份 dump 的窗口/节点数值。
4. `checks/R1-LOG-MAPPING.json` / `checks/R0-LOG-INTEGRITY.json` → 日志哈希映射与历史缺陷。
5. `SHA256.json`（自排除）→ 本目录全部文件双读哈希。

## 7. UNKNOWN 与旧开放项（未因返工改变）

平板采集可达（本轮的 5 节点根因仍未定层：缺 `dumpsys accessibility`/`accessibility_enabled`/`wm size`/`windowingMode`/原生 uiautomator XML/Dart `SemanticsOwner`）；`/probe-state` 往返；空自有会话与 cwd；Phase B 同包验收（等 DS5 冻结 + leader 接收）；手机矩阵；正式覆盖恢复配对；`.ds6-acl` 与 `ds6r1-neg-*` 的处置。逐项 owner/closeWhen 见 `OPEN-ITEMS.json`。

## 8. 复盘（INFERENCE 推断｜建议，不改长期记忆）

1. **日志名必须天生唯一**：按 op 名复用日志在失败重试时必然覆盖；R1 起统一 `op-attemptN`，并在交付内自检映射，成本很低。
2. **自引用拷贝有时序坑**：runner 把自己的 stdout 日志目录交给被运行脚本来拷贝，会拷到"正在写的空文件"。发布脚本应在进程结束后由外层拷贝，或排除自身日志。
3. **返工假设会过期**："平板仍不可见"是 R0 时点事实，R1 实测已可见。复审应以返工时点原始样本为准，不能沿用旧断言。
4. **树哈希要写配方**：只写期望值不写构造，会让下游 worker 无法独立复核；本轮配方一行即可复现两棵树，建议后续身份清单都带 `recipe` 字段。
