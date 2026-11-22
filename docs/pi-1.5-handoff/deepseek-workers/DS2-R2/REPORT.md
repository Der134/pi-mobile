# DS2-R2 报告：真实 App 设备脚本链路修复 + 公开恢复组合证据

> **Worker**：DS2-R2（DeepSeek，thinking on；无设备操作）｜**日期**：2026-11-05/06
> **交付目录**：docs/pi-1.5-handoff/deepseek-workers/DS2-R2/
> **输入**：DS2-R1 整包（SHA256.json 自身 = 5d6c444b...dfa966b，64 项逐项复核 0 差异）、C3-R4 candidate-source.zip
> （SHA256 = 9cba3213...c5da2c，600 成员，zip test+路径安全通过）、lead/deepseek-r1-review-2026-11-05 的
> DS2-SCRIPTS-REVIEW / DS2-PRODUCT-REVIEW / DS2-R1-SCRIPT-PROOFS / small-fixes / LENS-STACK-TEST / STACK-red+green / ANALYZE。
> **本轮工作根**：C:/Users/12648/AppData/Local/Temp/ds2r2-20261105-qks_qqbn（交付后清理；不在交付内）
> **不批准自己的交付**：本报告只是 R2 证据与待审材料，不是 leader 验收，也不是设备通过。

## 0. 结论（先读）

1. **FACT**：R1 的 5 个无设备拒收见证在 R1 字节上由 lead 证明脚本原样复现（0 设备动作、破坏性命令只进 fake transport），
   见 checks/02-red-leader-proofs/（DS2-R1-SCRIPT-PROOFS.json、DS2-R1-FRESH-INIT.stderr、脚本副本哈希）。
2. **FACT**：R2 已修 App 主入口生命周期：一个 series 持久绑定同一 prepare 身份/nonce/设备/包/APK/fixture；
   prepare→capture 不再因随机 run id 必然不衔接；prepare/capture 未提供 verdict 时不再被 setdefault 留成 None/PASS。
3. **FACT**：capture 现在读取本轮 adb pull 到本机的 XML 文件（核 dump/pull exit、文件存在/可解析/哈希），
   pull stdout 不再当 XML；截图存 PNG 并回读尺寸/哈希；新增人工目视门（AWAITING_VISUAL_CONFIRM，exit 4），
   只有 confirm-visual 的 sha 与磁盘文件一致后 capture 才 PASS。
4. **FACT**：verify 删除父进程恒真分支，改为显式 checks（事件 pid/starttime/cmdline/uid 对 /proc 引擎身份、
   父进程是 App、13 卡必须是 13 个互异非零 bounds 节点、截图文件存在且 PNG 尺寸=本轮显示、dump 文件回读、
   visualConfirmed/矩阵语义）；错误父进程/纯文本假卡/缺失 PNG 均 FAILED。
5. **FACT**：fixture 与 verifier 的数据形状统一为真实事件形状：mark 的 kind/commentInserted 只来自独立
   disposition 事件并按同一 callId 与 tool_result 关联；blocking/advisory 计数由 fixture 从真实 tool_result 文本派生；
   缺字段返回 UNKNOWN 而不是 PASS。矩阵正控由**实际 fixture 代码执行**（仅 mock pi runtime/pi-ai API）产出的事件建立。
6. **FACT**：fresh-faux 的 stage is not defined 已修（从 DS6_FRESH_STAGE 或 workspace/fresh-stage.txt 读取并校验）；
   A/B/C 在同一 series 下各有独立 run_id+nonce+boundary，prepare 有真实写入/切换入口，verify-fresh 用实际事件判定。
7. **FACT**：公开 workspace 统一了所有权保护：/sdcard 路径在创建/写/删前复读 readlink -f、真实路径包含关系、
   owner 全字段（series/run/nonce/包/serial/APK/workspace/createdBy）；固定扩展名已存在即 BLOCKED 不覆盖；
   cleanup 只删本轮创建内容，extensionPath 不再是任意 bundle 直通 rm。
