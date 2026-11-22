# DS5 交接：仅基于 FINAL16 的窄增量（无产品补丁）

**FACT｜无产品变更**：DS3-after-lead16 未修改 FINAL16 的 app/lib/**、app/test/**、资产或任何源文件；622/622 文件前后哈希一致（各 evidence 的 SOURCE-STABILITY.json 与 checks/source-extraction.json）。共享 pipocket 仓库未写入。**本轮没有新红例，因此不要求产品补丁**。

## 可复核的宿主增量（供最终组合回归参考）

- 宿主 large（FINAL16 源码 + asset16 引擎，真实 Node→EngineService→SessionManager→ChatReducer）：settled 13.687 s、555 帧、6,733,987 B、3 卡、A 参数 512,051、各卡 1 图、卡 output 与同 toolCallId 的 wire 终态文本严格相等、无迟到事件、consumer 0 异常。证据 evidence/host-large-secondrun/。
- 宿主生命周期（断流/底部停止/显式停止重启/后台恢复）：4/4 场景通过；旧代 stamp 被 SessionManager 消费门拒绝；证据 evidence/host-lifecycle-fifthrun/。
- 页面布局/语义（widget 层，非设备）：真实 555 帧重放→产品卡片，800x1280 与 1600x1000 无异常/无重叠/3 卡 3 图/18 语义节点。证据 evidence/host-layout-fourthrun/。

## 需回归项（DS5 冻结最终组合后）

1. 以最终冻结源码/引擎重跑 tools/host-pipeline/ 的 run_pipeline_f16.py、run_lifecycle_f16.py、run_layout_f16.py（改动 APP/CLI 路径与固定哈希后），要求同判据全绿且 SOURCE-STABILITY 622/622（或最终文件数）。
2. 若最终组合的 app/lib 或 test/runtime 中 Native/Workspaces/settings_override 合同变化，宿主模板 imports 需同步；否则判据不变。
3. 保留既有 analyze/logic/runtime 基线；不要用宿主通过覆盖设备 large 185.17 s 未完成或设备取消/恢复行。
4. 本交付设备脚本 additions 只随 DS6 使用；不要合入 App 仓库测试树。

## 边界

- 宿主通过 ≠ Android/设备通过；large 与取消/恢复最终关闭仍需 DS6 同一冻结 APK 真实设备帧、当前会话和可见页面。
- subagent 真实 status.json 未取得（宿主未启用 pi-subagents）；设备场景按 DS6-RUNBOOK 第 4 节单列或明确不适用。
