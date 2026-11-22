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
