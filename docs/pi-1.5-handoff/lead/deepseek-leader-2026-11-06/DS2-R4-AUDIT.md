> **更新（2026-11-06 18:00）**：DS2 已重封 R5（780 文件）并正式交付；本审计针对 16:48 的 R4 快照，仍作为历史证据保留。R5 接收与遗留质量问题的结论见 [DS2-R5-RECEIPT.md](DS2-R5-RECEIPT.md)。

# DS2-R4 封存审计（Leader，2026-11-06）

**结论（INFERENCE）**：DS2-R4 尚不能作为“最终产品输入”接收；源码/构建层证据较强，但 P9/P10 设备结论按更严格口径只能维持 PARTIAL，且报告摘要与后文冲突、711/715 文件数不一致需 DS2 说明。未按更乐观结果验收。

## 1. 封存与时点（FACT）

- 目录最后写入：`SHA256.json` 2026-11-06T16:48:21+08:00；交接包 `DELIVERY-VERIFY.json` 时点 16:56。审计时未见更新。
- 回源哈希：`REPORT.md` `19baebb474c51af3f040ee86309cc83a647062979b9b707aa3842b836179a458`（24,145 B）；`OPEN-ITEMS.json` `c75a2e728f498900231a20b0792cba651ae3fe15cfc0073ac92578f7c6e0463e`（6,451 B）；`SHA256.json` `c6c352ce24f3390ac777983cfa944922b6b6f47fda4019101754749de14c4ceb`。
- 本会话重算 `SHA256.json.files` 715 项：715/715 匹配（含 4 个 artifacts 与 193 MB APK），无缺失/不符。`P11-final-verify.json` 记录 `manifestFileCount:711, verifiedFiles:711, ok:true` ⇒ 与 715 差 4，**UNKNOWN**：需 DS2 说明最终重封时点与新增 4 文件。

## 2. 报告冲突的原始时间线（FACT）

| 时点（SGT） | 来源 | 状态 |
|---|---|---|
| 14:10 / 14:30 | LEDGER P9/P10 行 | P9 根因已修、设备复测被生命周期卡死；P10 未执行 |
| 14:42 / 14:43 | checks/P9-cd-result.json mtime；engine log 06:42:23Z/06:43:24Z | /cd UI 回显与项目 session 目录出现；引擎以 project cwd 启动，随即因 fixture ParseError 退出 |
| 15:14 / 15:20 / 15:25 / 15:27 | P9P10-final-state.json；LEDGER P9-RETRY/P10-PARTIAL/P10-FIXTURE | 复测、4 工具 GREEN、fixture 写入损坏被发现 |
| 15:55 / 16:05 / 16:10 / 16:15 | LEDGER P10-LSP/P10-MATRIX/P10-ASSET/P11-RESEAL2 | LSP 超时根因、12/13 矩阵、v4 资产、重封 |
| 16:35 / 16:45 / 16:48 | P10-MARK-ATTEMPT；LEDGER P11-RESEAL3；SHA256.json | mark 行 UNMEASURED；最终重封 |

⇒ REPORT 第 3 行首段（“P9 设备复测被阻断、P10 未执行”）是 14:xx 的陈旧摘要；后文 §2 是 16:xx 状态。二者不是同一时点，不能把首段当最终结论，也不能因后文更完整就直接整体通过。

## 3. P9 证据核验（FACT → INFERENCE）

- `checks/P9-cd-result.json`：UI 回显 `正在进入工作区：…/project-ds2r4`，`composerTextBeforeSend/composerTextMatches` 为 null，`screenshots` 为空，`engine.engineCwds: []`、`engineFinal.lastCwd: null`，末行 **`ok:false`**。
- `checks/P9P10-final-state.json`：`engineLogCwdOverrideStarts` 6 条（06:43:24Z–07:0x）证明 WorkspaceManager→EngineService cwdOverride→引擎 spawn 链；同段 `engineLogExtensionErrors` 3 条 ParseError（fixture 写入损坏），`eventsBytes=0`，末态 UI “引擎未运行 · 点击前往引擎页启动”。
- ⇒ cwd 链与项目 session 目录可证；**干净 `switch_session` 成功、enterWorkspace 全链通过、最终稳定运行未证**。P9 判 PARTIAL，不判 DONE。

## 4. P10 证据核验（FACT → INFERENCE）

- `checks/P10-matrix.json`：`summary {totalRows:13, green:12, red:0, callNoResult:0, unmeasured:1}`；行内 `lsp_navigation calls=3/results=2/errors=1`、`project_report calls=2/results=2/errors=1`。
- 同文件 `matrixRuns` 自述：07:32:33Z 的 13 调用矩阵中 `lsp_navigation no_server`；GREEN 的 definition 来自 07:29:30Z 的 warm-engine probe；mark 相位因 TS6133 identity 缺失被跳过。
- `lens_diagnostics` 行载荷元数据自述 “LSP sweep: 0 file(s) confirmed via LSP, 1 unconfirmed (no primary language server answered…)”。
- `checks/P10-session-tools.json` 22 条 toolResult（20 非错、2 错）有真实载荷；可作为逐工具响应证据，但不是“单次 13 调用矩阵 12/13 全绿”。
- ⇒ P10 维持 **PARTIAL-12-OF-13**，lsp_navigation 单独 warm probe 通过要分列；lens_diagnostic_mark 保持 UNMEASURED。

## 5. 接收意见（给用户/DS2）

1. 不接收 DS2-R4 为最终产品输入；不冻结资产/APK 身份。
2. 请 DS2 正式交付并书面说明：① 711 vs 715；② P9 最终状态（是否接受 PARTIAL 或补干净 switch_session/稳定运行证据）；③ P10 跨运行合成口径与 mark 行；④ 报告首段陈旧摘要更正。
3. 源码修复与构建层（dart analyze 0、logic 64/64、runtime 163/163、APK 三元对应、manifest 715/715）可由 Leader 在最终组合时按同字节继承，但必须复跑与最终身份绑定，不能以本轮数字替代。

## 6. 附：本会话可复核命令

- 重算密封：`node` 逐项读取 R4 目录并按 `SHA256.json.files` 比较 ⇒ 715/715。
- 时间线：读 `LEDGER.tsv`、`OPERATIONS.jsonl`、`checks/P9-cd-result.json`、`checks/P9P10-final-state.json`、`checks/P10-matrix.json`、`checks/P11-final-verify.json`（路径见 `INPUTS.json`）。
