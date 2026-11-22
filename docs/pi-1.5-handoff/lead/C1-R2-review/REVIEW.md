# C1-R2复核（2026-11-05）

**INFERENCE**：接受局部集成候选，C1继续开放。归并器修复有同帧红绿证据，Android与外部服务仍可推翻其平台适用性。

**FACT**：开工核对2955项文件长度/SHA256全部一致；134行重新计数为30 FACT_LOCAL、55 FACT_PARTIAL、49 UNKNOWN，见input-check.json。计数正确不等于本轮已逐一重跑全部协议；FACT_LOCAL仅指该行写明的本地断言，不能推定377条上游变更全部覆盖。

**FACT**：在自建最小隔离目录，从C1v1归并器应用R2测试和空输入保护，真实多工具帧重放旧码退出255；应用一行产品delta后六案退出0。随后旧四组304次重放均退出0，七个结果文件与交付files归一化行尾后一致。见patch-and-replay.json与multi-before/after、replay-*日志。没有重建全部资产或独立重跑63文件套件。

**FACT**：产品修复把携带工具卡的去重规则改为非空toolCallId优先，避免旧同名卡使新abort卡消失。依据原补丁和本轮同帧失败→成功；没有扩大产品修改或重构。

**FACT**：回源FINAL-CHECKS-v2.json、logs/analyze-final-v2.stdout、logic-final-v2.stdout核对最终零问题与63/63记录。这些是worker最终记录，本轮专项重跑另列，不混用。早期漏120次重放及analyze含info的失败保留，最终以v2为准。

**FACT**：SettingsManager宿主测试实际导入应用实现，覆盖plain/BOM、字段保留、非法写入拒绝及恢复；本轮审读测试，未独立重跑该Flutter专项。Android页面仍未验收。历史partial未持久化的发现也不能改称已经支持历史恢复。

**FACT**：已找到C3-R2旧README的归档字节，前后SHA均与C1-R2/INPUT-DRIFT.json一致；保存完整差异并直接纠正报告中的材料缺失结论，见readme-recovery.json、recovered-readme.diff。原报告/清单在before/，产品和测试补丁未改。

**UNKNOWN**：最终含C3状态/startup和后续C2资产组合的运行、设备图文显示、真实pending/代际、外部OAuth及其余逐行断言仍缺。49个UNKNOWN与55个部分覆盖须按当前表的具体剩余条件推进，不能由成功总次数代替。

**INFERENCE（分工）**：C1继续ChatGPT gpt-6-astra/xhigh负责未闭合协议与逐行证据；C3用gpt-6.1-terra/xhigh负责最终组合及Android。DeepSeek v4.1 flash 1017可只读核对清单，深度思考开启（若提供）。依据任务职责，非模型能力实测。

**FACT（清理与复盘）**：原worker清理准备被自动审批以blocked by policy拒绝，未操作该目录。leader自建最小副本已清理，见cleanup.json。复用归档前应查找已有备份，避免把未找到写成不存在；本轮已补证，现有回源规则足够，不新增永久规则。
