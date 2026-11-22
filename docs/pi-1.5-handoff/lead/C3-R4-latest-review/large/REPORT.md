# C3 large：服务、provider、真实 RPC 分层复核

**FACT**：本次只在 Windows 本机、固定 W3 pi 1.5.0、隔离假 provider 下执行；未操作设备、未写共享 App 产品文件，未读取用户 auth.json 或未脱敏的 trace-life/trace-v2 历史追踪。原输入与结果见 original-summary.json、agent-result.json、rpc-result.json。

## 原设备材料

**FACT**：原 large 观察记录为 185.17 秒未见终稿，三卡一直运行；原服务最后两个请求分别是 serial6/large/followup=false 和 serial7/large/followup=true。前者 641425 B、504 个 SSE data 帧且含 tool_calls 与 DONE；后者 263 B、stop 与 DONE，包含 C1 final large。原日志在写出响应前记录，故不能据此断言设备已收完响应。依据：original-summary.json、原 faux-server.mjs。

**FACT**：serial7 最后三个 tool_call_id 恰为 c1-r2-6-A/B/C，与 serial6 本轮工具一致；该 followup 不是只匹配到了更早的工具历史。原 fixture A/B/C 分别每步等待 1.2/1.6/2 秒、共三步，large 没有额外等待分支。依据：原 requests.jsonl 的白名单 ID 核对、probe-c1-r2.ts。

**FACT**：原请求日志末次 mtime 为 04:37:46Z，首个 large XML 为 04:37:44Z，末个为 04:40:43Z。首/末 XML 各有三卡，运行文案由 4.0 秒变为 184.0 秒，没有 final large。依据：original-summary.json。

**INFERENCE**：这些材料支持继续检查设备侧引擎输出与 App 消费，而不是把原因直接写成服务没生成终稿；文件 mtime 是线索，不是原协议时间戳，后续真实设备帧可推翻该定位。

## 真实 Agent / provider

**FACT**：agent_probe.mjs 用实际 pi-agent-core Agent、实际 openai-completions provider、原 server 和原工具，依序执行 success→error→large；三个模式均得到预期文本及三工具终态。large 在 6.650 秒 agent_end，工具终态分别在 4.237/5.433/6.634 秒，518 个 message_update。依据：agent-result.json。

**FACT**：large 原 Agent 对象逐次 JSON.stringify 共 268514289 B，但真实 RPC 的 toJsonEvent 投影后为 6252763 B，最大 699141 B。固定 RPC 会移除 message_update 的完整 message/partial，不能把原 Agent 对象体积当作实际 stdout。这里只测投影；下一节才是实际 CLI stdout。依据：agent-result.json；固定运行源码 modes/json-event.js、rpc-mode.js。

## 真实 CLI RPC

**FACT**：rpc_probe.mjs 通过真实子进程 stdin/stdout 驱动固定 CLI，保留原扩展工具逻辑，只将 provider 回环端口改为独立端口。正确实验退出 0，七轮均断言三个工具终态、工具实际 update，以及 success/large 零错误、error 一错误、abort 三错误；未人工发送任何工具终态。依据：rpc-result.json、rpc-progress.json。

| FACT：序列 | large settled | large message_update | 实际 stdout 总字节 | 最大帧 |
|---|---:|---:|---:|---:|
| success→error→large | 7.548 秒 | 518 | 6716458 | 791850 |
| abort→新 CLI 进程→success→error→large | 7.825 秒 | 518 | 6716501 | 791856 |

**FACT**：第一组 large 的三工具终态在 5.538/6.521/7.513 秒；第二组在 5.373/6.320/7.791 秒，全部非错误。实际 stdout 的事件变换和 AgentSession 事件与上节 Agent 投影有差异，两个字节量不混用。依据：rpc-result.json。

**FACT**：首次 RPC 测试传了 --no-tools，扩展工具被排除，实际三工具均为 Tool c1_multi not found；虽然假服务随后仍给 final 文本，但不能作为真实工具通过。abort 等 partial 的探针因此超时、整体退出 1。错误脚本和白名单错误结果保留于 rpc-first-invalid-source.mjs、rpc-first-invalid.json；后续去掉该测试 flag，并新增工具实际 update 和错误数量断言。未为此改产品。

**FACT**：正确基线 large 的 553 条假事件在独立纯 Dart sink 中逐字段处理凭证字段，并使用现有 EngineLog.redactLine 处理字符串，写出前通过 sk 前缀、Bearer、JSON 凭证字段三项假数据自检；未保存原 stdout 帧。文件仅在本轮 Temp 供协作者使用，SHA 记于 rpc-result.json。尚未逐项证明脱敏结果与原内存帧语义相同，不能把该文件默认当无损重放；App 流水线优先使用真实实时 pipe。

## 结论和边界

**INFERENCE**：上述本机 Agent、provider 和真实 CLI stdout 顺序均不能复现设备上的 185 秒现象；原设备原因尚不能归于某一层。已把白名单结果和真实 CLI 配置交给实际 EngineService→SessionManager→ChatReducer 流水线及渲染复核，不用增大超时掩盖问题。

**UNKNOWN**：设备主包是否在 stdout/UTF-8/JSONL、会话传递、归并或渲染某层停止消费，仍缺同一候选在该条件下的逐层时间和终态。Windows 结果不能证明 Android 输出/管道正常，也不关闭 C3。

**FACT**：实际原 server 在本轮系统临时目录写入固定假请求数据；这些 raw 请求文件没有归档到交付。新临时根路径记录在 work-root.json，交由 root 在协作者完成后统一收尾；未尝试删除，也未触碰 C3 原 12 个拒绝目录。该根的 engine 运行树仍可能由流水线协作者只读使用，需等其结束再删除。
