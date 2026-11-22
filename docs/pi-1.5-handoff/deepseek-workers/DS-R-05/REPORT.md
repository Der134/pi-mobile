# DS-R-05 独立审核报告：DS6 返工 R1（批次 5，2026-11-06）

**结论（建议，非批准）**：DS6-after-lead16-R1 的 10 项返工（R-DS6-01～10）可按其关闭判据接受；我独立复算的关键证据全部通过，未发现 P0/P1/P2。3 项 P3（文件数口径、R1 清理可追溯性、树哈希复现命令覆盖）与若干 NOTE。旧目录 DS6-after-lead16 未被修改（36/36 行哈希不变）；DS3-R3b accepted-scripts 51/51 不变。平板在 R1 时点确已可见（我用只读 ADB 独立复核），但 R1 未做任何采集，TABLET-COLLECTION 仍应保持 BLOCKED，是否开采集轮由 leader 决定。

**FACT｜交付身份**：R1 目录 63 文件 = 62 受清单 + SHA256.json（selfIncluded=false，count=62）；清单 sha256=7d35b2d3d5f94b79a2e3eafd08e105bccc7a39a83b30602a5ee0427fbbbc9c67。我两遍全量读取 62/62 行 sha256/bytes 全匹配、0 未列、0 缺失；列明字节合计 660,612。

**FACT｜10 项返工独立复核**：
- **R-DS6-01（P3-01）**：交付文档/JSON 的 dump 计数=5：LAYOUT-ANALYSIS.files=5、DUMP-COUNTS.dumpFileCount=5、ARCHIVE-HASHES.dumpFileCount=5、UI-DIAG.dumpCount=5；我按 F: 固定归档对 5 份 dump 重算 bytes/sha256/3 窗口/43 节点/PiPocket 4/controller 1/status 38/APPLICATION 合计 5，全部一致。REPORT 内“六份”只出现在“旧表述→改 5”的对照表与失败日志说明中，无仍生效的旧断言。
- **R-DS6-02（P3-02）**：ARCHIVE-HASHES 覆盖 5 份 dump + 6 个归档文件（latch、commands.jsonl、DEBUG-SEMANTICS、DEBUG-SEMANTICS-CALLS、DEBUG-SEMANTICS-INVOKE-CALLS、launch.png）共 13 个条目；我逐条回源重算 13/13 全匹配；launch.png 原图 `ad451f1b…`/3200×2136/197,015 B 与查看缩略图 `28266349…`/2506×1673 分列。
- **R-DS6-03（P3-03）**：配方 `sha256(utf8(json.dumps({relpath: sha256hex}, sort_keys=True)))` 复现两树：51 文件=c46e7190…、13 文件=f1132e05…（后者我直接从 DS3-after-lead16-R3b/tests 13 文件复算命中）；OPEN-ITEMS TREE-HASH-ALGORITHM 标 CLOSED。
- **R-DS6-04（P3-04）**：R1 共 8 条 runner 记录、8 个唯一日志名；我逐条重算 stdout/stderr 哈希 0 不一致；R0 历史 24 条（12 runner+12 inline），保留 ops/R0-OPERATIONS.jsonl（sha c04cf940…）；我复算 R0 runner 记录哈希不匹配的记录数=4（SCRIPTS-AUDIT×2、SCRIPTS-AUDIT-R2、DELIVERY-ASSEMBLE），与 R0-LOG-INTEGRITY 声明一致。
- **R-DS6-05（P3-05）**：provenance 2 份 recorded（manual/layout-nav、layout-recover，commands.jsonl exit 0、--device 02888C1205441540）+ 3 份 archive-only；与 ARCHIVE-HASHES/UI-DIAG 一致。
- **R-DS6-06（P3-06）**：UI-DIAG H1 已删除无出处“phone dumps”句，pinned shapes 的 originDevice 标 UNKNOWN；L4 根因仍 UNKNOWN。
- **R-DS6-07（P3-07）**：ACL 残留改述为 REPAIR_REFUSED（exit 2、fixed 0、automaticRollback=true、rollbackCommands=[]）、未修改 ACL、仅 acl-report jsonl、无 backup；OPEN-ITEMS 有 leader 归属与 closeWhen。
- **R-DS6-08（P3-08）**：UI-DIAG 引用路径改为 checks/LAYOUT-ANALYSIS.json；LAYOUT-ANALYSIS 增加 pipocketWindowNodeCount=4 并注明 appWindowNodeCount=5=PiPocket 4+controller 1；门值仍 5<8。
- **R-DS6-09（NOTE-01）**：看图能力降为 SELF-REPORT；IMAGE-VIEW-EVENTS 记录原图 vs 实际查看缩略图；Phase B 每张截图单独记录目视。
- **R-DS6-10（NOTE-02/03）**：OPEN-ITEMS 有 NOTE-ACL-DIR（owner=leader）与 NOTE-TEMP-DIRS（owner unknown-owner，6 个 05:47 空目录不删）各自 closeWhen。

**FACT｜旧交付与 R3b 未变**：DS6-after-lead16 按其自带清单 36/36 行 sha256/bytes 全匹配，manifest sha256 仍=0a917401…；accepted-scripts 51/51 匹配 SCRIPT-IDENTITIES（0 missing/mismatch）、fixture=931d38f6…。

