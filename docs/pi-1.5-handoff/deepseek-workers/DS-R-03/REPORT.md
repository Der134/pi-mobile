# DS-R-03 独立审核报告：DS6 阶段A（批次 3，2026-11-06）

**结论（建议，非批准）**：DS6 阶段A 的离线部分可按其声明范围接受；阶段A 的核心目标（平板真实 UI 采集可达）**BLOCKED**，且阻断原因经我独立佐证为**目标平板当前物理不可见**，不是采集工具或 App 语义代码。未发现 P0/P1/P2；发现 8 项 P3 与 3 条 NOTE。该交付不构成任何设备采集、Phase B、手机矩阵或正式恢复证据。

**FACT｜交付身份**：DS6-after-lead16 目录 37 文件；SHA256.json 声明 36 行（selfIncluded=false），清单 sha256=0a917401b7b1310041b515a996fa6bc9d6a74e4d0214a9a5661b61f1411345b0。我两遍独立读取：36/36 行 sha256/bytes 全匹配、0 未列文件、磁盘恰好 37=36+SHA256.json。另用 PowerShell Get-FileHash 对该 36 行做跨工具复算：checked=36、mismatch=0，与作者“双读+跨工具复算 0 不一致”一致。

**FACT｜固定输入与旧身份 APK（独立复算）**：candidate-source.zip=427,334,154 B/7deca59b…，与 FIXED-INPUTS 一致；旧身份 APK=192,885,617 B/59617510…34555a、testzip=OK；aapt2 badging=package com.pipocket.pipoc.lead.debug、versionCode 253、versionName 1.4.4-debug、minSdk 24/targetSdk 36；apksigner=1 个 v2 signer、CN=Android Debug、cert SHA-256=b6cde0ba…e7ffc3；APK 仅 arm64-v8a；APK 内 pi.tgz/npm.tgz/engine_manifest.json/lens-assets.tgz/lens-assets-manifest.json 与解包源码对应成员逐字节相同（我直接解 ZIP 比对 5/5 equal）；installed-base.apk 与 APK 同哈希 59617510…；libast_grep.so=ea4964fa…62235def（51,954,736 B）。作者“三处一致（APK/回拉件/构建件）”中我能回源的两处成立，第三处（构建产物）由 FINAL16/APK.json 记录同哈希佐证。

**FACT｜平板不可见（独立佐证）**：DEVICE-STATE 三次 adb devices -l 采样（15:19:26/34/42，间隔 8 s）stdout 逐字节相同（我复算 md5=3b2765aa…5556），只有 emulator-5608；目标 serial 02888C1205441540 三次均不在。宿主 Get-PnpDevice 的 ADB 接口输出为空，adb mdns 只有该模拟器；emulator 进程 cmdline 为 -avd ds2r4 -port 5608 -no-window（DS2 的专用机），本轮 OPERATIONS 中 adb 调用仅 devices/mdns（全局只读），无任何针对模拟器或平板的设备命令。我另用非 ADB 的宿主 PnP 查询复核当前状态：ADB 接口=0、含平板 serial 的 PnP 设备=0。

**FACT｜5 节点缺口（我按归档原始文件复算）**：FINAL16/tablet 下实际有 **5 份** layout dump（launch/second/semantics/manual-nav/manual-recover），不是报告与 OPEN-ITEMS 写的 6 份。我逐份重算：每份都是 3 个窗口；PiPocket 窗口 title=PiPocket、type=APPLICATION、active=true、focused=true、bounds=[0,0][3200,2136]、content 恰好 4 个装饰层节点（3×FrameLayout+1×LinearLayout，仅 android:id/content，无文本/desc）；另有 1 个 50×10 的 APPLICATION 窗口含 1 个 android.view.View content-desc=窗口控制器；SYSTEM 状态栏窗口 38 个 android.widget.* 节点。合计 43 节点/3 窗口，与作者 L0/L2 数值一致；accepted-scripts/tools/ds3r1/layout.py:104-109 的采集门按“所有 APPLICATION 窗口节点总数”计数（1+4=5 < 8），preparation-latch 的失败原因“application window has too few nodes (5)”与实际一致。App 代码侧：ui/chat.dart:683-685 有 Semantics(container,label)，:1091 有 Semantics(label:发送,button:true)；MainActivity.kt:46 为 FlutterActivity；这些与作者 FACT 一致。归档缺 dumpsys accessibility/accessibility_enabled/wm size/windowingMode/原生 uiautomator XML（我在 FINAL16/tablet 内未发现相关文件或关键字），故 L4 根因为 UNKNOWN 的结论成立。

