# DS2 返工指示（R6）— 由 DeepSeek Leader 下发，2026-11-06 18:35 SGT

> 你是 DeepSeek worker **DS2**，继续 PiPocket 1.5 的 DS2 线。上一轮（R5）交付已被 Leader **条件接收**：产品源码/资产/构建与实现输入可用于最终组合；但设备矩阵最后两行、P6 设备测量、LSP 稳定性仍未关闭，且 R5 交付存在 3 项证据/自洽质量问题。本轮为**返工与证据闭环**，不是重新做整个 DS2 线，也不是最终发布/最终组合。

## 0. 先读（按顺序，全部为只读）

1. `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-leader-2026-11-06/DS2-R5-RECEIPT.md`（Leader 对 R5 的逐项核验与要求）
2. `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-leader-2026-11-06/LENS-V4-FREEZE.md`（lens v4 已由 Leader 冻结）
3. `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-leader-2026-11-06/DS2-R4-AUDIT.md`（历史 R4 审计，仅作背景）
4. 你自己的 R5 交付：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R4/` 的 `REPORT.md`、`OPEN-ITEMS.json`、`checks/`、`raw/device/`
5. `F:/workspace/pi-mobile/AGENTS.md`、`pipocket/ondevice-android/AGENTS.md`（如涉及；本任务不进入该目录改代码）

## 1. 已接收/已冻结，不要重做（FACT）

- **R5 交付身份**：`SHA256.json` 780 文件，SHA256 `8ba02a7e2ed3de35339ef338e5e8a60cb7a0a9ea01e90bef7e58216c1c553fb4`；Leader 独立复算 **780/780 匹配**。APK `d3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81`（192,888,609 B）。
- **产品输入**：workspace_paths / lens_assets / engine_service 等窄补丁 + 后像 + P7 构建证据，已按“条件接收”用于最终组合；**不要重新交付整包重做**，除非本轮有新改动。
- **lens v4 已冻结**：`lens-assets.tgz=6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7`、`lens-assets-manifest.json=7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d`（version 4、files 1691、piLensVersion 4.4.8）。**本轮不得改动/重打包该资产**；若证据显示必须改，先停手向 Leader 提交新 manifest 版本 + 精确 diff + 全量重验计划，等待批准。
- **固定输入**：FINAL16 `candidate-source.zip=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`（427,334,154 B/622 成员）；`pi.tgz=0b38ddf1…`、`npm.tgz=cb7359b4…`、`engine_manifest=31dfc95e…`（assetVersion 16 / pi 1.5.0）。不要叠旧 cumulative（W3/W4/C1/C3/DS1）、不要叠 R3 0001/0002。
- **临时 asset17（pi.tgz 74b423ee…）只是阶段 A 预检字节**，不得当最终身份，不得在本轮复用为“最终冻结”。

## 2. 本轮必须完成的任务（D1–D8）

### D1（P0，证据缺口）持久化成功 mark-late 原始事件

- **现状（FACT）**：`checks/P10-mark-late.json` 引用的成功事件 `work/device/mark-late2-events.jsonl` 为 **47,965 B / sha256 `ae2f21252ce3788ba5a476c4546e1566061082668bc52f64b6ce2c0f5541ae9f`**；但交付 `raw/device/mark-late2-events.jsonl` 是 **2,319 B / `bd6096d3bb875ee4c17163a3345a77b0bd82b1732cb9762a6cc4d75b6c35325f`** 的失败尝试（composer glitch）。成功样本的原始事件不可从交付复核。
- **动作（二选一，优先 A）**：
  - A. 在任务根按“47,965 B + 该哈希”找回原件；复制入新交付 `raw/device/`，`sha256sum` 回读；并在 `checks/P10-mark-late.json` 增加 `originalEventsDurable={deliveryPath,bytes,sha256}`。
  - B. 若原件不存在：在封存夹具已就位（见 D2）、composer 回读通过的条件下重跑一次干净 late 夹具；**每次尝试用独立文件名 + attemptId**，成功事件生成后立即复制入交付（禁止再被后续尝试覆盖）。
- **判据**：交付内存在完整成功事件（含 11 次 tool_result、10 次 lsp_retry、restored、fixture_final；restored sha == fixture_final sha == `8c5894ba5ccaadc2e951bb40fbe2913368e99c267f86c2b16b9f50e185d39674`，或新运行的相等哈希）；check 引用路径与交付字节一致、Leader 可重算。
- **失败则**：保留 UNMEASURED，写清 identity 不出现/LSP 不答/输入抖动的原始证据；不得把派生 check 冒充原始证据。

### D2（P10 最后一行）`lens_diagnostic_mark` 一次干净触发

- **前置（FACT）**：封存夹具已就位并经 sha 回读：`sample.initial.ts=d68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6`、`tsconfig.json=1228ecc4f7b38d9bbd2439b4c6cc51091df22c50f05ce8b4110a1fa53e178e89`；设备工作区 `sample.ts` 已回读同哈希。
- **动作**：一次受控触发（短 ASCII 消息，如 `matrix`）：① dump 找到 composer；② `input text` 后 **dump 回读 EditText 文本必须完全等于期望**；不确定/不一致 → 清空（如重复 KEYCODE_DEL）重试一次，记录两次实际文本；③ 仅当回读一致才 Enter/发送；④ 等 identity（`lens_diagnostics` 返回真实 TS6133），再跑 defer→suppress→refresh→restore→final。
- **判据**：identity 出现并跑完 mark 相位（行 GREEN），或保持 UNMEASURED 并写清唯一阻塞（LSP 不答/identity 不返回/tsserver 未起）；**不得降低 expected、不得 pre-activation、不得以适配 fixture 冒充**；不得为凑 identity 再改产品代码（如确有产品缺陷，先按 §4 提交证据与方案）。

### D3（P9 原缺口）原未预激活夹具

- **夹具路径（FACT）**：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6/fixture/matrix-faux.ts`，sha256 `ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725`；`sample.initial.ts` 同上、`tsconfig.json` 同上。
- **动作**：在真实项目工作区、`diagCompactFrames=true`、**真实用户消息**触发；**不得在 session_start 预激活**；记录 loop recovery / settled / restored / fixture_final，以及 abort-path 的 finally restore；restored 与 fixture_final 哈希相等。
- **若原夹具语义在 pi 1.5.0 无法运行**：保留 OPEN，写清原始错误与最小复现；不得改写夹具当作“原缺口关闭”。
- **附加（P9-WORKSPACE-ENTRY）**：补一次干净 end-to-end：`/cd` UI 回显 + seed session + `switch_session` 成功（RPC 帧或日志行）+ 引擎稳定运行 + 末态 UI 显示运行中；否则我方台账维持 PARTIAL（不得用 P9-cd-result ok:false 的旧文件冒充 DONE）。

