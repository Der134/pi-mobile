# 请求驱动 readiness v3 独立审查

**FACT**：受审补丁 `matrix/readiness/request-driven-r3/readiness-candidate-v3.patch` SHA256 `d9f163e9f6df1caf2300ca9f721fe169915ab84c2b7851646f21657ae12552ef`。独立复算 analyze/runtime 两份日志 SHA256 和字节数均与 `READINESS-TESTS.json` 一致；作者报告 44 项宿主测试通过。日志匹配仅证明日志身份，不证明测试运行全程源码未漂移；当前目录未见相应前后源码快照。

**FACT**：`main.dart` 的生命周期 resumed 回调同时调用 `setAppForeground(true)` 和 `reconcile()`；后者刷新资产后运行 `rpc(get_state)`。v3 给前者增加独立 get_state；其单测仅单独调用 `setAppForeground`，不足以证明实际页面回前台只发一次。具体重合次数需真实生命周期回放。

**FACT**：状态更新仅消费 `get_state`；聊天发消息使用 `SessionManager._sendPrompt`→`EngineService.rpc(prompt)`，默认超时 30 秒，超时本身不触发后续 get_state。若此前已成功而引擎随后阻塞，聊天请求失败时页面可长期保留“最近一次连接正常”；其语义为历史记录，不能解释为当前连接正常。

**INFERENCE**：两项 get_state 同代并发请求开始时共享 epoch；先发的 A 先成功增加 epoch，后发的 B 再超时将被忽略，状态保留 ready。该次序与现有“新成功优先于旧超时”测试相反，需要实际服务与受控帧红绿验证。

**INFERENCE**：失败后的重试 in-flight 时状态仍是 unresponsive；退后台再回前台，foreground 条件未标识 in-flight，可重复开始新检查。`setAppForeground(true)` await 自动恢复期间若再次退后台，旧分支未重新核对 foreground，也可能在后台启动探测；两项需真实生命周期夹具验证。

**UNKNOWN**：屏幕布局、Android 前后台行为、长时间空闲后的状态及功耗、完整组合回归和具体模型调用链仍须最终包设备证据。检测其他命令失败时应使用独立 get_state 确认，不能把业务命令长时间运行直接认定为连接故障。

**INFERENCE**：本版不能作为所有实际请求和回前台状态的完整关闭依据；修复上述明确问题并补反向次序、实际 resumed 配对与输入哈希前后绑定后，再独立复核。