8. **FACT**：设备 canary 改为**自己可控样本的实际字节摘要**（3 个固定字节文件 sha256/bytes 前后对比，含"同路径改内容"负例）；
   用户区只做 stat 元数据（name/size/mtime，contentRead=false），不读取/不声称 auth/settings/models/mcp 内容。
9. **FACT**：产品代码本轮 **无改动**（无产品补丁）；只新增公开 EngineSetup.resetEngineAssets 组合测试。该测试在 Linux/Dart
   3.13.4（WSL Flutter 3.47.5）实跑 PASS：坏 lens 残留 → 公开 reset → 实际 ensureLens → quarantine 最终内容、假 pihome canary
   与并发边界均断言；并如实记录 retainLatestAssetQuarantine 的裁剪范围（保留较新 lens 隔离，较早的 pi/npm 隔离被裁掉）。
10. **UNKNOWN**：真实 App 的 13 工具/页面终态/截图目视/重置现场/fresh 三进程/Android native 链接未执行（无设备）；由 DS6 按
    ds6/APP-WORKFLOW.md 执行后由 leader 判定。任何"设备 PASS"都不在本轮。

## 1. 输入与基线复核（FACT）

- **FACT**：C3 source zip SHA256 = 9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c（358,422,193 B），
  zipfile.testzip()=None、600 成员、无绝对/.. 路径 → 解包到自有 TEMP。
- **FACT**：DS2-R1/SHA256.json 自身 = 5d6c444b42997c67a225e2c93f219a84e836a3536618ee0b8f6561ab7dfa966b；
  64 行文件逐项 sha256/bytes 全部匹配，无 unlisted/missing，双读一致。见 checks/00-input-preflight.json。
- **FACT**：patch replay（check→apply，git -c core.autocrlf=false apply）product-r1-vs-c3r4.patch、tests-r1-vs-c3r4.patch
  均 exit 0；12 个 POST-IMAGES 逐项 sha256 匹配（checks/01-patch-replay.json）。
- **FACT（纠正 R1 REPORT 的口径）**：12 个后镜像实际是 **6 项与封存 DS2 逐字节相同 + 6 项 changed/new**
  （changedInR1=6，含 lens_assets/lens_reset_recovery_test 2 个新文件；sameAsDS2=null）。不是 R1 REPORT §2 写的
  "8 相同 / 4 改"。路径与 hash 明细见 checks/01-patch-replay.json.postImages。
- **FACT**：lead small-fix DS2-R1-small.patch check→apply 均 exit 0；engine_setup.dart SHA256 =
  7bacd3be6943cb7f1a19b2c42a41d788b8809e9c9aa2400907a8f087d6442ccc，与该小修预期一致，未撤销。
- **FACT**：输入行尾保留：C3 产品 lib 文件本身为 CRLF，patch 后仍 CRLF（新增行随 patch 为 CRLF）；pubspec.lock/test 文件 LF。
  产品文件未做整文件行尾转换。
- **FACT**：Windows 61/63 与 Linux 两 heavy 文件是 R1 在**未改产品字节**上的既有证据；本轮产品无改动、不重复重资产套件，
  因此没有把两者拼成 63/63，也没有新造 Windows/Linux 混合结论（OPEN-ITEMS 记录为继承 R1、未重跑）。

## 2. lead 5 个拒收见证（R1 红 → R2 绿）

红证据原样复现（R1 字节）：checks/02-red-leader-proofs/DS2-R1-SCRIPT-PROOFS.json 与 DS2-R1-FRESH-INIT.stderr，
断言文本未改，仅脚本内 SOURCE/OUT 路径指到本机 TEMP（diff 见同目录 README）。