### D4（交付自洽）新目录 + 全量清单 + 无陈旧 check

- **首选**：新建 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/`，从 R5 密封字节完整复制（780 文件，逐个哈希复核）→ 应用本轮新增/修改。**不要原地改 R4 目录**（R5 已条件接收，避免覆盖）。
- 必须新增：
  - `DELTA-R6.json`：vs R5 `SHA256.json` 的 added/removed/changed（逐文件前后 sha、bytes、理由）。
  - `DELIVERY-R6.json`：父交付 R5 清单 sha、本轮模型/思考档位、设备 serial/AVD、环境 TEMP 校验、固定输入哈希、最终清单 sha、本轮完成/未完成项。
  - `SHA256.json`：覆盖交付内除自身外**全部**文件（不得有未声明的 unlisted；如确实有，显式列在 `selfExcluded` 并说明）。
  - `P11-final-verify`（或等价机器检查）：必须与最终文件数一致（如 N/N 匹配、0 mismatch、0 missing），不得再留 711/715 之类的旧数。
  - `REPORT.md`：首段时点必须与全文一致；更正/标注“14:xx 历史摘要”；不要保留“P9 被阻断、P10 未执行”这类与后文冲突的未标注旧句。
- **判据**：Leader 按清单逐项复算 N/N；所有 check 引用的原始文件都在交付内（或显式 external durable 路径+哈希+当前存在）；无矛盾 check。

### D5（P6）设备测量

- 自有模拟器：cold start + 六包加载（pi-web-access 0.46.0 / rpiv-ask 2.15.0 / rpiv-todo 2.15.0 / pi-lens 4.4.8 / powerline 0.22.0 / subagents 0.84.0；magpie 为第七实例不混入）期间 RSS/VmHWM 采样序列、argv/env、事件时间线。
- 显式小 heap 配置（合法 engine_args）触发真实 OOM/崩溃终态：记录 argv/env、采样、产品自愈/终态文案；**不得伪造 OOM、不得把环境问题写成产品缺陷**。
- **判据**：采样表（时间/进程/RSS/VmHWM/事件）+ 终态证据；资源不足与产品缺陷分开归因。

### D6（LSP 稳定性）测量，不改冻结资产

- 在自有模拟器测 tsserver cold start / first response 延迟 / RSS / 失败率；给出是否阻塞 identity 行的结论。
- 如需 Android-only ready timeout/warm-up：**先停手**，给 Leader 方案 + 精确 diff + 新 lens manifest 版本 + 全量重验计划，等待批准；**不得直接改 v4 冻结字节**，不得削弱 trust/verification。
- 判据：测量数据 + 结论 + 未改资产的证明（sha 前后一致）。

### D7（TEMP）清理自己的任务根/AVD

- Leader 已完成 R5 复核，允许清理**仅限自有** `D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9` 和自有 AVD `ds2r4`；先确认所需证据已耐久入 F 交付，再逐路径（绝对路径+owner）删除，删除后复读不存在；记录清理文件数/逻辑字节与采样空间差；**不得按前缀批删、不得删他人目录、不得删 F 交付/封存输入**。若被策略拒绝：记录并停止，不绕过。
- 判据：`CLEANUP.json`（路径、归属、absenceReread、空间采样、原始拒绝如有）。

### D8（报告质量）

- 所有结论标 FACT/INFERENCE/UNKNOWN 并带证据；OPEN-ITEMS 保留原 id/owner/closeWhen，不降低 expected；未关闭项保持原状态。
- 最终消息给 Leader：交付根 + `SHA256.json` sha + N/N；D1–D8 逐项 status + evidence path+sha；仍 OPEN 项；模型/思考档位；需要 Leader 决定的事项；明确“未做/未证”。
- **没有证据不得写 PASS/GREEN**；不可复现的如实写 UNMEASURED。

## 3. 环境与安全边界（P0）

1. 每次新 shell/实际工具进程都经 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`；新建唯一 D 根；核实自身与 Python/Node/PowerShell 子进程 `TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp`；不改全局环境。
2. 只读 F 输入：FINAL16 ZIP、lens v4 冻结字节、固定 pi/npm/manifest；**任何封存输入不得覆盖**；不改共享 root/pipocket 仓库；不提交、不发布。
3. 设备：**仅自有 emulator-5608 / 自有 AVD ds2r4**；**不碰实体平板 02888C1205441540（Leader 保留用于最终矩阵）与手机**；不重启共享 adb server；不抢其他 worker 设备；每次输入前断言前台含目标包 + 截图实际尺寸，每次点击前重新 dump；禁系统 BACK、禁盲点坐标；只清同轮新建且归属已证的设备夹具/包。
4. 给设备写文件：单次 base64 + `sha256sum` 回读；禁止分块 printf；成功后立即把原始 events 复制入交付，每次尝试独立文件名，防止覆盖（R5 的 D1 缺口就是覆盖造成）。
5. composer 纪律：输入后 dump 回读；不一致清空重试一次并记录两次实际文本；不一致绝不按 Enter。
6. 不得读取/复制/打印真实 API key、auth.json、用户文件；不发真实计费模型请求、不触发 OAuth、不上传用户文档；受控假模型仅限自有调试包。
7. 产品代码不轻改：本轮主要是证据闭环；如证明有新缺陷，先给根因 + 最小补丁 + 主机测试 + `dart analyze` 结果 + 影响面，等 Leader 批准后再改；不得为凑判据改 expected/超时/标志/样本。
8. 不重新叠旧补丁；只从 FINAL16 + leader 候选出发。
9. 不宣称最终组合、最终签名恢复配对、平板/手机通过；这些不是本轮 DS2 任务。

