# W0-F 与 W2 交接复核

日期：2026-11-04。本记录为独立复核依据；项目进度登记在 [CHANGELOG](F:/workspace/pi-mobile/CHANGELOG.md)，执行输入和步骤见 [派发版 v3](F:/workspace/pi-mobile/docs/pi-1.5-dispatch-v3-2026-11-04.md)。

## 结论

**INFERENCE**：W0-F 的两项文档补正可以关闭，W3 可使用修订副本开工；W2 可接收为研究基线，不能当成选型或功能验收通过。依据与后续条件如下；如果交接哈希变化，须重新比较差异后绑定。

| 任务 | FACT：本轮绑定的交付 | INFERENCE：接收范围 |
|---|---|---|
| W0-F | [修订审计](F:/workspace/pi-mobile/docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md)，`3f8c932cdf45a7a78f8fd15e2372a26e03ad89a50dfcfead911251e8d56205ee` | 请求计数规格与 transcript.ts 引用补正；动态兼容仍未关闭 |
| W2 | [研究报告](F:/workspace/pi-mobile/docs/pi-1.5-handoff/W2/W2-DOCS.md)，`76dfc54f7bbf78c9f8782b3bff6f3986f3c73d2d2191d0864e14a01882a0cdda` | 现有入口、候选元数据/许可证、能力矩阵、待验证条件；依赖可解及设备表现未关闭 |

## W0-F 核对

**FACT**：独立核验交接清单的 9 个文件哈希全部一致；对共享原审计 `e6ce…c0ca4a` 按补丁 5 个区块在内存中逐行应用，得到与修订副本逐字节相同的内容及 `3f8c…6205ee`。`git apply --check` 退出 0；本轮未将补丁应用到共享原报告。证据见 [核验数据](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/handoff-verification-2026-11-04.json)。

**FACT**：377 个矩阵编号保持且唯一；除 ai-033 的 transcript.ts 实现链接从 L271 修至 L263 外，矩阵行逐字不变。新增 P-Q-C/P-Q-S 在修订审计 [172 行](F:/workspace/pi-mobile/docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md:172)明确冻结输入、准备结果、额外压缩/重试/扩展与取消排除条件、三类请求计数，以及材料不足时保持 UNKNOWN。

