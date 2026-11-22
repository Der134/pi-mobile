# DS2-R1 报告：真实公开恢复路线 + 可审计设备验证（固定 pi-lens 4.4.8）

> **Worker**：DS2-R1（原 DS2 返工，thinking on；无设备操作）｜**日期**：2026-11-05
> **交付目录**：docs/pi-1.5-handoff/deepseek-workers/DS2-R1/
> **原封存交付**：deepseek-workers/DS2（只读，未修改；628 文件 / SHA256 清单 0e3cb327…753f7）
> **本轮输入计划**：lead/deepseek-review-2026-11-05/RETURN-DS2.md（DS2-REVIEW 的 P0/P1 返工单）

## 0. 结论（先读）

1. **FACT**：公开恢复路线已打通并经真实 Linux 事务测试全绿（70+ 断言）：停引擎 → 损坏/缺 LSP/符号链接/占用/失败提交 → App 内「重置引擎资产」→ 重新安装 → ensure 恢复；含 P1 现场「无 dest + 两份 `.pipocket-lens-assets-old-*`」：ensure 仍明确拒绝（不猜删），`LensAssets.reset()` 把它俩整体移入 quarantine（不删除）后重装成功，marker version=2、files=1678、用户 canary（pihome/settings/sessions/pi-lens state/extensions）逐字节不变。
2. **FACT**：reset 现在覆盖 lens 资产（此前只覆盖 engine bundle 的 P1 已修）：`EngineSetup.resetEngineAssets` = forceResetBundle + LensAssets.reset + extractPi(force) + retainLatestAssetQuarantine；且 EnginePage 在 **crashed** 状态也显示/放行重置（此前只在资产未就绪时可用）。
3. **FACT**：同进程准备合并与 stop/forceReset 时序已加闸：`LensAssets` 按 support 路径串行 ensure/reset；并发 ensure 只安装 1 次；安装进行中 reset 必须等待，**不回收在用 stage**；reset 之后 ensure 可重装。
4. **FACT**：设备脚本按 P1 全部重写（独立增量，未在设备执行）：严格 EXPECTED（64hex/非空/kind/版本/serial/包名一致；debug≠formal）、每 stage 入口强制本轮 preflight 并拉取设备已装 base.apk 哈希比对、工作区只能由脚本在 App 私有 ds6-probe/<run-id>/ 创建（normalize/realpath/ownership nonce；reject /、support root、pihome、别的包或 run、..、空）、prepare/cleanup 同一校验、绝不对未校验路径执行 rm -rf、PID 清理先验 starttime/uid/cmdline/run nonce/workspace 否则只报告不 kill、事件按 run-id+nonce+启动字节边界绑定并拒绝旧 fixture_final/旧日志、fresh 用 A→B→C 三个真实新进程并保留同一项目/状态、矩阵按工具语义（isError/真实输出/文件前后字节/诊断确认数/restore）判定。
5. **FACT**：无设备负例套件 21 用例全绿（fake transport，零真实命令）：危险/跨边界/符号链接目录、错 APK、空/占位哈希、旧 run/旧 final、全工具 error、重复 callId、缺 session/restored、fresh 同 pid/删状态、1679（含 marker）计数等全部被拒或 FAILED；正向控制通过。原文 checks/negative-results.json。
6. **FACT**：在**最终字节**上重跑：15/15 resolver（route 结果 sha=1e3f5dd4…，与封存一致）、4/4 lens startup（flutter test）、dart analyze「No issues found!」、Linux 3 个 asset 测试全绿（R1 70+ 断言 + 封存 8 FACT + 5 PASS）；Windows 官方 logic runner 在本机 **挂起**（见 `7，已如实记录，未用 Linux 结果拼成 63/63）。
7. **UNKNOWN**：真机 App 通道 13 工具、页面证据、重置现场、fresh 三进程必须由 DS6 按 ds6/APP-WORKFLOW.md 执行；DS2 无设备，未执行、不自报 PASS。

## 1. 返工项对照（RETURN-DS2.md 14 条）

| # | 要求 | 本轮落地 | 证据 |
|---|---|---|---|
| 1 | 真实公开恢复路线（两 old+无 dest 可经现有重置重装；保 canary；不是文案/手删） | reset 覆盖 lens；EnginePage crashed 可重置；模糊现场由 reset 隔离而非猜删；canary 断言 | checks/02-reset-red.json（红）、app/test/asset/lens_reset_recovery_test.dart 70+ PASS、checks/linux-r1-reset.log |
| 2 | 真恢复/残留测试（v1→v2、有效 dest+残留、无 dest+两备份、失败→重置→重装、损坏/缺失、符号链接、canary；准备合并/stop 时序；不回收 live stage；不把静态猜测当 bug） | 新增 Linux-only 测试文件覆盖全部；另测并发 ensure 合并、reset 等待与 live stage 不被回收 | 同上日志（逐条 PASS）；product/test patch |
| 3 | 设备脚本输入校验重写（digest 全 64hex、空 engine/native 拒绝、serial/pkg/kind/version/assets 明确、debug≠formal、preflight 拉已装 base.apk 比对、每 stage 强制本轮 preflight） | ds6_common.load_expect + preflight；每个 stage 自己调用 | tests 21 用例；ds6/ds6_common.py |
| 4 | 工作区只脚本建在 App 私有 probe；normalize/realpath/ownership；reject /、support root、pihome、用户 workspace、空、..、别的包/run；prepare/cleanup 同一 validator；不把外部参数喂 rm -rf；负例断言零 delete/零 kill | ds6_workspace：create/verify/cleanup 同一 validate；负例断言 dev.calls 无 rm/kill | tests（危险路径 9 变体零破坏命令；正例 1 次受校验 rm） |
| 5 | PID 清理验本轮 launch 身份（UID/cmdline/start marker/own dir）；stale numeric 不得 kill -9；未知归属只报告 | ds6_pid.record_identity/verified_kill：starttime+uid+cmdline+nonce+workspace 全匹配才 kill；不匹配返回 UNKNOWN 且零 kill；杀后仍活判 FAILED | tests（stale 不 kill；kill-but-alive FAILED） |
| 6 | 绑定 run-id/request&tool IDs/log start-end；拒绝旧 fixture_final/旧 host log；fresh 证明新进程/新会话且保留同项目/policy；不得删状态伪造 | fixture 每行 run_id+nonce；collector 强制边界+run_id+nonce+fixture_start；seq 严格递增；verify_fresh A/B/C | ds6/ds6_events.py；tests |
| 7 | verify_matrix/fresh：per-tool isError、真语义、源文件前后字节、真实诊断数/身份、blocking 不隐藏、advisory 变化；fixture_final 仅辅助；出现 error/删键/重复 ID/缺真 TS 确认/AST 未执行 ⇒ 非 PASS | verify_matrix 39 项 checks；fixture_final 只是其中一项；上述反例均 FAILED | tests 4 个负例组 + 正向 |
| 8 | App 验收走真 EngineService/资产/启动路径；独立 Node CLI 只单列；给 DS6 可审查工作流；不运行设备 | ds6_app_runner.py（prepare/capture/verify/cleanup，capture 要求引擎是 App 进程子进程且 --mode rpc）+ APP-WORKFLOW.md；CLI 探针标记 standalone_cli_not_app | ds6/APP-WORKFLOW.md `1/`2 |
| 9 | 修测试期望；提交无设备负例并先红后绿 | 21 用例先见红（检查脚本自身误判），修脚本后全绿；原始结果保留 | checks/03-script-red.json、negative-results.json |
| 10 | 保留 bundle/native/route 溯源；TSSERVER_PATH 无 reader（未证有害）；1.94s 是 WSL 样本；不为速度削弱完整校验 | 见 `5；TSSERVER_PATH 保留并备注；未加缓存、未削弱校验 | ds6 脚本与 REPORT `5 |
| 11 | 许可报告只写实际验证范围；290≠217≠link set；未知保持未知；不写「全部闭包完成」 | licenses-scope/LICENSE-SCOPE.md：重述 DS2 NOTICE 的 5 类范围与边界，10 个许可产物与封存 SHA 逐一匹配；明确未重算 link 子集 | licenses-scope/LICENSE-SCOPE.md、checks/license-artifacts-r1.json |
| 12 | 最终字节跑真实 link/recovery specialty、15 resolver、4 startup、analyze、全 logic runner；Windows 61/63 与 Linux 两文件不得拼成 63/63；记真实退出码 | 本轮结果见 `7；Windows 官方 runner 挂起已记录；Linux 两个 heavy asset 测试另记为 PASS | checks/resolver-result-r1.json、startup-r1.log、analyze-r1.log、linux-*.log、logic-wrapper-r1.json |
| 13 | 分开提交增量（产品/测试/路由/设备脚本）+ post-images + 原始红绿 + DS5/DS6 接口 + 新 SHA；原 DS2 只读；新脚本先给 leader 审 | patches 4 份 + product/ 12 后镜像 + checks/ 原始日志 + INTERFACE-DS5.json + SHA256.json；DS2 未改（其 SHA 清单复核） | CHANGED_FILES.json、product/POST-IMAGES.json、checks/patch-verify-r1.json |
| 14 | 验收：实际 reset→重装可用；危险/过期/错包/错工具负例全拒；fresh 证新会话；App 与 CLI 证据分离；设备不得自报 PASS | 1-6 见上；App/CLI 证据字段分离；设备脚本只有 PASS/FAILED/BLOCKED/REJECTED，App 证据必须同时满足事件与页面；DS6 未跑 | ds6/APP-WORKFLOW.md、ds6_app_runner.py |