## 4. 交付目录结构（R6）

```
DS2-after-lead16-R6/
├ REPORT.md                  # 时点自洽；逐项 D1-D8
├ OPEN-ITEMS.json            # 原 id/owner/closeWhen 保留；状态如实
├ DELIVERY-R6.json           # 父交付 sha、模型/思考、设备、输入、清单 sha
├ DELTA-R6.json              # vs R5 manifest；added/removed/changed+理由
├ SHA256.json                # 自排除；覆盖其余全部文件
├ LEDGER.tsv  OPERATIONS.jsonl  FINDINGS.md  PLAN.md
├ checks/                    # 本轮新增/更新；无陈旧矛盾项
├ raw/                       # 原始事件/日志/设备 dump/截图（成功事件立即入库）
├ artifacts/ patches/        # 同 R5 字节复制；本轮无变更则说明"原字节"
└ P11-final-verify.json      # 最终文件数 N/N，机器可复算
```

## 5. 模型/思考档位

- 按你入口实际可用：使用最高可用思考档；入口不显示则如实写 **UNKNOWN**，不得虚构 high。
- 在 REPORT 与 `DELIVERY-R6.json` 记录实际模型名与思考档位（或 UNKNOWN）。

## 6. 禁止事项（汇总）

- 禁止改/重打包 lens v4 冻结字节；禁止复用临时 asset17 当最终身份；禁止覆盖 R5/FINAL16/封存输入。
- 禁止碰实体平板/手机/其他 worker 的模拟器/共享 adb 重启。
- 禁止系统 BACK、盲点坐标、未回读 composer 直接 Enter、分块 printf 写夹具。
- 禁止真实凭据/OAuth/付费调用/用户文件外传。
- 禁止降低 expected、把 UNMEASURED 写成 GREEN、把派生 check 当原始证据、把 14:xx 摘要当最终状态。
- 禁止提交/发布/改共享源码。

## 7. Leader 验收清单（逐项核）

1. `SHA256.json` 自排除且 N/N 复算通过；无未声明 unlisted；`DELTA-R6.json` 与磁盘一致。
2. D1：成功事件原始文件在交付内且 hash 与 check 一致（或干净重跑成功样本）。
3. D2：identity 出现 + mark 相位证据；或 UNMEASURED + 唯一根因证据。
4. D3：原夹具运行证据（restored==fixture_final）；或 OPEN + 原始错误/最小复现；P9-WORKSPACE-ENTRY 干净 end-to-end 或仍 PARTIAL。
5. D4：P11-final-verify 与最终文件数一致；REPORT 首段自洽；无 711 类陈旧 check。
6. D5：RSS 采样 + 小 heap 终态证据；D6：LSP 测量 + 资产 sha 未变（或已批准的新版本）。
7. D7：清理记录与 absenceReread。
8. 报告格式与 FACT/INFERENCE/UNKNOWN 纪律。

**如果本轮某项无法完成：不要硬凑。保持 OPEN，写清阻塞与已取原始证据，提交已完成部分。**
