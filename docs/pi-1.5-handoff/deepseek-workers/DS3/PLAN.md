# DS3 PLAN — large / cancel / lifecycle 与诊断保真

## Goal (one sentence)
在 C3-R4/final-v2 固定源码副本上，给 large/取消/生命周期类问题建立可复现的证据门与诊断，必要时做最小产品补丁；设备相关一律交 DS6 脚本，不操作设备。

## Boundaries (from DS3 prompt + COMMON)
- 只改 app/lib 中根因证据要求的块；主产品范围 engine_service.dart / session_manager.dart / chat_reducer.dart / chat_page.dart / ui/chat.dart。
- 不操作手机/平板（COMMON §10、§11）；诊断 APK 由 DS5 构建、DS6 操作。
- 共享 pipocket / 旧 handoff / 其它 worker 副本只读；工作副本在自有 TEMP。
- 交付目录: F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3/。

## Inputs (fixed)
- candidate-source.zip SHA256 9cba3213...5da2c（600 成员，manifest 600/600 已核）
- 主 APK c4e7e968...88cc6（只核哈希，不装）
- 诊断叶子补丁 7c1d0e4b...4ab + 前置 SHA 91889caa... / 8fec6601...
- PHONE-REVIEW.md、lead/C3-R4-latest-review/{large,pipeline,final-fix-checks}、lead/direct-fixes/phone/

## Steps (each with acceptance check)
1. **输入/时间线**：核 49 主输入哈希 + 交付双读；产出 TIMELINE.json（原 C3 手机 / leader 宿主 / leader 手机 / 主包+诊断包四列；核 serial6/7、3 个 tool id、UI 4.0/96.0/184.0 秒、185.17 s）。
   - check: TIMELINE.json 中每列都有来源 file:line 或哈希，且 serial6/7 与 184.0/185.17 与来源逐字一致。
2. **测试自动化门**：实现 gate（same-session guard：上一发送命令 session_id 仍在/非 0 ⇒ 禁止下一发送；唯一 case-id + 精确文本 + 假模型 + APK 哈希门），带本地自测。
   - check: 自测 8 例（含 session_id 未结束、exit!=0、文本不符、模型不符、APK 哈希不符、case-id 重复）全部按预期 red/green；gate 无设备依赖。
3. **DS6 两套序列 A/B 脚本**：A 新会话 large；B cancel→partial→终态→应用内正常 stop/start→success→error→6 次上翻浏览→large；每步记录滚动/自动跟随/键盘/扩展/时间/内存；区分“完成但滚离底部”与“卡仍运行”。
   - check: 脚本 dry-run（--dry-run）产出 CASE 计划 JSON；每个采集点有 dump/截图/时间；不出现 keyevent 4；不依赖旧 txt 时间。
4. **事件关联链**：tool_end(server/fixture) → RPC stdout 帧 → EngineService 帧/代号 → SessionManager → Reducer 权威卡 → 下一 Flutter 帧；假数据隔离环境。
   - check: 单次运行输出 CORRELATION.json，含每层事件计数/时间/字节且顺序单调；同 run 内 tool id 集合四处一致。
5. **诊断 APK 边界**：只在文档中固化“新诊断副本 + trace-structured 源 + canonical 叶子 patch”的三步和前置/后置 SHA 判据，不构建（DS5/DS6 执行）。
   - check: DIAGNOSTIC-BOUNDARIES.json 记录 27/11/8 与入口判据的来源行号。
6. **可复现层红例/绿例**：在 app/test/logic 增加本 worker 的确定性用例（若定位到真实缺陷）；否则给红例脚本保持开放。
   - check: 红例在修前失败、修后通过且 expected 来自原规范；不通过改 expected 变绿。
7. **取消 A/B/C 与生命周期**：读代码 + 逻辑用例判定 A/B/C 权威终态、部分图文保留、无迟到回执、无旧代覆盖；SIGTERM/writer close/exit/后代空态按分层证据列。
   - check: CANCEL-MATRIX.json 每项有 本地已满足/仍需设备 判定和依据。
8. **运行完整检查**：dart analyze 文本 No issues found、tools/run-logic-tests.ps1（63 基线 + 新增）、受影响 runtime 套件。
   - check: 记录退出码/时长/摘要行；失败则不带过。
9. **四行证据映射**：coding-agent-002/030/039/ai-014 逐行给本地已满足 vs 仍需最终设备判据。
   - check: EVIDENCE-MAPPING.json 每行至少一条本地证据 + 一条设备判据，或明确 UNKNOWN 缺什么。
10. **交付**：REPORT.md、CHANGED_FILES.json、INPUTS.json、OPERATIONS.jsonl、checks/、OPEN-ITEMS.json、产品/测试分开补丁、后像、SHA256.json（双读复核）。
   - check: 交付清单按相对路径排序、哈希 64 位、双读一致。

---

## PROGRESS（执行后回填，2026-11-05）

| # | 步骤 | 状态 | 证据 |
|---|---|---|---|
| 1 | 输入/时间线 | DONE | `checks/DISPATCH-VERIFY.json`（49 主输入 PASS）、`TIMELINE.json`、`INPUTS.json`；serial6/7、c1-r2-6-A/B/C、4.0/96.0/184.0 秒、185.17 s 全部机读核对 |
| 2 | 测试自动化门 | DONE | `tools/device_gate.py` 自测 10/10；`FAILURE-RECORDS.json` |
| 3 | DS6 两套序列 | DONE（脚本）/ PENDING（设备执行） | `tools/ds3_case_a.py`、`tools/ds3_case_b.py` dry-run 0；`PHONE-TABLET-CASES.json` |
| 4 | 事件关联链 | DONE | `checks/correlation/CORRELATION-JOIN.json` 7/7；帧号=seq=卡 ID；渲染层 `checks/FRAME-LATENCY.json` |
| 5 | 诊断边界 | DONE（文档）/ PENDING（DS5 构建、DS6 绑定） | `DIAGNOSTIC-BOUNDARIES.json` |
| 6 | 可复现层红/绿 | NO PRODUCT DEFECT（无产品补丁） | `CHANGED_FILES.json`、`PATCH-CHECK.json`；只新增测试 |
| 7 | 取消 A/B/C 与生命周期 | 本地 DONE / 设备 PENDING | runtime 71/71（含 8 个 abort trace 用例）；`PHONE-TABLET-CASES.json` |
| 8 | 完整检查 | DONE（含 2 个资产测试环境失败说明） | analyze **No issues found!**；runtime 71/71；logic 61/63（§REPORT 5.1） |
| 9 | 四行证据映射 | DONE | `EVIDENCE-MAPPING.json`，四行保持 FACT_PARTIAL |
| 10 | 交付 | DONE | `SHA256.json` + `checks/SHA256-VERIFY.json` 双读一致 |