## 2. 产品改动（外科手术，全部有测试）

- app/lib/engine_asset_transaction.dart：`forceResetBundle` 抽公共 `forceResetEntries(support,{names,prefixes})`（原选择器与行为不变）。
- app/lib/lens_assets.dart：新增 `binName`、按 support 路径的静态串行闸 `_serialized`（ensure 合并、reset 排队）、`reset(support)` = 隔离（active + bin + old/staging 前缀）→ 返回 quarantine。
- app/lib/engine_setup.dart：`_prepareLens` 失败文案指向重置（保留原错误链）；`resetEngineAssets` 增加 LensAssets.reset 与 quarantine 保留。
- app/lib/ui/engine_page.dart：重置入口在 crashed 也可用；ViewModel resetAssets 接受 stopped/crashed 并在 crashed 时先 stop。
- 无不相关重构；无新第三方依赖；pubspec 仅原有 assets 声明（R1 未改）。

**FACT**：12 个后镜像 hash 见 product/POST-IMAGES.json；其中 8 个与封存 DS2 逐字节相同、4 个为 R1 改动（engine_asset_transaction/engine_setup/lens_assets/engine_page + lens_recovery 测试修正）；route 后镜像 sha=1e3f5dd4… = 封存 overlay 结果。

## 3. 红 → 绿（原始证据在 checks/）