**FACT**：本轮重新取得固定提交的三个官方源码，字节哈希和行数均与交接记录一致：transcript.ts 263 行、compaction.ts 1104 行、agent-session.ts 4479 行。分裂轮次有独立历史/前缀摘要入口，扩展可取消或提供摘要；与补正规格的条件一致。来源：[压缩实现](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/compaction/compaction.ts#L980-L1037)、[自动压缩](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/agent-session.ts#L3178-L3249)、[transcript](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/src/utils/transcript.ts#L252-L263)。

**FACT**：443 处行号检查是 W0-F [原始检查记录](F:/workspace/pi-mobile/docs/pi-1.5-handoff/W0-F/evidence/check.json)的结果。本轮没有重新下载全部引用文件运行该全量检查；本轮独立检查了修改范围、矩阵保持及三个相关官方源码，不能把 443 次检查冒称为本轮重跑。

合并要求：W3/W4 先直接读取已验收的修订副本，不必等待 W6 合并。W6 合并时检查共享原稿哈希、补丁可应用性及合并后哈希；如共享原稿变化，比较差异后保留他人工作。修订稿末段的“同目录 W0-F.md”在移回共享目录后应指向 `docs/pi-1.5-handoff/W0-F/W0-F.md`；若调整此说明文字，另外登记新哈希，不声称仍是 3f8c… 版本。

**UNKNOWN**：W4 尚须冻结实际会话/设置/响应材料并确认实际压缩准备结果，才可使用 2/1/0=3 或独立分裂用例的 2/1/1=4。固定源码推导不能替代真实请求尝试与摘要分类证据。

## W2 核对

**FACT**：14 个输入快照哈希均匹配；编辑派发计划与 TODO 之前，13 条记录的原始输入也与当前文件相同。本轮从官方来源重新读取四个精确版本元数据及归档，归档 SHA256、直接依赖声明与保存的许可证文本均匹配；只在内存中读取归档，没有安装或执行包。详细版本/哈希见核验数据。

**FACT**：[SafePickedFile.kt:12](F:/workspace/pi-mobile/pipocket/app/android/app/src/main/kotlin/com/pipocket/pipocket/SafePickedFile.kt:12)将默认非图片复制上限设为 64×1024 字节；图片分支按 MIME 使用 6MiB 上限。[pubspec.yaml:38](F:/workspace/pi-mobile/pipocket/app/pubspec.yaml:38)使用 archive ^4.3.0；[excel 4.0.6](https://pub.dev/packages/excel/versions/4.0.6)要求 archive ^3.6.1，[docx_to_text 1.0.1](https://pub.dev/packages/docx_to_text/versions/1.0.1)要求 ^3.3.6，两个固定候选与当前 archive 范围无交集。原生入口限制必须与文档阅读容量分开处理，单改 Dart 文案不足以让大文档进入。

**INFERENCE**：候选直接依赖冲突成立，但不能推导为所有 Office 解析器都不可集成，也不能据此立即确定自行实现全部 OOXML。受限 OOXML 路线应先用真实 DOCX/XLSX/PPTX 验证文字、表格、图片和关系顺序，再比较兼容候选或小范围移植；若没有可复现结果，路线仍是待验证建议。

**UNKNOWN**：pdfrx 的 PDFium/Android 构建、XML 精确版本、全部传递依赖及许可、真实样本、安装包增量与资源占用仍未验证。W2 已在 [52 行](F:/workspace/pi-mobile/docs/pi-1.5-handoff/W2/W2-DOCS.md:52)、[95 行](F:/workspace/pi-mobile/docs/pi-1.5-handoff/W2/W2-DOCS.md:95)、[125 行](F:/workspace/pi-mobile/docs/pi-1.5-handoff/W2/W2-DOCS.md:125)明确说明，故只能接收研究成果，不能解除 W5 接入前的验证条件。缓存声明的 Flutter 版本也不能替代成功的工具链运行。

## 后续派发

1. 现在派发 W3（ChatGPT 编码模型），使用派发版的共用前置与 W3 提示词，绑定 3f8c… 修订副本；W1 暂无交接时先完成无扩展引擎验证，把包相关项移交 W1/W4。
2. W1 按原分工继续；W4 可准备材料，正式适配仍以 W1 与 W3 交付为前置。W0-F 原提示词保留作历史，不再重做审计。
3. W2 报告绑定为 W5 研究输入。按两期顺序，W6-A 集成后，W5 先做隔离候选验证，形成 W5-PREFLIGHT.md、锁文件/许可清单、真实样本清单、解析对照及资源测量。每条拟接入路线具备这些证据后才接入主应用；未满足路线列缺口，不静默缩减用户目标。
4. W5 同时负责原生导入限额、文件类型检查、解析结果、预览、明确发送与缓存释放；本地阅读预算与消息发送预算分别定义。原版式、表格、文内图和文字抽取分别记录能力，不以一张截图替代解析验证。

**INFERENCE**：本轮复盘仍适用既有回源、哈希及无证据不写 PASS 规则；不需要新增永久规则。特别要避免把“交接已接收”同时解释为“研究完成、选型已锁定、设备已通过”。

**FACT**：本轮直接网络读取首次受环境限制失败，随后通过工具批准的只读网络访问完成源码及包核验，退出 0；失败结果未计为通过。未运行引擎、解析器、构建、设备或计费模型。交接目录原文件保留，仅更新派发输入和开放项，独立复核证据位于 lead 目录。

**FACT**：收尾文档检查退出 0，16 处本地引用有效；W0-F/W2 共 44 个交接文件哈希与本轮读取时一致，共享原审计未改。两个仓库 HEAD 未变，应用仓库状态清单未变；根仓库排除本轮协调文档后的状态仍有变化，不将其他变化归因于特定 worker。本轮网络归档只在内存读取，没有需要清理的临时下载文件。