| # | R1 红见证（原判据） | R2 处理与证据（FACT） |
|---|---|---|
| 1 | 正常 prepare→capture 的 run id 必然不衔接（两次随机 make_run） | series 持久身份（common.make_series/load_series + new_stage_identity）；prepare/capture/verify 同一 run_id+seriesId，capture 只新增 captureId。E2E 正控 witness1 PASS；旧行为由 checks/02 原样记录（prepareRunId≠captureRunId → InputRejected）。 |
| 2 | 错误父进程+普通文本+不存在截图仍 PASS | verify 恒真分支删除；经 capture 证据变异后：wrongParent→FAILED（engineIsChildOfAppProcess=false）、plainTextBlob→FAILED（allToolCardsInUi=false）、missingPng→FAILED。witness2。 |
| 3 | 无 ownership 仍生成 rm -rf 并 PASS | cleanup 先 verify_public_workspace（readlink/realpath/owner 全字段）再动作；缺 owner→REJECTED/BLOCKED 且 0 破坏性命令、workspace 保留。witness3。 |
| 4 | 真实 fixture 字段无法通过 mark 判据 | fixture 只把 kind/commentInserted 写在 disposition 事件；verifier 按 callId 关联 tool_result+disposition。实际 fixture 执行产出事件 verify_matrix=PASS（blocking/advisory 计数真实存在）；反向注入 kind/commentInserted 到 tool_result 的测试专属形状=FAILED。witness4。 |
| 5 | fresh stage 未定义，初始化失败 | fresh-faux 声明/校验 stage（env 或 fresh-stage.txt）；实际 fixture 三阶段执行成功；A/B/C 独立 run identity + 统一 series，verify-fresh PASS；同 pid/删状态负例 FAILED。witness5。 |

## 3. 关键实现（脚本，无设备）

- **series 身份**（ds6_common.py）：make_series/load_series/save_series/new_stage_identity；EXPECTED 与已准备 series
  的 serial/package/kind/apkSha 不一致即 REJECTED。make_run 仍只给独立 stage 脚本用；app main 用 series。
- **主入口**（ds6_app_runner.py）：prepare/capture/confirm-visual/verify/verify-fresh/cleanup；
  prepare→capture→verify→cleanup 全链路由**实际 main 子进程**测试（见 §5）。
  prepare/capture 返回显式 verdict；无 verdict 的 stage 判 FAILED。
- **capture**：uiautomator dump（设备文件）+ adb pull 到本机 -> 校验 pull exit、文件存在、大小、可解析 XML、sha256；
  screencap 存 PNG 并 PNG 头解尺寸/sha；截图后写 visual-confirm-request；人工确认后才 PASS（确认绑定截图 sha 集合）。
  capture 阶段重新核 engine 进程：pid/ppid/uid/starttime/cmdline（/proc）与事件 fixture_start 的 self-identity 完全一致；
  父 cmdline 必须是 App（app_process 或包名）；standalone CLI（父 shell）阻塞。
- **verify**：纯离线；重读 capture 记录的 dump/screenshot 文件并重算哈希；13 卡=13 个互异节点（同节点含多个工具名不算卡；
  全屏 90% 以上的节点排除；bounds 必须非空）；错误父进程/旧卡/纯文本/不存在或旧 PNG/尺寸错误均 FAILED；
  App 通道 evidenceChannel=app_engine_service；CLI 探针单独为 standalone_cli_not_app。
- **workspace/cleanup**：public 路径固定前缀+run 子目录；创建前不存在、owner 双份（workspace+run 根）写入并回读；
  每阶段重读 realpath(prefix/run/workspace 相等) 与 owner；预存固定扩展名→BLOCKED；cleanup 先做完全部安全 check，
  失败则零删除；成功后复读 workspace/run 根消失、extensions 列表=pre-state、settings sha 不变、前缀保留。
- **events/fixtures**：矩阵/新鲜 fixture 增加 series_id、/proc self identity、真实文本派生的 blocking/advisory 计数、
  identity/disposition 的 callId、fixture_final stage；sample.ts 加入真实 blocking 诊断（TS2322）与 advisory（TS6133）。
  验证器：blocking 必须真实出现且被确认（缺字段=UNKNOWN）、defer 字节不变、defer 不持久（后续诊断仍报 6133）、
  suppress 写注释且抑制后到 restore 前不再报 6133、restore=initial、fixture_final 仅辅助且必须最后。
