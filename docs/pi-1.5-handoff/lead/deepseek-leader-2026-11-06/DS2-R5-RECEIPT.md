# DS2 R5 正式交付接收审计（Leader，2026-11-06 18:xx）

**结论（INFERENCE）**：按“产品源码/资产/构建与实现输入”**条件接收** DS2 R5 供最终组合使用；**不关闭**设备矩阵、P9 原夹具、P6 设备测量、LSP 稳定性与 TEMP 清理项。另发现 3 项交付质量问题需 DS2 下一轮修正（见 §5）。

## 1. 交付身份（FACT）

- 目录：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R4/`（仍在 R4 目录内重封；最后写入 2026-11-06T18:00:29+08:00）。
- 封存：`SHA256.json` 780 项、不自包含；其 SHA256 `8ba02a7e2ed3de35339ef338e5e8a60cb7a0a9ea01e90bef7e58216c1c553fb4`（121,912 B）。磁盘 782 文件；未列入清单的 2 个为 `SHA256.json`（自排除）与 `ASSEMBLY-SUMMARY.json`（**未声明**，见 §5）。
- 本会话独立重算：**780/780 匹配，0 mismatch，0 missing**。
- 关键产物：APK `d3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81`（192,888,609 B）；lens v4 tgz `6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7`；lens manifest `7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d`。
- 与 R4（16:48 快照）对比：`CHANGED_FILES.json`（6af93efd…）、`INPUTS.json`（6a666e30…）、APK、lens v4 均**字节未变**；R5 只新增设备证据、checks 与报告修订。

## 2. 回源复核（FACT）

- **APK 绑定（独立复核）**：APK 内 `assets/engine/pi.tgz=0b38ddf1…`、`npm.tgz=cb7359b4…`、`engine_manifest.json=31dfc95e…`（16/1.5.0）、`lens-assets.tgz=6e8572ae…`、`lens-assets-manifest.json=7ed6719d…` 与固定输入/artifacts 逐字节一致；`lib/arm64-v8a/libast_grep.so=ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def` 与 lens manifest `nativeSha256` 一致。证据 `evidence/lens-v4-freeze/APK-BINDING.json`。
- **identity 根因（复核通过）**：封存 R2 夹具 `sample.initial.ts=d68fa688…`（含 `const unused` 与 `gamma: number = 'not-a-number'`）、`tsconfig.json=1228ecc4…`（`noUnusedLocals: true`）；设备推送后 sha 回读一致（`checks/P10-project-fixtures.json`）。设备工作区此前确无该配置 ⇒ “identity 不出现是测试夹具版本问题”成立。
- **恢复链路样本（PARTIAL，证据有缺口）**：`checks/P10-mark-late.json` 自记 `restoredFACT.sha256 == fixtureFinalFACT.sampleSha256 == 8c5894ba…`，events 统计 11 个 tool_result / 10 次 lsp_retry / restored+fixture_final，且 `blocked=no-identity`。但该 check 引用的原始事件 `work/device/mark-late2-events.jsonl`（47,965 B，sha `ae2f2125…`）**不在交付目录**；交付里的 `raw/device/mark-late2-events.jsonl` 是 2,319 B 的失败尝试（sha `bd6096d3…`，与 composer glitch 一致）。⇒ 成功样本的原始事件流不可从交付字节复核，只能看到派生 check。标记 **UNKNOWN（证据持久性缺口）**。
- **composer 抖动（复核通过）**：`checks/P10-composer-glitch.json` 记期望 `Run DS6 matrix`、实际 `Rrun DS`、事件 2,319 B、0 toolResult；与交付 raw 文件字节一致。缓解法“回车前回读 composer 文本”已记录。
- **LSP**：`P10-mark-late-run.json` 引擎日志 tail 出现 09:33–09:34 `LSP Active: typescript, ast-grep`；该次 run 自身 `engineStarted=false`（属另一次尝试），不作为一次贯通证据。
- **身份/工具矩阵未变**：P9-MIDRUN-ACTIVATION 仍 OPEN；P10-TOOL-MATRIX 仍 PARTIAL-12-OF-13（最后一行 UNMEASURED）；P6-DEVICE-MEASUREMENTS PARTIAL；LSP-TSSERVER-STABILITY OPEN；DS5-FREEZE OPEN（本轮已由 Leader 处理，见 LENS-V4-FREEZE.md）。

## 3. 接收决定

| 项 | 决定 | 依据/限制 |
|---|---|---|
| 产品源码补丁（workspace_paths/lens_assets/engine_service 等） | **条件接收** | 最终组合时在 FINAL16 干净副本重放并逐文件前后哈希；不在本轮替代最终构建 |
| lens v4 资产 | **冻结为最终 lens 资产候选** | 详见 LENS-V4-FREEZE.md；最终组合必须原字节包含 |
| debug APK 证据 | **仅作调试身份证据** | 不作为最终 APK/发布身份；最终需同源重建并记录新哈希 |
| P9-WORKSPACE-ENTRY | 维持 **PARTIAL**（DS2 记 CLOSED） | P9-cd-result.json 仍 ok:false / engineCwds=[]；cwd 链与项目会话有证据，干净 switch_session+稳定末态未证 |
| P10 矩阵 / P6 / LSP-stability / 原 P9 夹具 | **不关闭** | 原判据不变 |
| 交付封存 | **条件接收** | 3 项质量问题见 §5，不影响已有 780/780 但影响可复核性 |

## 4. 对最终组合的输入清单（供下一步）

- 窄补丁与后像：`patches/product/`（DS2 列 8 处变更/3 新增，见 `CHANGED_FILES.json`）；组合时逐文件 compare，不叠旧 cumulative。
- 资产：lens v4 tgz+manifest（冻结）；engine 侧仍用 FINAL16 `pi.tgz/npm.tgz/engine_manifest`（0b38ddf1…/cb7359b4…/31dfc95e…），DS4 bundle 增量是否并入 engine 另由最终组合定义，不沿用临时 asset17。
- 测试/证据：P7 逻辑 64/64、runtime 163/163、analyze 0 可作同字节继承参考，但最终组合须在新冻结字节重跑。

## 5. 交付质量问题（要求 DS2 下一轮修正）

1. **成功样本原始事件缺失**：交付的 `raw/device/mark-late2-events.jsonl` 为失败尝试（2,319 B），`P10-mark-late.json` 引用的 47,965 B / `ae2f2125…` 成功事件未包含。请保留/补交该文件，或在封存夹具+composer 回读条件下重跑一次干净成功样本。
2. **P11-final-verify.json 陈旧**：仍是 `manifestFileCount: 711 / verifiedFiles: 711`（16:48 时点），与 R5 `780` 不一致；请更新并给出一次性 780/780 机器记录（本会话已独立复算，但交付内机器证据应与最终清单同版）。
3. **REPORT 首段仍是陈旧摘要**：第 3 行仍写“P9 复测被阻断、P10 未执行”，与后文 16:xx 状态冲突；请更正或显式标注“14:xx 时点摘要”。
4. 次要：`ASSEMBLY-SUMMARY.json` 未列入 SHA256 清单（也未声明）；`checks/P10-mark-late-run.json` 记 `engineStarted=false` 的失败尝试与成功样本混在同一交付，请标明父子关系。

## 6. 边界

- 本审计只读 F 交付与 FINAL16；未安装 DS2 APK、未操作其模拟器（其 `P11-cleanup` 已自行停止 emulator-5608）。
- 宿主 17:1x 的 adb/模拟器中断与 DS2 报告的“宿主机崩溃重启”一致；非本会话操作。
- 本接收不提升 134 行，不发布、不提交、不覆盖封存。