# W4 后续修复派发版（2026-11-05）

**FACT**：用户最新要求：leader完成审查及轻度修复，复杂问题交其他会话。此文件取代此前“由当前lead执行全部C任务”的安排。手机和平板已连接过，且用户明确允许主动切到所需应用；连接状态需开工重查。

**FACT**：轻度修复与候选边界见 [复核报告](W4-followup/REVIEW.md)。共享App未应用补丁，正式升级尚未完成。原dialog-route.patch已包含于stable-fixes.patch，不可重复叠加。

**INFERENCE（分配建议）**：按任务复杂度分工，未做模型能力基准。ChatGPT型号使用本环境可识别名称；其他界面无同名时选强推理或编码型号。DeepSeek名称沿用用户指定，不推定其未核实的能力或API参数。

| 顺序/任务 | 建议模型 | 思考级别 | 可直接复制的完整提示词 |
|---|---|---|---|
| C3 后台进程、慢启动、完整检查收口，优先 | ChatGPT编码（gpt-6.1-terra） | high，竞态xhigh | [C3](W4-prompts-2026-11-05/C3.md) |
| C1 协议与压缩，并行 | ChatGPT强推理（gpt-6-astra） | xhigh | [C1](W4-prompts-2026-11-05/C1.md) |
| C2 lens Android能力，并行隔离开发 | ChatGPT编码（gpt-6.1-terra） | high，路线难点xhigh | [C2](W4-prompts-2026-11-05/C2.md) |
| C4 powerline/web及配置协调，并行隔离开发 | ChatGPT（gpt-6.1-sol） | high | [C4](W4-prompts-2026-11-05/C4.md) |
| D1 可选证据复核，并行只读 | DeepSeek v4.1 flash 1017 | 深度思考（若提供） | [D1](W4-prompts-2026-11-05/D1.md) |
| C5 收齐C1–C4后独立集成审核 | ChatGPT强推理（gpt-6-astra） | xhigh，新上下文 | [C5](W4-prompts-2026-11-05/C5.md) |

各提示词已包含共用前置，整份复制即可。C1–C4各用自己的隔离目录，禁止共享写入；真机操作按C3→C2→C4顺序，交接设备原状态及测试残留。W6-A负责最终正式包、备份/恢复和先手机后平板验收；当前不派W5实现，第二期仍保留“本地预览+明确发送模型”的目标。

**FACT（C2回报后更新）**：C2阶段性材料已核对，Android实现未完成；优先使用[C2-R2续做提示词](C2-review/C2-CONTINUE.md)，原C2提示词仍为目标规格。

**FACT（C3回报后更新）**：C3的293项输入哈希一致，状态补丁独立应用及两项专项测试退出0；仅接收阶段性材料。已修正合成 auth.json 测试误阻塞及历史措辞；优先使用[C3-R2续做提示词](C3-review/C3-CONTINUE.md)，模型建议ChatGPT gpt-6.1-terra / xhigh。最终补丁真机、完整套件、取消恢复和慢启动仍须补证；详见[C3复核](C3-review/REVIEW.md)。

**FACT（C2-R2回报后更新）**：C2-R2仅接收阶段性材料，最新派发改用[C2-R3提示词](C2-R2-review/C2-CONTINUE.md)。leader当前环境原生ADB/Git/curl/npm检查成功，须在执行会话先复跑[环境检查](C2-R2-review/preflight.py)，再完成构建与Android工具闭环；模型建议仍为ChatGPT gpt-6.1-terra / xhigh。C3状态与其续做要求不变。

**FACT（C1回报后更新）**：C1局部产品补丁及实际帧证据已复核，C1仍未关闭。使用[C1-R2完整提示词](C1-review/C1-CONTINUE.md)，建议ChatGPT gpt-6-astra / xhigh；C1原补丁后叠加[空重放保护](C1-review/replay-input-guard.patch)。最终Android专项仍交C3/W6；[复核](C1-review/REVIEW.md)明确纯逻辑与设备边界。

**FACT（C2-R3回报后更新）**：leader已实际修正并跑通宿主LSP，官方离线包及复跑入口见[C2-R3复核交付](C2-R3-review/README.md)。下一轮用[C2-R4完整提示词](C2-R3-review/C2-CONTINUE.md)，先核实执行环境、复用已有LSP，不重复仅有基线的准备轮次。模型仍建议gpt-6.1-terra / xhigh；Android目标未关闭。