- **canary**（ds6_canary.py + ds6_lens_assets.py）：受控样本字节摘要 create/verify；用户区仅 stat 元数据
  （contentRead=false）；reset-check 把内容级判据限定在受控样本。
- **CLI probe**（ds6_cli_probe.py）：fresh 分支改为同一 series + A/B/C 独立 run 身份；verdict 无值判 FAILED；
  仅作为独立通道，不填 App 行。

## 4. 产品恢复组合（FACT，无产品补丁）

- **FACT**：本轮没有产品代码改动（app/lib 与 pubspec 均未改；无产品补丁）。只为公开
  EngineSetup.resetEngineAssets 增加组合测试 app/test/runtime/lens_public_reset_test.dart。
- **FACT（Linux 实跑）**：WSL Ubuntu 26.04 + Flutter 3.47.5 / Dart 3.13.4 实际执行
  flutter test --no-pub test/runtime/lens_public_reset_test.dart → All tests passed。
  - 坏 lens 残留（损坏 dest + 2 个 .pipocket-lens-assets-old-* + staging + 被占用工具入口）→ resetEngineAssets →
    real ensureLens 重装：manifest 文件字节、marker version=2、bin 链接指向 native。
  - 假 pihome canary（settings.json/sessions/extensions/pi-lens-state 字节）reset+ensure 前后逐字节不变。
  - 并发边界：ensureLens 与 resetEngineAssets 并发调用后再次 ensureLens 收敛，无遗留 staging。
  - **quarantine 最终内容（如实记录）**：reset 依次产生 2 份 quarantine（先 engine bundle、后 lens），
    retainLatestAssetQuarantine 只保留较新的一份 → 最终仅 lens quarantine
    （pipocket-lens-assets、pipocket-lens-bin、两个 old、一个 staging），较早的 pi-apk/npm quarantine 被裁剪。
    本轮**不扩大保留策略**，不把该行为称为"用户数据丢失"；它是否满足既定"整次重置回退材料"产品合同请 leader 判定。
    日志行：R2-QUARANTINE-SCOPE kept=... trimmed=engine-pi-npm（checks/dart/public-reset-linux.log）。
- **FACT（Windows 环境限制）**：同一测试在 Windows 上因 CreateSymbolicLink 需要特权（OS Error 1314）不能完成 bin 链接，
  已保留失败原样日志 checks/dart/public-reset-windows-blocked.log；未改系统策略、未绕过。
  因此该公开组合证据以 Linux 实跑为准（与 R1 的 Linux 测试同口径），Windows 结论保持 UNKNOWN。
- **FACT**：lead 原栈测试（LENS-STACK-TEST.dart）在补齐 C2 overlay 声明的 lens-assets.tgz（sha de3ce946...）后
  Windows flutter test = PASS，首帧 LensAssets._ensureOnce；未补该 sealed asset 时首帧是文件 IO（环境缺资产，不是产品回归），
  两次日志都在 checks/dart/。lens_startup_test.dart 4/4 PASS；dart analyze = 文本 "No issues found!" exit 0。

## 5. 无设备测试证据（FACT）