**FACT｜新事实（平板可见）独立复核**：R1 的 DEVICE-STATE-R1/日志记录 16:00:58 采样：`02888C1205441540 device product:violin model:25053RP5CC`、Android 16/SDK36/arm64-v8a、wm size 2136×3200、前台 com.miui.home；R1-PROBE-EXTENDED 日志只含 `adb devices -l`、getprop 身份、`wm size`、`dumpsys window` focus 等只读查询。用户本轮明确允许我使用设备后，我在 16:13 用只读 ADB 独立复核：设备列表/序列号/model/violin/Android 16/SDK36/arm64/wm size 与 R1 完全一致（emulator-5608 也在线，未操作）。我未做任何输入/安装/设置变更/采集。

**FACT｜清理**：R1 操作记录 CLEANUP-OWN-D-TASK-ROOT：exact path `D:/PiAndroidTemp/workspaces/DS6-R1-20261106-155854-ycavsh`，77 文件/792,251 B，absence reread=true；我复读 workspaces 下无 DS6 前缀目录。日志 logs/R1-cleanup-console.log 保存完整记录；OPERATIONS 该条 argv 使用占位符、细节在控制台日志中。

## 发现

- **DS6R1-P3-01｜文件数口径**：R1 汇报写“新目录 62 文件”，实际磁盘 63=62 受清单+SHA256.json（selfIncluded=false）。与 R0/DS5 同类措辞问题；建议写“62 受清单 + 1 清单自身（共 63）”。
- **DS6R1-P3-02｜R1 清理记录可追溯性**：OPERATIONS 的 CLEANUP 条目 argv 使用 `<R1 own task root>` 占位符，精确路径/77 文件/792,251 B 只在 logs/R1-cleanup-console.log 内；建议在 OPERATIONS 记录内联 exact path/fileCount/bytes 或显式 field 指向日志。
- **DS6R1-P3-03｜树哈希复现命令覆盖**：TREE-HASH-RECIPE.reproduceCommand 只给 51 文件 script tree 的一条命令；13 文件 tests tree 的路径/命令写在 note/testFileList，但没有可直接复制的完整命令。我按 testFileList 从 DS3-after-lead16-R3b/tests 复算命中 f1132e05…；建议补 tests tree 的完整路径+命令。

## NOTE

- **NOTE-01｜“0 处旧断言”措辞**：REPORT 的“旧表述→改 5 份”对照表引用了“六份”，失败尝试日志（r1-validate-attempt1/2.stdout）含当时旧字样；REPORT 已明确它们是修复过程证据、当前断言=5。若要求字面 0，可改为“无仍生效的旧断言；历史引用见对照表/失败日志”。
- **NOTE-02｜R0 旧日志保留**：logs/device-state.stdout.txt 是 R0 的“3/3 不可见”记录（tabletPresent=false）；R1 可见性证据在 logs/r1-probe-extended-attempt2.stdout.txt。两者按历史保留是正确做法，但读者应引用 R1 文件。
- **NOTE-03｜设备使用边界**：用户本轮允许使用设备；我的设备动作仅限只读身份查询（adb devices -l、getprop、wm size、dumpsys window focus），未输入、未安装、未改设置、未采集。采集轮（若开）仍应由 DS6 在 leader 决定后用 templates/collect-preflight.py 执行；我不以只读探测替代 DS6 采集证据。
- **NOTE-04｜R1 交付不含产品/测试补丁**：CHANGED_FILES 只含本轮回执文档/证据，旧交付与 accepted-scripts 未改；本轮为文档/证据返工。

## 分层结论

| 层 | 结论 |
|---|---|
| 交付完整性（62 行双读、旧目录 36/36 未变、R3b 51/51） | PASS |
| 10 项返工关闭判据（计数/哈希/树/日志/来源/ACL/看图/notes） | PASS（独立复算；3 P3） |
| 归档哈希绑定（13/13 回源） | PASS |
| R0 历史与唯一日志（8/8、0 不一致、R0 4 条记录缺陷保留） | PASS |
| 平板可见性（R1 只读样本 + 我的独立只读 ADB 复核） | PASS（FACT：可见；但未采集） |
| TABLET-COLLECTION / Phase B / phone / 正式恢复 | BLOCKED/UNKNOWN（R1 未做，保持） |

## 给 leader 的建议动作

1. 接受 R1 为 DS6 阶段A 的返工修正；旧 R0 交付仍按原范围（BLOCKED）引用，不用 R1 覆盖。
2. 平板已可见且身份经我独立复核；若开采集轮，建议 leader 明确：由 DS6 在唯一 nonce 下运行 templates/collect-preflight.py（只读），逐项记录 wm size/dumpsys accessibility/uiautomator XML/AndroidCLI layout/Dart SemanticsOwner/实际尺寸截图，再决定是否进 Phase B。
3. 建议 DS6 在下次窄修订中补 P3-01/02/03（口径、清理字段、树复现命令）；不影响本轮回执接收。

## 边界声明

本报告是审核建议；最终接收/范围由用户与 leader 决定。我未修改 DS6 R0/R1 交付、accepted-scripts、产品/共享源码；未安装包、未改设备设置、未做采集；设备访问仅按用户本轮授权做只读身份查询并记录。所有探针在我的 D 根执行，归档后按精确路径删除并复读不存在。