**FACT（C3-R2回报后更新）**：leader独立环境相同补丁组合analyze0、logic62/62、Flutter runtime33项通过；原worker失败记录保留，未构建新APK。最新用[C3-R3提示词](C3-R2-review/C3-CONTINUE.md)，先验执行环境，再推进C1集成、最终Android生命周期/startup/内存。建议仍为gpt-6.1-terra / xhigh；[复核范围](C3-R2-review/REVIEW.md)明确不替代设备验收。

**FACT（历史C1-R2回报）**：局部候选已独立同帧红绿及304重放复核；当时使用[C1-R3与C3组合交接提示词](C1-R2-review/CONTINUE.md)。C3须接R2 delta与最终tests，不沿用C1v1作为最终候选。当时134行30本地/55部分/49未知，当前交接见下一条。

**FACT（历史C1-R3回报）**：736项哈希核对及三组新增探针独立复跑通过，七文件与R2一致，当时覆盖82本地/23部分/29未知；轻度材料问题已修。当时使用[C1-R4完整提示词](C1-R3-review/C1-CONTINUE.md)，建议gpt-6-astra/xhigh；[C3组合提示词](C1-R3-review/C3-CONTINUE.md)，建议gpt-6.1-terra/xhigh。当时指定C3旧源码包缺R2归并修复；此结论不适用于下述C3-R3 final-ui新候选。[复核范围](C1-R3-review/REVIEW.md)不代表全部82行独立重验或设备通过。

**FACT（C3-R3回报更新）**：2,159项哈希匹配，最终源七个C1文件已含R2，主/诊断APK分别核对，输入区修复独立红绿通过。leader真实设备帧重放复现取消后三卡变零，补中止标记的控制组保留三卡，未提交产品修复。下一轮用[C3-R4完整提示词](C3-R3-review/C3-CONTINUE.md)，建议gpt-6.1-terra/xhigh；先修实际接线及请求失败/超时语义，再完成主包停止恢复、生命周期/六包资源与平板。[复核](C3-R3-review/REVIEW.md)明确C3仍开放。

**FACT（C2-R4增量回报更新）**：55项新增及1633项resume核对，9项宿主断言重算；leader补15个第三方固定提交许可文本候选及7工作区映射，修历史入口。实际ADB与加速检查已找到可用入口，未操作设备；初始化失败仍需原始错误。下一轮用[C2-R5完整提示词](C2-R4-review/C2-CONTINUE.md)，建议gpt-6.1-terra/xhigh，先修AndroidWASM/诊断并完成部署、13工具和设备闭环。[复核](C2-R4-review/REVIEW.md)不代表许可闭包或C2完成；设备继续C3→C2→C4串行。

**FACT（C1-R4续做回报更新）**：原482项/续做185项核对，独立6次HTTP/GC和9项schema已知差异复现，CJK截图已查看。原REPRO路径修正已应用；状态119本地/12部分/3未知维持。按[15行分工](C1-R4-review/REMAINING-15.md)推进：[C1-R5](C1-R4-review/C1-CONTINUE.md)建议gpt-6-astra/xhigh，[C3/C4补充](C1-R4-review/CONSUMER-HANDOFF.md)分别建议gpt-6.1-terra/xhigh、gpt-6.1-sol/high。先核准原判据与更广诊断预算/上游支持范围，不为清空表格扩写新能力。[复核边界](C1-R4-review/REVIEW.md)明确C1仍开放。


**FACT（C1-R5回报复核）**：333项/331归档成员匹配，原编号与owner保留，ai-016及schema-007按限定范围接受本地核准，统计121/11/2；不表示完整诊断有预算或规范零差异。13行按[R5后续交接](C1-R5-review/NEXT.md)收证，不追加重复本地准备轮次；C3先核最新R4候选，C4沿现有入口。建议C3 gpt-6.1-terra/xhigh、C4 gpt-6.1-sol/high，C1支持范围gpt-6-astra/xhigh。[复核](C1-R5-review/REVIEW.md)明确C1仍开放。