- **红 1（产品）**：原 DS2 installer 在「无 dest + 两份 old」时两次都抛 `Bad state: 旧资产恢复状态不明，请重试安装`，残留两份 old 与 quarantine；reset 路径只覆盖 engine bundle → checks/02-reset-red.json。
- **红 2（脚本判据）**：旧 ds2-proof.py 六类反例全部被旧脚本判 PASS：oldEventsPassFresh / failedToolsPassMatrix / oldFinalEndsNewRun / unsafeRmGenerated（第一条命令即 rm -rf / …）/ validInstallJudgedFailed（1679 vs 1678）/ expectAcceptsUnsafe / unrelatedApkAccepted → checks/03-script-red.json。
- **绿**：R1 Linux 事务测试 70+ PASS（含 P1 现场 reset→隔离→重装→canary）；负例 21/21；封存两测试回归 PASS。原始 stdout 见 checks/linux-r1-reset.log、linux-lens_assets_test.log、linux-lens_recovery_linux_test.log、negative-results.json。

## 4. 设备脚本（本目录 ds6/，供 leader 审后 DS6 执行；DS2 未运行）

- 入口：ds6_preflight.py（独立复核用）、ds6_cli_probe.py（**仅** standalone CLI 通道）、ds6_lens_assets.py（inspect/corrupt/verify-repair/snapshot-canaries/reset-check）、ds6_app_runner.py（App 通道 prepare/capture/verify/cleanup）、ds6_workspace.py/ds6_pid.py/ds6_events.py/ds6_common.py。
- fixture：matrix-faux.ts（13 工具自驱，run_id/nonce 绑定，App 通道从 cwd+run-id.txt 读取）、fresh-faux.ts（defer/observe/verify 三进程）、sample.ts/sample.initial.ts/package.json/tsconfig.json。
- 判据不依赖 fixture 自报：verify 同时要求真实输出语义、文件前后字节、诊断 identity/confirmed、UI dump 13 卡、引擎父进程=App；capture 会拒绝 standalone CLI 引擎。
- 21 条无设备负例 + 正向控制：tests/test_no_device_negatives.py；退出码 0 仅当全部符合预期。

## 5. 溯源与已知限制（不静默「修」）

