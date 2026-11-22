# DS3-R1 PLAN — 测试自动化与验收判据返工

## Goal（一句话）
按 leader 的 R3-1..R3-4 返工 DS3 设备脚本：失败必须锁存且零发送、验收禁止假绿（仍运行/缺终稿/缺图/旧卡/error-B 误预期）、解析与选择器以归档真机节点为准、A/B 语义与条件严格化；以无设备负例全链路证明拦截，不改产品、不操作设备。

## 依赖输入（只读）
- 旧 DS3 完整交付（路径固定，`checks/OLD-DELIVERY-VERIFICATION.json` 证明未被本 worker 修改）
- 原 `DS3-stream-lifecycle.md`、派发 README/COMMON
- `lead/deepseek-review-2026-11-05/{DS3-DS4-REVIEW.md,DS3-SCRIPT-PROBES.json,DS3-script-probes.py,DELIVERY-VERIFICATION.json}`
- 归档真机 AndroidCLI JSON：`lead/direct-fixes/phone/{sequence-error-final,sequence-success-final,sequence-engine-before-stop,sequence-engine-tab,abort-cards-a-b}.json`（字节副本与哈希见 `fixtures/FIXTURES.json`）
- 原夹具语义：`C3-R3/c1-device-fixture-slow/probe-c1-r2.ts`、`C3-R4/final/device-fixture/faux-server.mjs`
- 固定源码 `candidate-source.zip` sha 9cba3213…（仅用于 analyze/runtime/logic 记录）

## Steps（每步一个可检查判据）
1. **旧交付原样核验 + 清单不符解释**：重哈希旧树，只允许 `checks/SHA256-VERIFY.json` 一处不符（同字节不同哈希），并给出写入顺序因果。
   判据：`checks/OLD-DELIVERY-VERIFICATION.json.onlyKnownMismatch=true` 且 `EXPLAIN-SHA256-VERIFY-MISMATCH.json` 含两枚哈希与时间戳；旧树未写入。
2. **复跑 leader 无设备反例**：用旧脚本原字节复现 4 个反例（旧 JSON+CLI 失败+focus 成功→allowed、A 缺终稿→PASS、B 仍运行→PASS、归档 UI 解析丢 desc）。
   判据：`checks/LEADER-PROBES-REPLAY.json` 与 leader 结果一致，deviceActions=0。
3. **新准备链**：每轮唯一 nonce 输出文件；要求本轮 exit=0、文件本轮新建、envelope/APPLICATION 窗口/归档锚点有效；仅一次有归属的 `--no-idle` 重试；两败锁存抛错。
   判据：负例 stale-layout 恰好 2 次 CLI、零发送；旧 JSON 不能顶替。
4. **失败状态不可洗白**：锁存与命令日志分离；后续 focus/dumpsys 成功不解除；只有一次完整新准备链解除；发送门绑定准备链/文本/provider/model/serial/pkg/APK/前台/run-id 与实际发送动作，并验证发送已发生。
   判据：负例覆盖 6 类阻断 + 恢复；发送 tap 计数为 0（阻断时）/1（恢复时）。
5. **解析与选择器以真机为准**：text 与 content-desc 分池；工具卡 desc 解析 label/mode/终态/partial/图；模型/provider 从 App session JSONL 的 model_change 读回；聊天导航只认「聊天」。
   判据：`checks/ARCHIVED-UI-SHAPES.json` 全断言通过；负例 nav-chat-not-sessions、model-provider-mismatch 通过。
6. **截图与设备尺寸**：尺寸来自 config（手机 1440×3168/3168×1440，平板 3200×2136/2136×3200）；截图后写 pending-visual 暂停，需人工 sha 批准再继续；不做 OCR。
   判据：负例 two-device-sizes 通过；pause/resume 在 happy A/B 中生效（approvals=1/2）。
7. **A/B 语义**：终稿精确 "C1 final <mode>"；error 模式 A/C FINAL、B 失败且无 FINAL-B；取消 A/B/C 各自 partial-<label>-3 + 图 + 终态；本轮卡以 baseline 差集 + session tool id 关联。
   判据：happy A/B 负例（正控）PASS；错误语义负例 FAILED。
8. **禁止假 PASS**：STILL_RUNNING/缺终稿/缺终态/缺图/采集失败/请求未观测 → 非 0；屏外必须滚到底找到，找不到保持 UNKNOWN/FAILED，不存在 COMPLETE_OFFSCREEN。
   判据：对应 5 个负例 FAILED 且 exit=1、JSON 不含 COMPLETE_OFFSCREEN。
9. **B 变体条件**：B-direct＝6 次上翻后直接发送 large（不回底、不预搜 large 终稿）；B-bottom＝先回到底部再发送（独立对照）；记录键盘/自动跟随。
   判据：happy-b-direct/bottom 两负例（正控）PASS；B14 证据包含 returnedToBottom/preSendFinalSearched=false。
10. **确定性负例**：≥12 类，全部走原 Device + CaseA/B 主链路，ScriptedTransport 拦截并断言真实子进程调用=0。
    判据：`checks/NEGATIVES.json` 18/18 通过、realSubprocessCalls=0。
11. **生命周期合同单列**：SIGTERM/writer-close/后代/帧→Reducer→Flutter 另列采集合同，页面状态不关闭 coding-agent-030。
    判据：`LIFECYCLE-CONTRACTS.json` 每条有命令/证据/owner/未完成标记。
12. **设备执行边界**：新脚本经 leader 审查后由 DS6 执行；本 worker 零设备动作（负例统计 + 本 worker 未运行任何 adb 设备命令）。
    判据：`OPERATIONS.jsonl` 无设备命令；`checks/NEGATIVES.json.realSubprocessCalls=0`。
13. **检查记录**：analyze/runtime/完整 logic runner 记录 exit；无 App 改动 → 无产品补丁；不把 Windows 61/63 凑绿。
    判据：`checks/CHECKS.json` 含逐项 exit/日志/时长。
14. **交付与清单自洽**：先写 VERIFY 再收集清单再写 SHA256；双次复读；旧脚本标不执行、DS3-R1 为唯一入口。
    判据：`SHA256.json` 行数 = 树内文件数 − 1，`checks/SHA256-VERIFY.json.allMatch=true`。

## Progress
（完成情况见 `REPORT.md` §结果 与 `checks/`。）