| 套件 | 命令 | 结果 |
|---|---|---|
| 原 21 负例（保留；正控改为真实 fixture 形状） | python -X utf8 test_no_device_negatives.py | **21/21 PASS**，exit 0；checks/10-negatives-21.log + tests/negative-results.json |
| R2 App runner 套件 | python -X utf8 test_app_runner_no_device.py | **9/9 PASS**，exit 0；checks/11-app-runner-no-device.log + tests/app-runner-results.json |
| 公开入口（Python） | python -X utf8 run-ds2r2-cases.py | exit 0，2/2 套件；checks/12-public-entry.log |
| 公开入口（PowerShell） | pwsh -NoProfile -File run-ds2r2-cases.ps1 | 实跑 exit 0；缺解释器时 exit 1（传播）；AST 0 错误；checks/12-public-entry*.json |
| 真实 main() 全生命周期 | fake adb 子进程调用 ds6_app_runner.py prepare→capture(AWAITING)→confirm-visual→capture→verify→cleanup | 每阶段按约定退出（4→0→0→0），verify PASS，cleanup PASS，workspace/扩展清理回 pre-state；witness1 |
| 安全负例 | 同上套件 | 错 APK/前台/截图尺寸、预存固定扩展、符号链接逃逸、prefix sibling、伪 extensionPath、错 owner/nonce/serial、旧事件、缺失/旧/错尺寸 PNG、纯文本假卡、无目视、fresh 同 pid/删状态：全部非 PASS 且危险路径零破坏性调用 |
| 真实 fixture 执行 | Node harness 执行交付 fixture 原字节（sha256 校验）于明确 mock 的 pi runtime/pi-ai | 矩阵 40 事件 verify_matrix PASS（blockingCount [1,1,1,1,1]）；fresh A/B/C 三进程 verify_fresh PASS；无 provider/网络/设备调用 |

> 这些 fake transport/Node harness 证据**不是**产品通过证据，也不是设备能力证据；只证明判据能拒绝 R1 反例、能接受真实形状。

## 6. 交付物与复现

- ds6/：R2 后像脚本（common/events/app_runner/workspace/pid/cli_probe/lens_assets/canary/preflight、fixture、APP-WORKFLOW、EXPECTED.template）。
- tests/：21 负例套件（保留原例，正控形状更新）+ 新 App runner 套件 + fake_adb/fixture_harness/app_e2e 支持 + 两个公开入口。
- patches/：device-scripts-r2-vs-r1.patch、tests-scripts-r2-vs-r1.patch、tests-dart-public-reset-vs-r1.patch
  （均 check→apply 验证；产品无补丁，见 product/NO-PRODUCT-PATCH.md）。
- checks/：输入/补丁/红见证/测试日志/Dart 证据/公开入口/清理。
- 复现：解包 C3 → 套 R1 product+tests patch → 套 small-fix → 套本目录 patches → 按 §5 命令跑。
- 交付后只清本轮 TEMP；共享仓/旧 handoff/设备未动（见 checks/13-repo-status.json 与 CLEANUP 记录）。

## 7. 仍未关闭（UNKNOWN，交 DS5/DS6/leader）

- 真机 App 13 工具、页面终态、截图目视、重置现场、fresh 三进程、Android native 链接与启动成本：DS6 执行，leader 判。
- 真实 pi-lens 是否返回 blocking/advisory 计数：fixture 以真实文本计数兜底；若二者皆无，verify=UNKNOWN。
- /sdcard 在目标 Android 版本的真实可写性（scoped storage / manage external storage）：DS6 现查。
- 许可证/闭包（290≠217≠link set）与 Windows 61/63、Linux heavy 套件：本轮无产品改动，未重复搜集/重跑，继承 R1 证据。
- retainLatestAssetQuarantine 双 quarantine 保留范围是否符合产品合同：需 leader 决定是否最小修（本轮未改策略）。

## 8. 复用教训建议（交 leader，不自行升级）

1. 设备脚本的"同一系列身份"必须是一等实体；任何每阶段 make_run() 都会让跨阶段证据必然断裂。
2. 判据里出现 x or True、len(list)>0、substring in joined_text 这类"看起来检查"的写法，应视为 P1 反例入口。
3. fixture 与 verifier 共享事件 schema 时，只允许用同一事件 ID 关联，不得让测试构造器给正控补真实产物没有的字段。
4. Windows 上符号链接测试天然受特权限制；"Linux-only"要显式写进测试注释和报告，不能把环境限制误报成产品失败/通过。