- **FACT**：bundle/native/route 溯源未变：lens-assets.tgz de3ce946…a563（13,596,385 B）、manifest 7ce8cf6a…485c（240,481 B，version 2 / pi-lens 4.4.8）、libast_grep.so ea4964fa…5def、route 基 09d95257…72d → 结果 1e3f5dd4…a976。
- **FACT 限制**：TSSERVER_PATH 在 pi-lens bundle 与 TLS 5.3.0 中均无 reader；保留该项未证明有害，只是无效配置。
- **FACT 限制**：~1.94 s 的 warm ensure 是 WSL x86_64 样本；Android 启动成本需 DS6 实测，不得把 WSL 数值当 Android 结论。
- **FACT 限制**：未加资产校验缓存，未为速度削弱完整性校验。
- **FACT 限制**：许可范围中 290 条 crate 编译输入 ≠ 历史上提到的 217「Compiling」 ≠ 真实链接子集；本轮未重算链接子集，link set 保持 UNKNOWN；不得写「全部闭包完成」。

## 6. 负例套件的关键判据

- 空白/占位/大写/重复字符 digest → REJECTED_INPUT（consumer 在任何设备命令前）。
- 本地候选 hash 不符 / 设备已装 base.apk 不符 / 前台非目标包 / 截图尺寸≠wm size → BLOCKED。
- debug kind + 非 .debug 包、release/recovery + .debug 包 → REJECTED_INPUT。
- 工作区 9 种危险路径 → REJECTED/BLOCKED 且 dev.calls 中零 rm/kill；合法路径 create→cleanup 恰好 1 条受校验 rm。
- stale pid（starttime 不同）→ UNKNOWN 且无 kill；匹配身份 → kill 且确认消失；kill 后仍活 → FAILED。
- 事件：旧 run_id/边界前数据/缺 fixture_start/旧 fixture_final → 拒绝；全 isError、缺工具、重复 callId、缺 restored/phase_end、fixture_final-only、replace 未真改字节、defer 改字节、诊断 confirmed=0 → FAILED。
- fresh：同 pid/同 run-id/缺新 session/起始字节≠上一轮结束字节/缺 restore → FAILED。
- 资产：1679 原始文件（含 .installed）→ managed=1678 PASS（修 P1 假阴性）；native/link/residual 不符 → FAILED。

## 7. 最终字节质量门（真实退出码）

| 检查 | 命令要点 | 结果 |
|---|---|---|
| dart analyze | dart analyze（repo/app） | **No issues found!** exit 0（checks/analyze-r1.log） |
| 4 lens startup | flutter test test/runtime/lens_startup_test.dart | **4/4 All tests passed** exit 0（checks/startup-r1.log） |
| 15 resolver | node resolver-test.mjs（schema14+route 最终 pi-apk，Android override） | **15/15** exit 0；patchedPmSha=1e3f5dd4…（checks/resolver-result-r1.json） |
| Linux R1 reset | dart run lens_reset_recovery_test | **70+ PASS** exit 0（checks/linux-r1-reset.log） |
| Linux 封存回归 | lens_assets_test / lens_recovery_linux_test | 两者 exit 0（checks/linux-*.log） |
| Linux heavy logic | asset_bundle_test / asset_transaction_test（WSL） | 42s / 30s exit 0（checks/linux-logic-*.log） |
| Windows 官方 logic runner | tools/run-logic-tests.ps1 | **挂起未退出**：跑了部分文件后停在原位置 >15 分钟（与 DS2 报告 Windows build hook 卡死一致）；已终止，如实记录 checks/logic-runner-hung-r1.log；**不拼成 63/63** |
| Windows 逐文件 wrapper | 63 个 *_test.dart，单文件 60s 超时 + 进程树强杀 | **61 PASS / 0 FAIL / 2 TIMEOUT**（asset_bundle_test、asset_transaction_test 在 Windows build hook 上超时；同两文件在 Linux 上 42s/30s PASS，单列不合并）；checks/logic-wrapper-r1.json |
| 无设备负例 | tests/test_no_device_negatives.py | **21/21** exit 0 |

> Windows 逐文件 wrapper 与 Linux 两文件结果**分栏呈现**：不合成「Windows 63/63」。

## 8. 未执行 / 下一步

- **UNKNOWN**：真机 App 通道（13 工具、页面、重置现场、fresh 三进程）→ DS6 按 ds6/APP-WORKFLOW.md 执行；本目录所有设备脚本未经设备运行。
- **UNKNOWN**：Android 启动成本、blockingCount/advisory 字段是否在真实事件中存在（verifier 无字段时记 UNKNOWN，不伪造）。
- **NEXT**：leader 先审本目录（尤其 patches 与 ds6 设备判据），通过后交 DS5 冻结候选 → DS6 执行；设备 PASS 不得由设备脚本自报，需页截图+事件双证据。
