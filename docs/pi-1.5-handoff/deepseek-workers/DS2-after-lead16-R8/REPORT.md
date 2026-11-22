# DS2-R8 交付（2026-11-07 13:28:24）

**性质**：R7-01/R7-02 修复 + readiness 时序修正 + 派生资产修复 + 平板三轮独立身份矩阵通过。
**候选 APK**：`artifacts/pipocket-ds2r8-integrated-debug.apk` = `a262bcbe6f44f26353f655b3f0c560920a924abd2b4d83ea804944100b3291f5`（192912945 B，设备实装 sha 已复核）。

## 关键结果（FACT）
1. **复审三红例**：先复现 3 失败（checks/RED-BASELINE.log），修复后同判据全绿（checks/RED-TO-GREEN.log）；orphan 相关 12/12。
2. **R7-01**：清理观察失败、kill 拒绝/异常、终止后仍存活均可见；自然退出/僵尸不误报；forceReset 可重试未确认清理。
3. **R7-02**：父子链 startTime 代际校验、根绑定引擎启动身份、缺失不选、终止前复核；新增 6 个严格测试。
4. **readiness 58/60**：根因为慢机首探针超时后产品合法单次重试；断言改为真实事件基线+精确增量；22/22×5、四文件 60/60×3。
5. **回归**：lifecycle 33/33、run_cecovery 15/15、`dart analyze lib` 零问题。
6. **官方 logic runner**：64/64 文件通过（exit 0）。
7. **平板矩阵（本轮验收核心）**：同一 APK 上连续三轮、每轮全新 run_id/nonce/series：
   - 每轮 **21 个工具结果 / 13 个唯一工具 / 7 个 phase_end / identity+disposition 事件 / 样本恢复 sha d68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6**；
   - 原始事件按字节归档，事件 sha 与记录一致；三份 run_id/series/nonce 互不相同；
   - 校验结果 `{"threeAttempts": true, "allAttemptsOk": true, "distinctRunIds": true, "distinctSeriesIds": true, "distinctNonces": true, "apkMatches": true}`。
8. **平板功能/资源**：后台保持同一引擎 pid、回前台同 pid；停止→重启产生新一代 pid；5 组 app PSS/RSS + engine VmRSS/VmHWM 时间序列已归档。
9. **派生资产**：managed lens（archive `8f2a2fd9e1a9c0b7…`, manifest v5）与 bundled npm（archive `1bdedaeac87f0a36…`）均只改 Android `getconf` 探测路径；原冻结件未改，旧/新哈希与补丁见 checks/LENS-DERIVED.json、checks/NPM-DERIVED.json。
10. **补丁**：`patches/R8-product-and-tests.patch`（sha256 `8b6deb9e58e7030903eb5869b795d2479441f81618b604814dd265b982b7a2fa`）在 R7 后像树上 check/apply 成功且逐字节一致。

## 未完成 / 未证明（如实）
- **spawn 停滞根因已收窄但未完全证明**：所有失败形态都能用“pi-lens 包未加载”解释（工具 not found、LSP Inactive、矩阵无法推进）；恢复 `packages:["npm:pi-lens@4.4.8"]` 后连续 6 次引擎启动无停滞。UNKNOWN：产品是否应在设置/资产更新后自动重新合并该键。
- **模拟器**：最终 APK 的矩阵未在模拟器复跑（此前尝试被同一 pi-lens 配置问题阻断）。
- **六包覆盖**：平板只安装 3 个 PiPocket 包（release / debug / codexlifecycle debug），六包主功能未验证。
- **正式覆盖升级/回滚**：未执行正式发布级验证；本轮仍是 debug 包交接，不构成发布批准。
- 平板测试包保留安装；引擎已停止。

## 复跑入口
- 红例：`flutter test --no-pub test/runtime/orphan_review_test.dart`
- 严格：`flutter test --no-pub test/runtime/orphan_cleanup_strict_test.dart`
- readiness：`flutter test --no-pub test/runtime/engine_readiness_test.dart`
- 逻辑：`tools/run-logic-tests.ps1`（项目 TEMP）
- 构建：`build-r8.py`（离线 wrapper + env 见脚本头）
- 平板矩阵：`tablet-matrix-try2.py`（需 `pihome/settings.json` 含 pi-lens 包，见 `tablet-fix-packages.py`）