**FACT｜DS3-R3b 脚本树**：lead/ds3-r3b-acceptance-2026-11-06/accepted-scripts 实际 51 个文件；我按 SCRIPT-IDENTITIES.scriptFiles 逐项核验：51/51 匹配、0 缺失/0 多余/0 不同；fixtures/faux-server-r2.mjs=931d38f6… 与声明一致。自带 SHA256.json 只有 42 行，确有 **6 个路径**与 SCRIPT-IDENTITIES 不一致（cases/device/expectations/fakeworld/layout/session_probe），且这 6 个实测字节等于 SCRIPT-IDENTITIES、不等于自带清单；另有 9 个新文件不在旧清单中。DS6 对“内置清单过期、以 SCRIPT-IDENTITIES 为准、不改已接收字节”的处理是正确的。

**FACT｜树哈希 UNKNOWN 可关闭（我复现了两种配方）**：scriptTreeSha256=c46e7190… = sha256(json.dumps({相对路径: sha256}, sort_keys=True))（Python 默认分隔符）对 accepted-scripts 51 个文件的重算值；authorTestsTreeSha256=f1132e05… = 同一配方对 DS3-after-lead16-R3b/tests 下 13 个文件的重算值。两者均一次命中；DS6 试的 5 种候选均未命中，属配方未知而非树不可绑定。

**FACT｜OPERATIONS 与清理**：OPERATIONS 24 条，每条含 argv/cwd/时间/退出码/日志路径；交付 logs/ 覆盖了最终日志。任务根 D:/PiAndroidTemp/workspaces/DS6-20261106-151803-0lyh5e 已删除且我复读不存在；CLEANUP 记录 708 文件/547,273,966 B 逻辑量、卷空闲差额明确不归因、4 个其他 workspace 目录未触碰（现存 DS2×3、DS5×1 目录在场）。交付文本无真实凭证（唯一正则命中是 “disk-cleanup” 中的 sk- 假阳性）、无产品/测试补丁（CHANGED_FILES productPatches=[]/testPatches=[]，交付顶层无产品目录）。

## 发现

- **DS6-P3-01｜归档 dump 数量写成 6，实际 5**：REPORT §0/§5、OPEN-ITEMS TABLET-COLLECTION、UI-COLLECTION-DIAGNOSIS L2 均写“6 份归档 dump”，LAYOUT-ANALYSIS.json 自己只有 5 个 files，我穷举 FINAL16 含 window-title 的 JSON 也只有 5 份（launch/second/semantics/manual-nav/manual-recover）。数据本身一致，仅计数错。修复：改为 5 并列出 5 个路径。
- **DS6-P3-02｜归档证据没有哈希绑定，且 launch.png 记录的是“查看用缩略图”哈希**：UI-DIAG evidenceSources 声称相关 JSON “sha256 in checks/LAYOUT-ANALYSIS.json”，但 LAYOUT-ANALYSIS 的 files 条目只有 path/bytes，无 sha256。交付内唯一相关哈希 28266349… 是作者查看图片时的缩略视图哈希；FINAL16/tablet/launch.png 原始文件实际为 3200×2136、197,015 B、sha256=ad451f1b5570771db3071539e4e115fdb616523bf593cfc85e41d8010611e758。5 份 dump 的实际 sha256（我算得）：launch=49c9384a…；second=59bc7fe2…；semantics=13d6e168…；manual-nav=a0ee94f6…；manual-recover=a31f15e6…。建议把每个归档源的 path/bytes/sha256 落盘，并把“查看缩略图哈希”和“原文件哈希”分开标注。
- **DS6-P3-03｜树哈希算法可补**：见上 FACT。建议把配方写进 SCRIPTS-AUDIT/TREE-HASH-ALGORITHM 的 close 字段（或由 leader/DS3 在 SCRIPT-IDENTITIES 注明），无需改任何已接收字节；DS6 可据此关闭 OPEN-ITEMS TREE-HASH-ALGORITHM。
- **DS6-P3-04｜失败尝试的原始日志被同名覆盖**：OPERATIONS 中 SCRIPTS-AUDIT 有 3 次尝试（exit 1,1,0）、SCRIPTS-AUDIT-R2 有 2 次（1,0），它们共用同一 stdout/stderr 路径；交付 logs/ 只保留最后一次的内容，前几次记录的 sha256（如 e3b0c442… 空 stdout、37265202… stderr）不再对应任何存档字节（我按 OPERATIONS 记录逐个映射，5 处不一致）。REPORT 说“原始失败记录保留在 OPERATIONS.jsonl”——JSONL 只有元数据，原始失败输出并未耐久。修复：后续尝试用带尝试序号/时间的日志名（如 apk-old-identity-r2 的做法），或把每次失败日志复制归档。
- **DS6-P3-05｜L0 的 dump 来源表述强于证据**：UI-DIAG L0 说归档 tablet dumps 由同一命令产生，引用 manual-state/commands.jsonl 的 2 次真实运行；但该文件只记录 2 次手动 layout（nav-pre、recover，均 exit 0、--device 02888C1205441540），其余 3 份（launch/second/semantics）在本轮交付中无对应命令记录。建议逐份标注 provenance（手动/自动/来源归档），或把 L0 结论降为“5 份 dump 形状一致，其中 2 份有本轮命令记录”。
- **DS6-P3-06｜H1 的“手机返回完整虚拟节点树”括号句缺引用**：H1 文本“……while on the phone it returned the full virtual-node tree (the archived shapes came from phone dumps)”中，本轮交付使用的归档 dumps 明确是 tablet 的（manual 命令 target 平板 serial、FINAL16/tablet 下），没有本轮交付内证据支持“phone dumps”。建议删掉括号句或补手机侧 layout dump/命令记录引用；H1 本身仍是标好的 INFERENCE，不影响 L4=UNKNOWN。
- **DS6-P3-07｜ACL 残留项“备份与撤销命令”表述不实**：.ds6-acl-20261106/ 只有 acl-report-…jsonl（16 条，16,581 B）；报告显示 repair status=refused（exit 2、fixed 0、automaticRollback=true、rollbackCommands=[]），即未做任何修改、无需回滚，也不存在备份文件。当前 docs/pi-1.5-handoff owner 仍为 Deviousness\CodexSandboxOffline（我用 Get-Acl 读取，未修改）。建议把 “备份与撤销命令在…” 改为“REFUSED，未修改任何 ACL；报告留证”，并在 OPEN-ITEMS 里明确“无 backup 文件”。
- **DS6-P3-08｜小路径与字段名**：UI-DIAG L2 引用 evidence/LAYOUT-ANALYSIS.json，实际交付路径是 checks/LAYOUT-ANALYSIS.json（交付无 evidence/ 目录）；LAYOUT-ANALYSIS 的 appWindowNodeCount=5 实为“所有 APPLICATION 窗口合计（1 controller + 4 PiPocket）”，而 PiPocket 窗口本身是 4——建议加 pipocketWindowNodeCount 或改字段说明，避免误读。
- **NOTE-01｜会话看图能力为自述**：REPORT 记“FACT: this session can view images (launch.png was actually viewed)”，交付内无法独立验证；且记录的 28266349… 是缩略视图哈希。Phase B 的真实截图目视门仍需真实设备截图 + 实际查看记录。
- **NOTE-02｜ACL 恢复目录在工作区根**：F:/workspace/pi-mobile/.ds6-acl-20261106/ 由 DS6 在指定交付目录之外创建（ACL 技能要求、已披露）；请 leader 决定留存/清理；当前 ACL 未被修改。
- **NOTE-03｜D temp 六个空目录**：D:/PiAndroidTemp/temp/ds6r1-neg-* 6 个，mtime=2026-11-06 05:47:16–21，均为空、0 条目；DS6 声明未触碰，我核查当前状态与其一致；归属仍 UNKNOWN，建议保留给原主或按规则另行确认，不擅自删。

## 分层结论

| 层 | 结论 |
|---|---|
| 交付完整性（36 行/双读/跨工具） | PASS |
| 固定输入（源码 zip、三资产、旧 APK 字节/包名/签名/ABI/内资产） | PASS（独立复算） |
| 平板可见性（3 次采样 + PnP 无 ADB 接口 + 无设备命令） | PASS（归档 + 我当前非 ADB PnP 复核） |
| DS3-R3b 脚本树（51/51、fixtures、内置清单过期识别） | PASS（并纠正为可复现树哈希配方） |
| 5 节点缺口诊断（原始 dump 复算、App 语义与 FlutterActivity 佐证、L4=UNKNOWN） | PASS，计数/哈希/来源表述见 P3 |
| Phase B / 真实采集 / 手机 / 正式恢复 | UNKNOWN，保持 BLOCKED/WAITING |

## 给 leader 的建议动作

1. 接受本交付的“阶段A 离线 + 平板 BLOCKED”范围：不作为设备证据，不解除 DS6 阶段B 门；等平板接入、DS5 冻结且 leader 接收后再做 Phase B。
2. 建议让 DS6 在下一次窄修订中修 P3-01/02/03/04/05/07（证据计数/哈希/来源/日志命名/ACL 文字）并关闭 OPEN-ITEMS 的 TREE-HASH-ALGORITHM；P3-08 为路径/命名小修；P3-06 为措辞。
3. 建议 leader/DS3 在接收记录中明确 accepted-scripts 以 SCRIPT-IDENTITIES 为准（内置 SHA256.json 过期，6 路径），或提供补丁后重生成的清单；不要在被接收字节里改清单。
4. ACL：docs/pi-1.5-handoff 仍由 CodexSandboxOffline 拥有，DS6 的 repair 是 REFUSED、未改 ACL；如需长期修复，请用户/leader 决定是否另行处理；.ds6-acl 目录与 D temp 六个空目录按 NOTE 处置。

## 边界声明

本报告是审核建议；最终接收/范围由用户与 leader 决定。我未修改共享产品、DS6 交付、accepted-scripts、派发包或 ACL；未发任何 ADB 命令、未操作平板或模拟器、未调用真实模型、未读用户凭证。所有探针在我的 D 根执行，归档后按精确路径删除并复读不存在。
